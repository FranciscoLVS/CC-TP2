""".
MissionLink Client - Cliente UDP para Rover (PROTOCOLO BINÁRIO)
Trabalho Prático 2 - Comunicações por Computador
Fase 3 - MissionLink (UDP) com encoding binário

Este cliente implementa:
- Protocolo UDP BINÁRIO com fiabilidade
- Comportamento IDLE-only (só pede missão quando IDLE)
- REQUEST_MISSION, MISSION_UPDATE, MISSION_COMPLETE
- Integração com RoverSimulator
- Integração OPCIONAL com TelemetryStream (TCP) - DESIGN INTENCIONAL
  * Simplifica deployment (1 processo vs 2 por rover)
  * Garante estado partilhado do RoverSimulator entre protocolos
  * Gestão de lifecycle unificada
"""
import socket
import time
import sys
from pathlib import Path

# Add parent directory to path for common module
sys.path.insert(0, str(Path(__file__).parent.parent))

from common import (
    decode_message, encode_request_mission, encode_mission_update,
    encode_mission_complete, encode_ack, get_timestamp
)

# Import local modules from rover directory
from rover.rover_sim import RoverSimulator
from rover.telemetry_client_binary import TelemetryClient

# Configurações
ML_PORT_MOTHERSHIP = 5000
ML_TIMEOUT = 3.0  # segundos
ML_MAX_RETRIES = 5
BUFFER_SIZE = 2048  # bytes
UPDATE_INTERVAL = 10  # segundos entre updates (padrão: 120 para produção, 10 para testes)

# ========================
# LOGGING SETUP
# ========================

LOG_DIR = "logs"

def setup_logging(rover_id):
    """Redireciona stdout e stderr para um ficheiro de log e para a consola."""
    import os
    
    # Criar diretoria de logs se não existir
    log_path = Path(__file__).parent.joinpath(LOG_DIR)
    os.makedirs(log_path, exist_ok=True)
    
    log_file = log_path.joinpath(f"rover-{rover_id}.log")
    
    # Manter uma referência ao stdout e stderr originais
    original_stdout = sys.stdout
    original_stderr = sys.stderr
    
    # Abrir o ficheiro de log em modo 'append'
    log_f = open(log_file, 'a', encoding='utf-8')
    
    class Tee:
        """Classe que duplica a saída para a consola e para o ficheiro."""
        def __init__(self, console, file):
            self.console = console
            self.file = file
        
        def write(self, message):
            self.console.write(message)
            self.file.write(message)
            self.flush()
        
        def flush(self):
            self.console.flush()
            self.file.flush()
            
        def fileno(self):
            return self.console.fileno()

    # Redirecionar stdout e stderr
    sys.stdout = Tee(original_stdout, log_f)
    sys.stderr = Tee(original_stderr, log_f)
    
    print(f"\n[LOGGING] A saída será guardada em: {log_file}")


# ========================
# CLIENTE
# ========================

class MissionLinkClient:
    """Cliente MissionLink (UDP) para Rover"""
    
    def __init__(self, rover_id, mothership_ip, ml_port=ML_PORT_MOTHERSHIP, ts_port=None):
        """
        Inicializar cliente ML + TS
        
        Args:
            rover_id: ID do rover (ex: R-001)
            mothership_ip: IP da Nave-Mãe
            ml_port: Porta UDP da Nave-Mãe (MissionLink)
            ts_port: Porta TCP da Nave-Mãe (TelemetryStream) - se None, TS não é iniciado
        """
        self.rover_id = rover_id
        self.mothership_ip = mothership_ip
        self.mothership_port = ml_port
        self.seq_num = 0
        
        # Criar socket UDP
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.settimeout(ML_TIMEOUT)
        
        # Criar simulador
        self.simulator = RoverSimulator(rover_id, initial_battery=100.0)
        
        # Estado
        self.current_mission = None
        self.last_update_time = 0
        
        # TelemetryStream (TCP) - opcional
        self.telemetry_client = None
        if ts_port is not None:
            try:
                print(f"[{self.rover_id}] Inicializando TelemetryStream Client...")
                self.telemetry_client = TelemetryClient(
                    rover_sim=self.simulator,
                    nave_host=mothership_ip,
                    nave_port=ts_port,
                    interval=2.0  # Enviar telemetria a cada 2 segundos
                )
                self.telemetry_client.start()
                print(f"[{self.rover_id}] ✅ TelemetryStream iniciado: {mothership_ip}:{ts_port}")
            except Exception as e:
                print(f"[{self.rover_id}] ⚠️ Erro ao iniciar TelemetryStream: {e}")
        
        print(f"[{self.rover_id}] Cliente ML iniciado (BINÁRIO)")
        print(f"[{self.rover_id}] Nave-Mãe: {mothership_ip}:{ml_port}")
    
    def _next_seq_num(self):
        """Incrementar e retornar próximo número de sequência"""
        self.seq_num += 1
        return self.seq_num
    
    def _send_packet(self, packet):
        """
        Enviar pacote binário UDP
        
        Args:
            packet: bytes
        """
        self.socket.sendto(packet, (self.mothership_ip, self.mothership_port))
    
    def _receive_with_timeout(self, expected_seq_num=None, timeout=ML_TIMEOUT):
        """
        Receber mensagem com timeout, validando o número de sequência.

        Args:
            expected_seq_num: Número de sequência esperado. Se None, não valida.
            timeout: Timeout em segundos.

        Returns:
            Dict ou None se timeout.
        """
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                # Calcular timeout restante para o socket não bloquear indefinidamente
                remaining_timeout = timeout - (time.time() - start_time)
                if remaining_timeout <= 0:
                    break

                self.socket.settimeout(remaining_timeout)
                data, addr = self.socket.recvfrom(BUFFER_SIZE)
                message = decode_message(data)

                msg_type = message.get('type')
                seq_num = message.get('seq_num', 'N/A')
                print(f"[{self.rover_id}] ← Nave-Mãe | {msg_type} | seq={seq_num}")

                # Validar o número de sequência se esperado
                if expected_seq_num is not None and seq_num != expected_seq_num:
                    print(
                        f"[{self.rover_id}] ⚠️ seq_num incorreto! "
                        f"Esperado={expected_seq_num}, Recebido={seq_num}. Ignorando."
                    )
                    continue  # Ignorar pacote e continuar à espera

                return message

            except socket.timeout:
                # Este timeout é do socket.recvfrom, o loop principal tratará o timeout geral
                continue
            except ValueError as e:
                print(f"[{self.rover_id}] ❌ Erro ao descodificar: {e}")
                continue
            except Exception as e:
                print(f"[{self.rover_id}] ❌ Erro no receive: {e}")
                continue
        
        print(f"[{self.rover_id}] ⏱️ Timeout ({timeout}s)")
        return None
    
    def request_mission(self):
        """
        Pedir nova missão à Nave-Mãe
        
        Returns:
            bool: True se missão atribuída
        """
        print(f"\n[{self.rover_id}] 📤 Pedindo nova missão (status={self.simulator.status})...")
        
        # Enviar REQUEST_MISSION
        seq_num = self._next_seq_num()
        packet = encode_request_mission(self.rover_id, seq_num, get_timestamp())
        
        for attempt in range(1, ML_MAX_RETRIES + 1):
            print(
                f"[{self.rover_id}] → Nave-Mãe | REQUEST_MISSION | "
                f"seq={seq_num} | tentativa={attempt}"
            )
            self._send_packet(packet)
            
            # Aguardar MISSION_ASSIGNMENT ou NACK
            response = self._receive_with_timeout(expected_seq_num=seq_num)
            
            if response is None:
                if attempt < ML_MAX_RETRIES:
                    print(f"[{self.rover_id}] ⚠️ Sem resposta, retransmitindo...")
                    continue
                else:
                    print(f"[{self.rover_id}] ❌ Falha após {ML_MAX_RETRIES} tentativas")
                    return False
            
            if response['type'] == 'NACK':
                reason = response.get('reason', 'UNKNOWN')
                print(f"[{self.rover_id}] ❌ NACK recebido: {reason}")
                
                # Se o servidor diz que estamos ocupados, limpar estado local para sincronizar
                if reason == 'ROVER_BUSY':
                    print(f"[{self.rover_id}] ⚠️ Servidor pensa que ainda temos missão. Limpando estado local.")
                    self.current_mission = None
                    self.last_update_time = 0
                    # Aguardar um pouco antes de tentar novamente
                    time.sleep(2.0)
                
                return False
            
            if response['type'] == 'MISSION_ASSIGNMENT':
                mission = response['mission']
                mission_id = mission['mission_id']
                mission_type = mission['type']
                mission_duration = mission['duration']
                
                # Calcular bateria necessária para completar a missão
                from rover_sim import RoverSimulator
                battery_drain_rate = RoverSimulator.BATTERY_DRAIN.get(mission_type, 0.05)  # %/segundo
                battery_required = battery_drain_rate * mission_duration
                current_battery = self.simulator.battery
                
                # Adicionar margem de segurança de 5%
                safety_margin = 5.0
                battery_needed = battery_required + safety_margin
                
                print(f"\n[{self.rover_id}] 📊 Análise de Bateria:")
                print(f"[{self.rover_id}]   Missão: {mission_id} ({mission_type}, {mission_duration}s)")
                print(f"[{self.rover_id}]   Bateria atual: {current_battery:.1f}%")
                print(
                    f"[{self.rover_id}]   Bateria necessária: {battery_needed:.1f}% "
                    f"(consumo: {battery_required:.1f}% + margem: {safety_margin:.1f}%)"
                )
                
                # Verificar se tem bateria suficiente
                if current_battery < battery_needed:
                    deficit = battery_needed - current_battery
                    
                    print(f"[{self.rover_id}] ❌ BATERIA INSUFICIENTE! Faltam {deficit:.1f}%")
                    print(
                        f"[{self.rover_id}] ❌ Rejeitando missão {mission_id} - "
                        f"entrando em modo CHARGING"
                    )
                    
                    # Enviar ACK para não deixar servidor esperando
                    ack_packet = encode_ack(response['seq_num'])
                    self._send_packet(ack_packet)
                    print(f"[{self.rover_id}] → Nave-Mãe | ACK | seq={response['seq_num']}")
                    
                    # Enviar MISSION_COMPLETE ABORTED com retry loop
                    seq_num = self._next_seq_num()
                    complete_packet = encode_mission_complete(
                        self.rover_id, mission_id, "ABORTED", seq_num, get_timestamp()
                    )
                    
                    print(f"[{self.rover_id}] 🏁 Enviando MISSION_COMPLETE (ABORTED)...")
                    print(f"[{self.rover_id}] 🔍 DEBUG Hex: {complete_packet[:16].hex()}")
                    
                    # Retry loop para garantir entrega
                    rejection_confirmed = False
                    for attempt in range(1, ML_MAX_RETRIES + 1):
                        print(f"[{self.rover_id}] → Nave-Mãe | MISSION_COMPLETE (ABORTED) | seq={seq_num}")
                        self._send_packet(complete_packet)
                        
                        # Aguardar ACK
                        response_ack = self._receive_with_timeout(
                            expected_seq_num=seq_num, timeout=2.0
                        )
                        
                        if response_ack and response_ack['type'] == 'ACK':
                            print(f"[{self.rover_id}] ✅ Rejeição confirmada pela Nave-Mãe")
                            rejection_confirmed = True
                            break
                        
                        if attempt < ML_MAX_RETRIES:
                            print(f"[{self.rover_id}] ⚠️ Sem ACK para ABORT, retransmitindo...")
                    
                    if not rejection_confirmed:
                        print(f"[{self.rover_id}] ❌ Falha ao confirmar ABORT após {ML_MAX_RETRIES} tentativas")
                        # Mesmo sem confirmação, temos que abortar localmente
                    
                    # Mudar para modo CHARGING
                    self.simulator.status = "CHARGING"
                    return False
                
                print(f"[{self.rover_id}] ✅ Bateria suficiente! Aceitando missão...")
                
                # Enviar ACK
                ack_packet = encode_ack(response['seq_num'])
                self._send_packet(ack_packet)
                print(f"[{self.rover_id}] → Nave-Mãe | ACK | seq={response['seq_num']}")
                
                # Iniciar missão
                mission = response['mission']
                self.current_mission = mission
                self.last_update_time = time.time()  # Inicializar tempo do primeiro update
                
                # Iniciar simulador (não imprime nada)
                self.simulator.start_mission(mission)
                
                # Imprimir info da missão uma única vez
                print(f"\n[{self.rover_id}] 🚀 Missão iniciada: {mission['mission_id']}")
                print(f"[{self.rover_id}]    Tipo: {mission['type']}")
                print(f"[{self.rover_id}]    Duração: {mission['duration']}s")
                print(
                    f"[{self.rover_id}]    Alvo: "
                    f"({mission['target']['x']:.1f}, {mission['target']['y']:.1f})"
                )
                
                return True
        
        return False
    
    def send_mission_update(self):
        """
        Enviar update de progresso
        
        Returns:
            bool: True se ACK recebido
        """
        if self.current_mission is None:
            return False
        
        mission_id = self.current_mission['mission_id']
        progress = int(self.simulator.mission_progress)
        
        print(f"\n[{self.rover_id}] 📊 Update periódico: {progress}%")
        
        # Enviar MISSION_UPDATE
        seq_num = self._next_seq_num()
        packet = encode_mission_update(
            self.rover_id, mission_id, progress, seq_num, get_timestamp()
        )
        
        for attempt in range(1, ML_MAX_RETRIES + 1):
            print(f"[{self.rover_id}] → Nave-Mãe | MISSION_UPDATE | seq={seq_num}")
            self._send_packet(packet)
            
            # Aguardar ACK
            response = self._receive_with_timeout(expected_seq_num=seq_num)
            
            if response is None:
                if attempt < ML_MAX_RETRIES:
                    print(f"[{self.rover_id}] ⚠️ Sem ACK, retransmitindo...")
                    continue
                else:
                    print(f"[{self.rover_id}] ❌ Falha após {ML_MAX_RETRIES} tentativas")
                    return False
            
            if response['type'] == 'ACK':
                return True
            elif response['type'] == 'NACK':
                reason = response.get('reason', 'UNKNOWN')
                print(f"[{self.rover_id}] ❌ NACK recebido: {reason}")
                return False
        
        return False
    
    def send_mission_complete(self, result):
        """
        Enviar conclusão de missão
        
        Args:
            result: 'SUCCESS', 'FAILED' ou 'ABORTED'
        
        Returns:
            bool: True se ACK recebido
        """
        if self.current_mission is None:
            return False
        
        mission_id = self.current_mission['mission_id']
        
        print(f"\n[{self.rover_id}] 🏁 Enviando MISSION_COMPLETE...")
        
        # Enviar MISSION_COMPLETE
        seq_num = self._next_seq_num()
        packet = encode_mission_complete(
            self.rover_id, mission_id, result, seq_num, get_timestamp()
        )
        
        # DEBUG: Hex dump do pacote gerado
        print(f"[{self.rover_id}] 🔍 DEBUG Hex: {packet[:16].hex()}")
        
        for attempt in range(1, ML_MAX_RETRIES + 1):
            print(f"[{self.rover_id}] → Nave-Mãe | MISSION_COMPLETE | seq={seq_num}")
            self._send_packet(packet)
            
            # Aguardar ACK
            response = self._receive_with_timeout(expected_seq_num=seq_num)
            
            if response is None:
                if attempt < ML_MAX_RETRIES:
                    print(f"[{self.rover_id}] ⚠️ Sem ACK, retransmitindo...")
                    continue
                else:
                    print(f"[{self.rover_id}] ❌ Falha após {ML_MAX_RETRIES} tentativas")
                    return False
            
            if response['type'] == 'ACK':
                print(f"[{self.rover_id}] ✅ COMPLETE confirmado pela Nave-Mãe")
                print(f"[{self.rover_id}] Status: {self.simulator.status} - pode pedir nova missão")
                self.current_mission = None
                self.last_update_time = 0
                return True
            elif response['type'] == 'NACK':
                reason = response.get('reason', 'UNKNOWN')
                print(f"[{self.rover_id}] ❌ NACK recebido: {reason}")
                # Se servidor não reconhece missão, limpar estado local
                if reason == 'UNKNOWN_MISSION':
                    print(f"[{self.rover_id}] ⚠️ Servidor não reconhece missão, limpando estado local")
                    self.current_mission = None
                    self.last_update_time = 0
                return False
        
        return False
    
    def run(self):
        """Loop principal do cliente"""
        print("\n" + "=" * 70)
        print(f"🤖 ROVER {self.rover_id} ATIVO (PROTOCOLO BINÁRIO)")
        print("=" * 70)
        print(f"Comportamento: IDLE-only REQUEST_MISSION")
        print(f"Nave-Mãe: {self.mothership_ip}:{self.mothership_port}")
        print(f"Encoding: BINÁRIO (struct + CRC32)")
        print("=" * 70)
        print()
        
        while True:
            try:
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
                    
                    # Verificar se ainda temos missão (pode ter sido limpa após COMPLETE)
                    if self.current_mission is None:
                        print(
                            f"[{self.rover_id}] ⚠️ Status IN_MISSION mas sem missão ativa, "
                            f"aguardando..."
                        )
                        time.sleep(1)
                        continue
                    
                    # Executar passo da missão
                    still_running = self.simulator.execute_mission(delta_time=1.0)
                    
                    # Enviar update periódico
                    now = time.time()
                    update_interval = self.current_mission.get('update_interval', UPDATE_INTERVAL)
                    time_since_last = now - self.last_update_time
                    
                    # Debug: mostrar progresso
                    if int(time_since_last) % 5 == 0 and time_since_last > 0:  # A cada 5 segundos
                        print(
                            f"[{self.rover_id}] ⏱️ Progresso: {self.simulator.mission_progress:.1f}% | "
                            f"Próximo update em: {update_interval - time_since_last:.0f}s"
                        )
                    
                    if time_since_last >= update_interval:
                        self.send_mission_update()
                        self.last_update_time = now
                    
                    # Verificar se missão completou
                    if not still_running:
                        mission_id = self.current_mission['mission_id']
                        
                        if self.simulator.status == "CHARGING":
                            # Abortada por bateria
                            print(
                                f"\n[{self.rover_id}] ⚠️ Missão {mission_id} "
                                f"ABORTADA (bateria baixa)!"
                            )
                            self.simulator.complete_mission("ABORTED")  # Atualizar status do simulador
                            self.send_mission_complete("ABORTED")
                        else:
                            # Completa com sucesso
                            print(f"\n[{self.rover_id}] ✅ Missão {mission_id} COMPLETA!")
                            self.simulator.complete_mission("SUCCESS")  # Atualizar status do simulador
                            self.send_mission_complete("SUCCESS")
                    
                    time.sleep(1)
                
                elif self.simulator.status == "CHARGING":
                    # Carregar bateria
                    old_battery = self.simulator.battery
                    self.simulator.battery = min(
                        100.0, self.simulator.battery + self.simulator.charging_rate
                    )
                    print(
                        f"[{self.rover_id}] 🔋 Carregando bateria: {old_battery:.1f}% → "
                        f"{self.simulator.battery:.1f}%"
                    )
                    
                    # Se bateria cheia, voltar para IDLE
                    if self.simulator.battery >= 100.0:
                        print(f"[{self.rover_id}] ✅ Bateria recarregada: 100%")
                        self.simulator.status = "IDLE"
                    
                    time.sleep(1)  # Carregar a cada segundo
                
                elif self.simulator.status == "ERROR":
                    print(f"[{self.rover_id}] ❌ ERRO CRÍTICO")
                    break
                
                else:
                    time.sleep(1)
            
            except KeyboardInterrupt:
                print(f"\n[{self.rover_id}] Encerrando cliente...")
                if self.telemetry_client:
                    print(f"[{self.rover_id}] Parando TelemetryStream...")
                    self.telemetry_client.stop()
                break
            except Exception as e:
                print(f"[{self.rover_id}] ❌ Erro: {e}")
                import traceback
                traceback.print_exc()
                time.sleep(5)


def main():
    """Entry point"""
    if len(sys.argv) < 3:
        print("Uso: python3 ml_Client_binary.py <rover_id> <mothership_ip> [ml_port] [ts_port]")
        print("")
        print("Exemplos:")
        print("  Localhost (ML apenas):  python3 ml_Client_binary.py R-001 127.0.0.1 5000")
        print("  Localhost (ML + TS):    python3 ml_Client_binary.py R-001 127.0.0.1 5000 5001")
        print("  CORE (ML + TS):         python3 ml_Client_binary.py R-001 10.0.10.20 5000 6000")
        sys.exit(1)
    
    rover_id = sys.argv[1]
    mothership_ip = sys.argv[2]
    ml_port = int(sys.argv[3]) if len(sys.argv) > 3 else ML_PORT_MOTHERSHIP
    ts_port = int(sys.argv[4]) if len(sys.argv) > 4 else None
    
    # Configurar logging
    setup_logging(rover_id)
    
    # Criar e executar cliente
    client = MissionLinkClient(rover_id, mothership_ip, ml_port, ts_port)
    client.run()


if __name__ == "__main__":
    main()
