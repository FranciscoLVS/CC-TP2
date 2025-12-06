"""
Mission Link Server - Servidor UDP para Nave-Mãe (PROTOCOLO BINÁRIO)
Trabalho Prático 2 - Comunicações por Computador
Fase 3 - MissionLink (UDP) com encoding binário

Este servidor implementa:
- Protocolo UDP BINÁRIO com fiabilidade
- Checksum CRC32 (4 bytes)
- Atribuição de missões a rovers
- Tracking de progresso
- Deteção de duplicados
"""
import socket
import sys
import time
from collections import defaultdict
from pathlib import Path

# Add parent directory to path for common module
sys.path.insert(0, str(Path(__file__).parent.parent))

from mission_manager import MissionManager
from common import (
    decode_message, encode_mission_assignment, encode_ack, encode_nack
)

# Configurações
ML_PORT = 5000
BUFFER_SIZE = 2048  # bytes


class MissionLinkServer:
    """Servidor MissionLink (UDP) para Nave-Mãe"""
    
    def __init__(self, host='0.0.0.0', port=ML_PORT, auto_generate_missions=False):  # TESTE: False para esvaziar fila
        """
        Inicializar servidor ML
        
        Args:
            host: Endereço para bind (0.0.0.0 = todas as interfaces)
            port: Porta UDP (padrão 5000)
            auto_generate_missions: Gerar missões automaticamente
        """
        self.host = host
        self.port = port
        self.seq_num = 0
        
        # Criar Mission Manager
        self.mission_manager = MissionManager(
            auto_generate=auto_generate_missions,
            max_queue_size=10
        )
        
        # Criar socket UDP
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.bind((host, port))
        
        # Estado
        self.received_seq = defaultdict(list)  # {rover_id: [seq_nums]} para duplicados
        self.rover_addresses = {}  # {rover_id: (ip, port)}
        self.addr_to_rover = {}  # {(ip, port): rover_id} - lookup reverso
        self.response_cache = {}  # {(rover_id, seq_num): packet} para retransmissões
        
        # Tracking de rovers (para API)
        self.rovers = {}  # {rover_id: {'status': str, 'last_seen': float, 'mission': dict}}
        
        print("="*70)
        print("🚀 MISSIONLINK SERVER ATIVO (PROTOCOLO BINÁRIO)")
        print("="*70)
        print(f"Bind: {host}:{port} (UDP)")
        print(f"Missões na fila: {len(self.mission_manager.mission_queue)}")
        print(f"Buffers: {BUFFER_SIZE}")
        print(f"Encoding: Binário (struct + CRC32)")
        print("="*70)
        print()
    
    def _next_seq_num(self):
        """Incrementar e retornar próximo número de sequência"""
        self.seq_num += 1
        return self.seq_num
    
    def _send_packet(self, packet, addr):
        """
        Enviar pacote binário UDP
        
        Args:
            packet: bytes
            addr: Tupla (ip, port)
        """
        self.socket.sendto(packet, addr)
    
    def _send_ack(self, seq_num, addr):
        """Enviar ACK binário"""
        packet = encode_ack(seq_num)
        self._send_packet(packet, addr)
    
    def _send_nack(self, seq_num, reason, addr):
        """Enviar NACK binário"""
        packet = encode_nack(seq_num, reason)
        self._send_packet(packet, addr)
    
    def _is_duplicate(self, rover_id, seq_num):
        """
        Verificar se mensagem é duplicada
        
        Args:
            rover_id: ID do rover
            seq_num: Número de sequência
        
        Returns:
            bool: True se duplicado
        """
        return seq_num in self.received_seq[rover_id]
    
    def _mark_as_received(self, rover_id, seq_num):
        """
        Marcar mensagem como recebida (adicionar à lista de duplicados)
        
        Args:
            rover_id: ID do rover
            seq_num: Número de sequência
        """
        if seq_num not in self.received_seq[rover_id]:
            self.received_seq[rover_id].append(seq_num)
            # Manter últimos 100
            if len(self.received_seq[rover_id]) > 100:
                self.received_seq[rover_id].pop(0)
    
    def handle_request_mission(self, message, addr):
        """
        Tratar REQUEST_MISSION
        
        Args:
            message: Dict descodificado
            addr: Endereço do rover
        """
        rover_id = message['rover_id']
        seq_num = message['seq_num']
        
        print(f"\n[ML Server] 📥 REQUEST_MISSION de {rover_id}")
        
        # Guardar endereço do rover (bidirecional)
        self.rover_addresses[rover_id] = addr
        self.addr_to_rover[addr] = rover_id
        
        # Atualizar tracking de rover
        self.rovers[rover_id] = {
            'status': 'IDLE',
            'last_seen': time.time(),
            'ip': addr[0],
            'mission': None
        }
        
        # Verificar se rover já tem missão ativa
        if self.mission_manager.is_rover_busy(rover_id):
            print(f"[SERVIDOR ML] ⚠️  {rover_id} já tem missão ativa")
            self._send_nack(seq_num, "ROVER_BUSY", addr)
            return
        
        # Verificar se há missões disponíveis
        if len(self.mission_manager.mission_queue) == 0:
            print(f"[SERVIDOR ML] ⚠️  Sem missões disponíveis")
            self._send_nack(seq_num, "NO_MISSIONS", addr)
            return
        
        # Obter próxima missão
        mission = self.mission_manager.get_next_mission()
        
        if mission is None:
            print(f"[ML Server] ⚠️ Sem missões disponíveis para {rover_id}")
            self._send_nack(seq_num, "NO_MISSIONS", addr)
            return
        
        # Atribuir missão ao rover
        if not self.mission_manager.assign_mission(rover_id, mission):
            print(f"[SERVIDOR ML] ❌ Falha ao atribuir missão a {rover_id}")
            self._send_nack(seq_num, "ROVER_BUSY", addr)
            return
        
        # Atualizar tracking de rover
        self.rovers[rover_id]['status'] = 'IN_MISSION'
        self.rovers[rover_id]['mission'] = {
            'mission_id': mission['mission_id'],
            'type': mission['type'],
            'progress': 0.0
        }
        
        # Enviar MISSION_ASSIGNMENT (binário) - usar seq_num do REQUEST do rover
        packet = encode_mission_assignment(mission, seq_num)
        self._send_packet(packet, addr)
        
        # Marcar como recebido DEPOIS de processar com sucesso
        self._mark_as_received(rover_id, seq_num)
        
        # Guardar no cache para possíveis retransmissões (chave inclui msg_type)
        self.response_cache[(rover_id, 'REQUEST_MISSION', seq_num)] = packet
        
        print(f"\n[SERVIDOR ML] ✅ Missão atribuída")
        print(f"   └─ Rover: {rover_id}")
        print(f"   └─ Missão: {mission['mission_id']} ({mission['type']}, {mission['duration']}s)")
    
    def handle_mission_update(self, message, addr):
        """
        Tratar MISSION_UPDATE
        
        Args:
            message: Dict descodificado
            addr: Endereço do rover
        """
        rover_id = message['rover_id']
        mission_id = message['mission_id']
        progress = message['progress']
        seq_num = message['seq_num']
        
        # Atualizar progresso
        success = self.mission_manager.update_progress(
            rover_id, mission_id, progress
        )
        
        if success:
            # Atualizar tracking
            if rover_id in self.rovers and self.rovers[rover_id]['mission']:
                self.rovers[rover_id]['mission']['progress'] = progress
                self.rovers[rover_id]['last_seen'] = time.time()
            
            # Marcar como recebido
            self._mark_as_received(rover_id, seq_num)
            
            # Enviar ACK
            self._send_ack(seq_num, addr)
            
            # Guardar ACK no cache para retransmissões (chave inclui msg_type)
            ack_packet = encode_ack(seq_num)
            self.response_cache[(rover_id, 'MISSION_UPDATE', seq_num)] = ack_packet
            
            print(f"[SERVIDOR ML] 📊 Update: {rover_id} | {mission_id} → {progress:.0f}%")
        else:
            print(f"[SERVIDOR ML] ⚠️ Missão {mission_id} não encontrada")
            self._send_nack(seq_num, "UNKNOWN_MISSION", addr)
    
    def handle_mission_complete(self, message, addr):
        """
        Tratar MISSION_COMPLETE
        
        Args:
            message: Dict descodificado
            addr: Endereço do rover
        """
        rover_id = message['rover_id']
        mission_id = message['mission_id']
        result = message['result']
        seq_num = message['seq_num']
        
        # Completar missão (ordem correta: rover_id, mission_id, result)
        success = self.mission_manager.complete_mission(rover_id, mission_id, result)
        
        if success:
            # Atualizar tracking de rover para IDLE
            if rover_id in self.rovers:
                self.rovers[rover_id]['status'] = 'IDLE'
                self.rovers[rover_id]['mission'] = None
                self.rovers[rover_id]['last_seen'] = time.time()
            
            # Marcar como recebido
            self._mark_as_received(rover_id, seq_num)
            
            # Enviar ACK
            self._send_ack(seq_num, addr)
            
            # Guardar ACK no cache para retransmissões (chave inclui msg_type)
            ack_packet = encode_ack(seq_num)
            self.response_cache[(rover_id, 'MISSION_COMPLETE', seq_num)] = ack_packet
            
            # Log melhorado
            status_icon = "✅" if result == "SUCCESS" else "⚠️" if result == "ABORTED" else "❌"
            print(f"\n[SERVIDOR ML] {status_icon} Missão concluída")
            print(f"   └─ Rover: {rover_id}")
            print(f"   └─ Missão: {mission_id}")
            print(f"   └─ Resultado: {result}")
        else:
            print(f"[SERVIDOR ML] ⚠️  Missão {mission_id} não encontrada")
            self._send_nack(seq_num, "UNKNOWN_MISSION", addr)
    
    def handle_ack(self, message, addr):
        """
        Tratar ACK recebido
        
        Args:
            message: Dict descodificado
            addr: Endereço do rover
        """
        seq_num = message['seq_num']
        
        # Identificar rover pelo endereço
        rover_id = self.addr_to_rover.get(addr, None)
        
        if rover_id:
            print(f"[ML Server] ✓ ACK recebido: seq={seq_num} from {rover_id}")
            
            # Se o ACK é para MISSION_ASSIGNMENT, atualizar last_update
            # para prevenir timeout da missão atribuída
            mission_data = self.mission_manager.get_mission_status(rover_id)
            if mission_data:
                # Rover confirmou receção da missão - atualizar timestamp
                mission_data["last_update"] = int(time.time())
                print(f"[ML Server] ✓ Missão confirmada por {rover_id} - last_update atualizado")
        else:
            print(f"[ML Server] ✓ ACK recebido: seq={seq_num} from {addr} (rover desconhecido)")
    
    def run(self):
        """Loop principal do servidor"""
        print("[ML Server] 👂 A aguardar mensagens...\n")
        
        while True:
            try:
                # Receber pacote binário
                data, addr = self.socket.recvfrom(BUFFER_SIZE)
                
                # Descodificar mensagem binária
                try:
                    message = decode_message(data)
                except ValueError as e:
                    print(f"[ML Server] ❌ Erro ao descodificar: {e}")
                    # Não podemos enviar NACK sem seq_num válido
                    continue
                
                msg_type = message['type']
                seq_num = message['seq_num']
                
                # Log de receção
                if msg_type == "REQUEST_MISSION":
                    rover_id = message['rover_id']
                    print(f"[ML Server] ← {addr[0]}:{addr[1]} | {msg_type} | seq={seq_num}")
                    
                    # Verificar duplicado
                    if self._is_duplicate(rover_id, seq_num):
                        print(f"[ML Server] 🔄 REQUEST duplicado (seq={seq_num}) - retransmitindo do cache")
                        # Reenviar MISSION_ASSIGNMENT se estiver no cache (chave inclui msg_type)
                        cached_response = self.response_cache.get((rover_id, 'REQUEST_MISSION', seq_num))
                        if cached_response:
                            self._send_packet(cached_response, addr)
                            print(f"[ML Server] ✓ MISSION_ASSIGNMENT reenviado")
                        else:
                            print(f"[ML Server] ⚠️ Resposta não encontrada no cache")
                        continue
                    
                    try:
                        self.handle_request_mission(message, addr)
                    except Exception as e:
                        print(f"[ML Server] ❌ ERRO em handle_request_mission: {e}")
                        self._send_nack(seq_num, "SERVER_ERROR", addr)
                
                elif msg_type == "MISSION_UPDATE":
                    rover_id = message['rover_id']
                    print(f"[ML Server] ← {addr[0]}:{addr[1]} | {msg_type} | seq={seq_num}")
                    
                    if self._is_duplicate(rover_id, seq_num):
                        print(f"[ML Server] 🔄 UPDATE duplicado (seq={seq_num}) - retransmitindo ACK do cache")
                        # Reenviar ACK se estiver no cache (chave inclui msg_type)
                        cached_response = self.response_cache.get((rover_id, 'MISSION_UPDATE', seq_num))
                        if cached_response:
                            self._send_packet(cached_response, addr)
                        else:
                            # Se não estiver no cache, enviar ACK novamente
                            self._send_ack(seq_num, addr)
                        continue
                    
                    try:
                        self.handle_mission_update(message, addr)
                    except Exception as e:
                        print(f"[ML Server] ❌ ERRO em handle_mission_update: {e}")
                        self._send_nack(seq_num, "SERVER_ERROR", addr)
                
                elif msg_type == "MISSION_COMPLETE":
                    rover_id = message['rover_id']
                    print(f"[ML Server] ← {addr[0]}:{addr[1]} | {msg_type} | seq={seq_num}")
                    
                    if self._is_duplicate(rover_id, seq_num):
                        print(f"[ML Server] 🔄 COMPLETE duplicado (seq={seq_num}) - retransmitindo ACK do cache")
                        # Reenviar ACK se estiver no cache (chave inclui msg_type)
                        cached_response = self.response_cache.get((rover_id, 'MISSION_COMPLETE', seq_num))
                        if cached_response:
                            self._send_packet(cached_response, addr)
                        else:
                            # Se não estiver no cache, enviar ACK novamente
                            self._send_ack(seq_num, addr)
                        continue
                    
                    try:
                        self.handle_mission_complete(message, addr)
                    except Exception as e:
                        print(f"[ML Server] ❌ ERRO em handle_mission_complete: {e}")
                        self._send_ack(seq_num, addr)
                
                elif msg_type == "ACK":
                    print(f"[ML Server] ← {addr[0]}:{addr[1]} | {msg_type} | seq={seq_num}")
                    self.handle_ack(message, addr)
                
                elif msg_type == "NACK":
                    # NACK não contém rover_id no payload - obter através do endereço
                    rover_id = self.addr_to_rover.get(addr)
                    reason = message.get('reason', 'UNKNOWN')
                    print(f"[ML Server] ← {addr[0]}:{addr[1]} | {msg_type} | seq={seq_num}")
                    print(f"[ML Server] ⚠️ NACK recebido de {rover_id}: reason={reason}")
                    
                    # Se NACK for por bateria insuficiente, libertar rover imediatamente
                    if reason == "INSUFFICIENT_BATTERY" and rover_id:
                        if rover_id in self.mission_manager.active_missions:
                            # Libertar rover da missão ativa
                            del self.mission_manager.active_missions[rover_id]
                            print(f"[ML Server] 🔋 {rover_id} recusou missão por bateria - libertado imediatamente")
                        else:
                            print(f"[ML Server] ℹ️ {rover_id} enviou NACK mas não tinha missão ativa")
                
                else:
                    print(f"[ML Server] ⚠️ Tipo de mensagem desconhecido: {msg_type}")
            
            except KeyboardInterrupt:
                print("\n[ML Server] Encerrando servidor...")
                break
            except Exception as e:
                print(f"[ML Server] ❌ Erro: {e}")
                import traceback
                traceback.print_exc()


def main():
    """Entry point"""
    # Parse argumentos
    host = '0.0.0.0'
    port = ML_PORT
    
    if len(sys.argv) > 1:
        if sys.argv[1].replace('.', '').isdigit():
            host = sys.argv[1]
        else:
            port = int(sys.argv[1])
    
    if len(sys.argv) > 2:
        port = int(sys.argv[2])
    
    # Criar e executar servidor
    server = MissionLinkServer(host=host, port=port)
    server.run()


if __name__ == "__main__":
    main()
