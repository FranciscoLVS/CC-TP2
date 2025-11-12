"""
MissionLink Server - Servidor UDP para Nave-Mãe
Trabalho Prático 2 - Comunicações por Computador
Fase 3 - MissionLink (UDP)

Este servidor implementa:
- Protocolo UDP com fiabilidade (ACK/NACK, retransmissão, checksum)
- Atribuição de missões a rovers
- Tracking de progresso
- Deteção de duplicados
- Integração com MissionManager
"""
import socket
import json
import sys
from collections import defaultdict
from mission_manager import MissionManager
from utils import calculate_checksum, verify_checksum, create_message, get_timestamp

# Configurações
ML_PORT = 5000


class MissionLinkServer:
    """Servidor MissionLink (UDP) para Nave-Mãe"""
    
    def __init__(self, host='0.0.0.0', port=ML_PORT, auto_generate_missions=True):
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
        
        print(f"[ML Server] ✓ Iniciado em {host}:{port}")
        print(f"[ML Server] ✓ Mission Manager ativo")
    
    def _next_seq_num(self):
        """Incrementar e retornar próximo número de sequência"""
        self.seq_num += 1
        return self.seq_num
    
    def _send_message(self, message, addr):
        """
        Enviar mensagem UDP para endereço específico
        
        Args:
            message: Dicionário da mensagem
            addr: Tupla (ip, port)
        """
        data = json.dumps(message).encode('utf-8')
        self.socket.sendto(data, addr)
        
        msg_type = message['type']
        seq_num = message.get('seq_num', 'N/A')
        
        # Log detalhado para assignment
        if msg_type == "MISSION_ASSIGNMENT":
            mission_id = message['mission']['mission_id']
            print(f"[ML Server] → {addr[0]}:{addr[1]} | {msg_type} | seq={seq_num} | mission={mission_id}")
        else:
            print(f"[ML Server] → {addr[0]}:{addr[1]} | {msg_type} | seq={seq_num}")
    
    def _send_ack(self, seq_num, addr):
        """Enviar ACK"""
        ack = create_message("ACK", seq_num=seq_num)
        self._send_message(ack, addr)
    
    def _send_nack(self, seq_num, reason, addr):
        """Enviar NACK com razão"""
        nack = create_message("NACK", seq_num=seq_num, reason=reason)
        self._send_message(nack, addr)
    
    def _is_duplicate(self, rover_id, seq_num):
        """
        Verificar se mensagem é duplicada
        
        Args:
            rover_id: ID do rover
            seq_num: Número de sequência
        
        Returns:
            True se duplicado, False caso contrário
        """
        if seq_num in self.received_seq[rover_id]:
            return True
        
        # Adicionar à lista (manter últimos 100)
        self.received_seq[rover_id].append(seq_num)
        self.received_seq[rover_id] = self.received_seq[rover_id][-100:]
        
        return False
    
    def handle_request_mission(self, message, addr):
        """
        Processar REQUEST_MISSION
        
        Args:
            message: Dicionário da mensagem
            addr: Endereço do rover
        """
        rover_id = message["rover_id"]
        
        # Guardar endereço do rover
        self.rover_addresses[rover_id] = addr
        
        print(f"\n[ML Server] 📥 REQUEST_MISSION de {rover_id}")
        
        # ✅ PROTEÇÃO: Verificar se rover já tem missão (ERRO!)
        if self.mission_manager.is_rover_busy(rover_id):
            print(f"[ML Server] ⚠️ ERRO: {rover_id} já tem missão ativa!")
            print(f"[ML Server] ⚠️ Rover deveria estar IDLE antes de pedir missão!")
            self._send_nack(message.get("seq_num", 0), "ROVER_BUSY", addr)
            return
        
        # Obter próxima missão
        mission = self.mission_manager.get_next_mission()
        
        # Verificar se há missões disponíveis
        if mission is None:
            print(f"[ML Server] ⚠️ Sem missões disponíveis para {rover_id}")
            self._send_nack(message.get("seq_num", 0), "NO_MISSIONS", addr)
            return
        
        # Atribuir missão ao rover
        if not self.mission_manager.assign_mission(rover_id, mission):
            print(f"[ML Server] ❌ Falha ao atribuir missão a {rover_id}")
            self._send_nack(message.get("seq_num", 0), "ROVER_BUSY", addr)
            return
        
        # Criar MISSION_ASSIGNMENT
        assignment = create_message(
            "MISSION_ASSIGNMENT",
            seq_num=self._next_seq_num(),
            mission=mission
        )
        
        # Enviar
        self._send_message(assignment, addr)
        print(f"[ML Server] ✓ {mission['mission_id']} ({mission['type']}) → {rover_id}")
    
    def handle_mission_update(self, message):
        """
        Processar MISSION_UPDATE
        
        Args:
            message: Dicionário da mensagem
        """
        rover_id = message["rover_id"]
        mission_id = message["mission_id"]
        progress = message["progress"]
        
        # Atualizar progresso no Mission Manager
        success = self.mission_manager.update_progress(rover_id, mission_id, progress)
        
        if not success:
            print(f"[ML Server] ⚠️ Update inválido: {rover_id} - {mission_id}")
    
    def handle_mission_complete(self, message):
        """
        Processar MISSION_COMPLETE
        
        Args:
            message: Dicionário da mensagem
        """
        rover_id = message["rover_id"]
        mission_id = message["mission_id"]
        result = message["result"]
        
        print(f"\n[ML Server] 🏁 MISSION_COMPLETE de {rover_id}")
        
        # Completar missão no Mission Manager
        success = self.mission_manager.complete_mission(rover_id, mission_id, result)
        
        if not success:
            print(f"[ML Server] ⚠️ Conclusão inválida: {rover_id} - {mission_id}")
        else:
            print(f"[ML Server] ✓ {rover_id} agora IDLE - pode pedir nova missão")
    
    def handle_message(self, message, addr):
        """
        Processar mensagem recebida (router)
        
        Args:
            message: Dicionário da mensagem
            addr: Endereço do remetente
        """
        msg_type = message.get("type")
        seq_num = message.get("seq_num", 0)
        
        print(f"[ML Server] ← {addr[0]}:{addr[1]} | {msg_type} | seq={seq_num}")
        
        if msg_type == "REQUEST_MISSION":
            # REQUEST_MISSION não precisa de checksum (sem dados críticos)
            self.handle_request_mission(message, addr)
        
        elif msg_type == "MISSION_UPDATE":
            # Verificar checksum
            if not verify_checksum(message):
                print(f"[ML Server] ❌ Checksum inválido!")
                self._send_nack(seq_num, "INVALID_CHECKSUM", addr)
                return
            
            # Verificar duplicado
            rover_id = message["rover_id"]
            
            if not self._is_duplicate(rover_id, seq_num):
                self.handle_mission_update(message)
            else:
                print(f"[ML Server] ⚠️ Duplicado detectado: {rover_id} seq={seq_num}")
            
            # Enviar ACK (mesmo para duplicados)
            self._send_ack(seq_num, addr)
        
        elif msg_type == "MISSION_COMPLETE":
            # Verificar checksum
            if not verify_checksum(message):
                print(f"[ML Server] ❌ Checksum inválido!")
                self._send_nack(seq_num, "INVALID_CHECKSUM", addr)
                return
            
            # Verificar duplicado
            rover_id = message["rover_id"]
            
            if not self._is_duplicate(rover_id, seq_num):
                self.handle_mission_complete(message)
            else:
                print(f"[ML Server] ⚠️ Duplicado detectado: {rover_id} seq={seq_num}")
            
            # Enviar ACK
            self._send_ack(seq_num, addr)
        
        elif msg_type == "ACK":
            # ACK recebido (usado quando servidor envia algo que requer ACK)
            print(f"[ML Server] ✓ ACK recebido: seq={seq_num}")
        
        else:
            print(f"[ML Server] ⚠️ Tipo de mensagem desconhecido: {msg_type}")
    
    def listen(self):
        """Loop principal de escuta"""
        print("\n" + "="*70)
        print("🚀 MISSIONLINK SERVER ATIVO")
        print("="*70)
        print(f"Porta UDP: {self.port}")
        print(f"Missões na fila: {len(self.mission_manager.mission_queue)}")
        print(f"Auto-generate: {self.mission_manager.auto_generate}")
        print("="*70)
        print("\n[ML Server] 👂 A aguardar mensagens...\n")
        
        try:
            while True:
                # Receber mensagem UDP
                data, addr = self.socket.recvfrom(4096)
                
                try:
                    # Deserializar JSON
                    message = json.loads(data.decode('utf-8'))
                    
                    # Processar mensagem
                    self.handle_message(message, addr)
                    
                except json.JSONDecodeError:
                    print(f"[ML Server] ❌ Erro ao decodificar JSON de {addr}")
                except KeyError as e:
                    print(f"[ML Server] ❌ Campo em falta: {e}")
                except Exception as e:
                    print(f"[ML Server] ❌ Erro: {e}")
                    import traceback
                    traceback.print_exc()
        
        except KeyboardInterrupt:
            print("\n\n[ML Server] ⚠️ Interrompido pelo utilizador")
            self.close()
    
    def close(self):
        """Fechar servidor e mostrar estatísticas"""
        print("\n" + "="*70)
        print("📊 ESTATÍSTICAS FINAIS")
        print("="*70)
        
        # Mostrar estatísticas do Mission Manager
        self.mission_manager.print_status()
        
        # Fechar socket
        self.socket.close()
        print("[ML Server] ✓ Servidor fechado")
        print("="*70 + "\n")


# ============================================================================
# MAIN - EXECUTAR SERVIDOR
# ============================================================================

if __name__ == "__main__":
    # Configuração padrão
    HOST = '0.0.0.0'  # Escutar em todas as interfaces por omissão
    PORT = 5000

    # Uso: python3 ml_Server.py [HOST] [PORT]
    # Se for fornecido um argumento, tentamos interpretar como HOST ou PORT.
    # - 0 args: bind 0.0.0.0:5000
    # - 1 arg: se for numérico -> PORT, senão -> HOST
    # - 2 args: HOST PORT
    if len(sys.argv) == 2:
        arg = sys.argv[1]
        if arg.isdigit():
            PORT = int(arg)
        else:
            HOST = arg
    elif len(sys.argv) >= 3:
        HOST = sys.argv[1]
        try:
            PORT = int(sys.argv[2])
        except ValueError:
            print(f"Uso: python3 ml_Server.py [HOST] [PORT]")
            sys.exit(1)

    # Criar e iniciar servidor
    server = MissionLinkServer(
        host=HOST,
        port=PORT,
        auto_generate_missions=True
    )
    
    # Iniciar loop de escuta
    try:
        server.listen()
    except KeyboardInterrupt:
        print("\n[ML Server] Interrompido pelo utilizador")
        server.close()
    except Exception as e:
        print(f"\n[ML Server] ❌ Erro fatal: {e}")
        import traceback
        traceback.print_exc()
        server.close()
