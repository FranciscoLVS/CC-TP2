"""
TelemetryStream Client - Cliente TCP para Rover (PROTOCOLO BINÁRIO)
Trabalho Prático 2 - Comunicações por Computador
Fase 4 - TelemetryStream (TCP) com encoding binário

Este cliente implementa:
- Protocolo TCP BINÁRIO
- Checksum CRC32 (4 bytes)
- Envio periódico de telemetria (padrão: 2 segundos)
- Execução em thread daemon (não bloqueia programa principal)
- Auto-reconnect em caso de falha
"""
import socket
import threading
import time
import sys
from pathlib import Path

# Add parent directory to path for common module
sys.path.insert(0, str(Path(__file__).parent.parent))

from common import encode_telemetry


class TelemetryClient:
    """Cliente TelemetryStream (TCP) para Rover - BINÁRIO"""
    
    def __init__(self, rover_sim, nave_host, nave_port=5001, interval=2.0):
        """
        Inicializar cliente TS
        
        Args:
            rover_sim: Instância de RoverSimulator
            nave_host: IP/hostname da Nave-Mãe
            nave_port: Porta TCP do servidor TS (padrão 5001)
            interval: Intervalo entre envios em segundos (padrão 2.0)
        """
        self.rover_sim = rover_sim
        self.nave_host = nave_host
        self.nave_port = nave_port
        self.interval = interval
        
        self.socket = None
        self.running = False
        self.connected = False
        self.thread = None
        self.seq_num = 0
        
        # Estatísticas
        self.stats = {
            "messages_sent": 0,
            "errors": 0,
            "last_send_time": None
        }
    
    def connect(self):
        """
        Conectar ao servidor TCP
        
        Returns:
            bool: True se conectou com sucesso
        """
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(5.0)  # Timeout de 5 segundos
            self.socket.connect((self.nave_host, self.nave_port))
            self.connected = True
            print(f"[{self.rover_sim.rover_id}] 📡 TelemetryStream conectado: "
                  f"{self.nave_host}:{self.nave_port} (BINÁRIO)")
            return True
        except Exception as e:
            print(f"[{self.rover_sim.rover_id}] ⚠️ Erro ao conectar TelemetryStream: {e}")
            self.connected = False
            return False
    
    def send_telemetry(self):
        """
        Enviar telemetria atual (BINÁRIO)
        
        Returns:
            bool: True se enviou com sucesso
        """
        if not self.connected:
            return False
        
        try:
            # Obter telemetria do simulador
            telemetry = self.rover_sim.get_telemetry()
            
            # Incrementar seq_num
            self.seq_num += 1
            
            # Preparar dados para encoding binário
            mission_id = None
            mission_type = None
            mission_progress = None
            
            if 'mission' in telemetry:
                mission_id = telemetry['mission']['mission_id']
                mission_type = telemetry['mission']['type']
                mission_progress = telemetry['mission']['progress']
            
            # Codificar em binário
            packet = encode_telemetry(
                rover_id=telemetry['rover_id'],
                timestamp=telemetry['timestamp'],
                battery=telemetry['battery'],
                position_x=telemetry['position']['x'],
                position_y=telemetry['position']['y'],
                status=telemetry['status'],
                velocity=telemetry['velocity'],
                temperature=telemetry['temperature'],
                mission_id=mission_id,
                mission_type=mission_type,
                mission_progress=mission_progress,
                seq_num=self.seq_num
            )
            
            # Enviar via TCP
            self.socket.sendall(packet)
            
            self.stats["messages_sent"] += 1
            self.stats["last_send_time"] = time.time()
            
            return True
        
        except BrokenPipeError:
            print(f"[{self.rover_sim.rover_id}] 🔌 Conexão TelemetryStream perdida (broken pipe)")
            self.connected = False
            return False
        except ConnectionResetError:
            print(f"[{self.rover_sim.rover_id}] 🔌 Conexão TelemetryStream resetada")
            self.connected = False
            return False
        except Exception as e:
            print(f"[{self.rover_sim.rover_id}] ⚠️ Erro ao enviar telemetria: {e}")
            self.stats["errors"] += 1
            return False
    
    def run_loop(self):
        """Loop principal de envio de telemetria (executa em thread)"""
        print(f"[{self.rover_sim.rover_id}] 🚀 TelemetryStream iniciado "
              f"(intervalo: {self.interval}s, protocolo: BINÁRIO)")
        
        while self.running:
            if self.connected:
                # Enviar telemetria
                success = self.send_telemetry()
                
                if not success:
                    # Tentar reconectar após 5 segundos
                    print(f"[{self.rover_sim.rover_id}] 🔄 Tentando reconectar "
                          f"TelemetryStream em 5s...")
                    time.sleep(5.0)
                    
                    # Fechar socket antigo
                    try:
                        if self.socket:
                            self.socket.close()
                    except:
                        pass
                    
                    # Tentar reconectar
                    self.connect()
            else:
                # Tentar conectar
                self.connect()
                if not self.connected:
                    time.sleep(5.0)  # Aguardar antes de tentar novamente
            
            # Aguardar intervalo antes do próximo envio
            time.sleep(self.interval)
    
    def start(self):
        """
        Iniciar cliente (em thread daemon)
        
        Returns:
            bool: True se iniciou com sucesso
        """
        if self.running:
            print(f"[{self.rover_sim.rover_id}] ⚠️ TelemetryStream já está ativo")
            return True
        
        # Conectar ao servidor
        if not self.connect():
            return False
        
        # Iniciar thread de envio
        self.running = True
        self.thread = threading.Thread(target=self.run_loop, daemon=True)
        self.thread.start()
        
        return True
    
    def stop(self):
        """Parar cliente"""
        if not self.running:
            return
        
        print(f"[{self.rover_sim.rover_id}] 🛑 Encerrando TelemetryStream...")
        self.running = False
        self.connected = False
        
        # Aguardar thread terminar (máximo 3 segundos)
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=3.0)
        
        # Fechar socket
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        
        print(f"[{self.rover_sim.rover_id}] ✓ TelemetryStream encerrado")
    
    def get_stats(self):
        """Obter estatísticas do cliente"""
        stats = self.stats.copy()
        stats["connected"] = self.connected
        stats["running"] = self.running
        return stats


# ========================
# TESTE STANDALONE
# ========================

if __name__ == "__main__":
    import sys
    import os
    
    # Adicionar path do rover_sim
    sys.path.insert(0, os.path.dirname(__file__))
    
    from rover_sim import RoverSimulator
    
    print("\n🧪 Teste do Cliente TelemetryStream (BINÁRIO)\n")
    
    # Criar rover simulado
    rover = RoverSimulator("R-TEST", initial_battery=100.0, initial_position=(10.0, 20.0))
    
    # Criar cliente TS
    ts_client = TelemetryClient(
        rover_sim=rover,
        nave_host="127.0.0.1",
        nave_port=5001,
        interval=2.0
    )
    
    # Iniciar cliente
    if ts_client.start():
        print("\n✅ TelemetryStream ativo! Enviando telemetria a cada 2s...")
        print("   (Protocolo BINÁRIO com CRC32)")
        print("   (Pressiona Ctrl+C para parar)\n")
        
        try:
            # Simular mudanças de estado durante 10 segundos
            for i in range(5):
                time.sleep(2)
                
                if i == 1:
                    # Simular mudança de estado
                    print("\n4️⃣  Simulando mudança: bateria=85%, status=IN_MISSION")
                    rover.battery = 85.0
                    rover.status = "IN_MISSION"
                    rover.current_mission = {
                        "mission_id": "M-TEST-001",
                        "type": "PATROL_AREA",
                        "area": (0, 0, 500, 500)
                    }
                    rover.mission_progress = 35.0
                
                if i == 3:
                    # Simular progresso e movimento
                    print("\n5️⃣  Simulando progresso: bateria=70%, posição=(15, 25)")
                    rover.battery = 70.0
                    rover.position = [15.0, 25.0]
                    rover.mission_progress = 65.0
            
            time.sleep(2)  # Aguardar última telemetria
            
            # Mostrar estatísticas
            stats = ts_client.get_stats()
            print(f"\n6️⃣  Estatísticas finais:")
            print(f"   - Mensagens enviadas: {stats['messages_sent']}")
            print(f"   - Erros: {stats['errors']}")
            print(f"   - Conectado: {stats['connected']}")
            
        except KeyboardInterrupt:
            print("\n\n⚠️  Interrompido pelo utilizador")
        finally:
            ts_client.stop()
            print("\n✅ Cliente encerrado\n")
    else:
        print("\n❌ Falha ao iniciar TelemetryStream")
        print("   (Certifica-te que o servidor está ativo no IP/porta especificados)\n")
        sys.exit(1)
