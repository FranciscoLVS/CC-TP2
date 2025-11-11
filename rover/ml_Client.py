"""
MissionLink Client - Cliente UDP para Rover
Trabalho Prático 2 - Comunicações por Computador
Fase 3 - MissionLink (UDP)

Este cliente implementa:
- Protocolo UDP com fiabilidade (ACK/NACK, retransmissão, timeout)
- Comportamento IDLE-only (só pede missão quando IDLE)
- REQUEST_MISSION, MISSION_UPDATE, MISSION_COMPLETE
- Integração com RoverSimulator
"""
import socket
import json
import time
import sys
from rover_sim import RoverSimulator
from utils import calculate_checksum, verify_checksum, create_message, get_timestamp

# Configurações
ML_PORT_MOTHERSHIP = 5000
ML_TIMEOUT = 3.0  # segundos
ML_MAX_RETRIES = 5


class MissionLinkClient:
    """Cliente MissionLink (UDP) para Rover"""
    
    def __init__(self, rover_id, mothership_ip, mothership_port=ML_PORT_MOTHERSHIP):
        """
        Inicializar cliente ML
        
        Args:
            rover_id: ID do rover (ex: R-001)
            mothership_ip: IP da Nave-Mãe
            mothership_port: Porta UDP da Nave-Mãe
        """
        self.rover_id = rover_id
        self.mothership_ip = mothership_ip
        self.mothership_port = mothership_port
        self.seq_num = 0
        
        # Criar socket UDP
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.settimeout(ML_TIMEOUT)
        
        # Criar simulador
        self.simulator = RoverSimulator(rover_id, initial_battery=100.0)
        
        # Estado
        self.current_mission = None
        self.last_update_time = 0
        
        print(f"[{self.rover_id}] Cliente ML iniciado")
        print(f"[{self.rover_id}] Nave-Mãe: {mothership_ip}:{mothership_port}")
    
    def _next_seq_num(self):
        """Incrementar e retornar próximo número de sequência"""
        self.seq_num += 1
        return self.seq_num
    
    def _send_message(self, message):
        """
        Enviar mensagem UDP para Nave-Mãe
        
        Args:
            message: Dicionário da mensagem
        """
        data = json.dumps(message).encode('utf-8')
        self.socket.sendto(data, (self.mothership_ip, self.mothership_port))
        
        msg_type = message['type']
        seq_num = message.get('seq_num', 'N/A')
        print(f"[{self.rover_id}] → Nave-Mãe | {msg_type} | seq={seq_num}")
    
    def _receive_with_timeout(self, timeout=ML_TIMEOUT):
        """
        Receber mensagem com timeout
        
        Args:
            timeout: Timeout em segundos
        
        Returns:
            Dicionário da mensagem ou None se timeout
        """
        try:
            self.socket.settimeout(timeout)
            data, addr = self.socket.recvfrom(4096)
            message = json.loads(data.decode('utf-8'))
            
            msg_type = message.get('type')
            seq_num = message.get('seq_num', 'N/A')
            print(f"[{self.rover_id}] ← Nave-Mãe | {msg_type} | seq={seq_num}")
            
            return message
        
        except socket.timeout:
            print(f"[{self.rover_id}] ⏱️ Timeout ({timeout}s)")
            return None
        except json.JSONDecodeError:
            print(f"[{self.rover_id}] ❌ Erro ao decodificar JSON")
            return None
        except Exception as e:
            print(f"[{self.rover_id}] ❌ Erro: {e}")
            return None
    
    def _send_with_retry(self, message, expected_response="ACK"):
        """
        Enviar mensagem com retransmissão automática
        
        Args:
            message: Mensagem a enviar
            expected_response: Tipo de resposta esperada (ACK ou MISSION_ASSIGNMENT)
        
        Returns:
            Resposta recebida ou None se falhou
        """
        for attempt in range(ML_MAX_RETRIES):
            # Enviar mensagem
            self._send_message(message)
            
            # Aguardar resposta
            response = self._receive_with_timeout(ML_TIMEOUT)
            
            if response:
                # Verificar tipo
                if response['type'] == expected_response:
                    return response
                elif response['type'] == 'NACK':
                    reason = response.get('reason', 'UNKNOWN')
                    print(f"[{self.rover_id}] ❌ NACK recebido: {reason}")
                    return response
            
            # Retry
            if attempt < ML_MAX_RETRIES - 1:
                print(f"[{self.rover_id}] 🔄 Retry {attempt + 1}/{ML_MAX_RETRIES}")
        
        print(f"[{self.rover_id}] ❌ Falhou após {ML_MAX_RETRIES} tentativas")
        return None
    
    def _send_ack(self, seq_num):
        """Enviar ACK"""
        ack = create_message("ACK", seq_num=seq_num)
        self._send_message(ack)
    
    def request_mission(self):
        """
        Solicitar nova missão (SÓ QUANDO IDLE!)
        
        Returns:
            True se missão atribuída, False caso contrário
        """
        # ✅ VERIFICAÇÃO CRÍTICA: Só pedir se IDLE!
        if self.simulator.status != "IDLE":
            print(f"[{self.rover_id}] ⚠️ ERRO: Status={self.simulator.status}, não IDLE!")
            print(f"[{self.rover_id}] ⚠️ NÃO pode pedir missão!")
            return False
        
        print(f"\n[{self.rover_id}] 📤 Pedindo nova missão (status=IDLE)...")
        
        # Criar REQUEST_MISSION
        request = create_message(
            "REQUEST_MISSION",
            rover_id=self.rover_id,
            seq_num=self._next_seq_num(),
            timestamp=get_timestamp()
        )
        
        # Enviar com retry
        response = self._send_with_retry(request, expected_response="MISSION_ASSIGNMENT")
        
        if response is None:
            print(f"[{self.rover_id}] ❌ Falha ao obter missão")
            return False
        
        # Verificar se é NACK
        if response['type'] == 'NACK':
            reason = response.get('reason')
            if reason == 'NO_MISSIONS':
                print(f"[{self.rover_id}] ⚠️ Sem missões disponíveis")
            elif reason == 'ROVER_BUSY':
                print(f"[{self.rover_id}] ⚠️ ERRO: Nave-Mãe diz que já tenho missão!")
            return False
        
        # Recebeu MISSION_ASSIGNMENT
        # Verificar checksum
        if not verify_checksum(response):
            print(f"[{self.rover_id}] ❌ Checksum inválido!")
            return False
        
        # Enviar ACK
        self._send_ack(response['seq_num'])
        
        # Extrair missão
        mission = response['mission']
        self.current_mission = mission
        
        # Iniciar missão no simulador
        success = self.simulator.start_mission(mission)
        
        if success:
            self.last_update_time = time.time()
            print(f"[{self.rover_id}] ✅ Missão {mission['mission_id']} recebida!")
            return True
        else:
            print(f"[{self.rover_id}] ❌ Falha ao iniciar missão no simulador")
            self.current_mission = None
            return False
    
    def send_update(self):
        """
        Enviar update de progresso
        
        Returns:
            True se sucesso, False se falhou
        """
        if self.current_mission is None:
            return False
        
        # Criar MISSION_UPDATE
        update = create_message(
            "MISSION_UPDATE",
            rover_id=self.rover_id,
            mission_id=self.current_mission['mission_id'],
            progress=int(self.simulator.mission_progress),
            seq_num=self._next_seq_num(),
            timestamp=get_timestamp()
        )
        
        # Enviar com retry
        response = self._send_with_retry(update, expected_response="ACK")
        
        if response and response['type'] == 'ACK':
            self.last_update_time = time.time()
            return True
        
        return False
    
    def send_mission_complete(self, result="SUCCESS"):
        """
        Enviar conclusão de missão
        
        Args:
            result: Resultado (SUCCESS, FAILED, ABORTED)
        
        Returns:
            True se sucesso, False se falhou
        """
        if self.current_mission is None:
            return False
        
        print(f"\n[{self.rover_id}] 🏁 Enviando MISSION_COMPLETE...")
        
        # Criar MISSION_COMPLETE
        complete = create_message(
            "MISSION_COMPLETE",
            rover_id=self.rover_id,
            mission_id=self.current_mission['mission_id'],
            seq_num=self._next_seq_num(),
            timestamp=get_timestamp(),
            result=result
        )
        
        # Enviar com retry
        response = self._send_with_retry(complete, expected_response="ACK")
        
        if response and response['type'] == 'ACK':
            print(f"[{self.rover_id}] ✅ COMPLETE confirmado pela Nave-Mãe")
            
            # Completar no simulador
            self.simulator.complete_mission(result)
            self.current_mission = None
            self.last_update_time = 0
            
            print(f"[{self.rover_id}] ✅ Status: IDLE - pode pedir nova missão")
            return True
        
        return False
    
    def run(self):
        """Loop principal do rover (comportamento IDLE-only)"""
        print(f"\n{'='*70}")
        print(f"🤖 ROVER {self.rover_id} ATIVO")
        print(f"{'='*70}")
        print(f"Comportamento: IDLE-only REQUEST_MISSION")
        print(f"Nave-Mãe: {self.mothership_ip}:{self.mothership_port}")
        print(f"{'='*70}\n")
        
        try:
            while True:
                time.sleep(1)  # Tick de 1 segundo
                
                # ============================================================
                # ESTADO: IDLE
                # ============================================================
                if self.simulator.status == "IDLE":
                    # ✅ SÓ AQUI PODE PEDIR MISSÃO!
                    print(f"[{self.rover_id}] Status: IDLE - ✅ Pode pedir missão")
                    
                    if self.request_mission():
                        # Missão atribuída, mudar para IN_MISSION
                        continue
                    else:
                        # Falhou, tentar outra vez em 5 segundos
                        time.sleep(5)
                
                # ============================================================
                # ESTADO: IN_MISSION
                # ============================================================
                elif self.simulator.status == "IN_MISSION":
                    # ❌ NÃO PODE PEDIR MISSÃO! Executa a atual
                    
                    # Executar passo da missão
                    still_running = self.simulator.execute_mission(delta_time=1.0)
                    
                    # Enviar update periódico
                    if self.current_mission:
                        update_interval = self.current_mission.get('update_interval', 120)
                        
                        if time.time() - self.last_update_time >= update_interval:
                            print(f"\n[{self.rover_id}] 📊 Update periódico: {self.simulator.mission_progress:.1f}%")
                            self.send_update()
                    
                    # Verificar se completou
                    if not still_running:
                        if self.simulator.status == "CHARGING":
                            # Abortada por bateria
                            self.send_mission_complete("ABORTED")
                        else:
                            # Completa com sucesso
                            self.send_mission_complete("SUCCESS")
                
                # ============================================================
                # ESTADO: CHARGING
                # ============================================================
                elif self.simulator.status == "CHARGING":
                    # Carregar bateria
                    still_charging = self.simulator.charge_battery(delta_time=1.0)
                    
                    if not still_charging:
                        # Bateria completa, volta para IDLE
                        print(f"[{self.rover_id}] ✅ Bateria completa - status: IDLE")
                
                # ============================================================
                # ESTADO: ERROR
                # ============================================================
                elif self.simulator.status == "ERROR":
                    print(f"[{self.rover_id}] ❌ ERRO - parando...")
                    break
        
        except KeyboardInterrupt:
            print(f"\n\n[{self.rover_id}] ⚠️ Interrompido pelo utilizador")
        
        finally:
            self.close()
    
    def close(self):
        """Fechar cliente"""
        print(f"\n[{self.rover_id}] Status final:")
        self.simulator.print_status()
        self.socket.close()
        print(f"[{self.rover_id}] ✓ Cliente fechado")


# ============================================================================
# MAIN - EXECUTAR CLIENTE
# ============================================================================

if __name__ == "__main__":
    # Verificar argumentos
    if len(sys.argv) < 3:
        print("Uso: python3 ml_Client.py <ROVER_ID> <MOTHERSHIP_IP> [PORT]")
        print("Exemplo: python3 ml_Client.py R-001 127.0.0.1 5000")
        sys.exit(1)
    
    rover_id = sys.argv[1]
    mothership_ip = sys.argv[2]
    mothership_port = int(sys.argv[3]) if len(sys.argv) > 3 else ML_PORT_MOTHERSHIP
    
    # Criar e executar cliente
    client = MissionLinkClient(rover_id, mothership_ip, mothership_port)
    
    try:
        client.run()
    except Exception as e:
        print(f"\n[{rover_id}] ❌ Erro fatal: {e}")
        import traceback
        traceback.print_exc()
        client.close()
