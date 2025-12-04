"""
TelemetryStream Server - Servidor TCP para Nave-Mãe (PROTOCOLO BINÁRIO)
Trabalho Prático 2 - Comunicações por Computador
Fase 4 - TelemetryStream (TCP) com encoding binário

Este servidor implementa:
- Protocolo TCP BINÁRIO
- Checksum CRC32 (4 bytes)
- Recepção contínua de telemetria de múltiplos rovers
- Armazenamento da última telemetria de cada rover
- Thread-safe (locks para acesso concorrente)
"""
import socket
import threading
import time
import sys
from pathlib import Path

# Add parent directory to path for common module
sys.path.insert(0, str(Path(__file__).parent.parent))

from common import decode_message, HEADER_SIZE


class TelemetryServer:
    """Servidor TelemetryStream (TCP) para Nave-Mãe - BINÁRIO"""
    
    def __init__(self, host='0.0.0.0', port=6000):
        """
        Inicializar servidor TS
        
        Args:
            host: Endereço para bind (0.0.0.0 = todas as interfaces)
            port: Porta TCP (padrão 6000)
        """
        self.host = host
        self.port = port
        self.socket = None
        self.running = False
        
        # Armazenar última telemetria de cada rover
        self.rover_telemetry = {}  # {rover_id: telemetry_dict}
        self.rover_connections = {}  # {rover_id: client_socket}
        self.telemetry_lock = threading.Lock()
        
        # Estatísticas
        self.stats = {
            "total_messages": 0,
            "rovers_connected": 0,
            "start_time": None
        }
    
    def start(self):
        """Iniciar servidor TCP"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.socket.bind((self.host, self.port))
            self.socket.listen(10)  # Aceitar até 10 conexões pendentes
            self.running = True
            self.stats["start_time"] = time.time()
            
            print("="*70)
            print("📡 TELEMETRYSTREAM SERVER ATIVO (TCP BINÁRIO)")
            print("="*70)
            print(f"Bind: {self.host}:{self.port} (TCP)")
            print(f"Encoding: Binário + CRC32")
            print(f"Aguardando conexões de rovers...")
            print("="*70)
            print()
            
            # Loop principal - aceitar conexões
            while self.running:
                try:
                    client_socket, address = self.socket.accept()
                    print(f"[TelemetryServer] 🔗 Nova conexão de {address[0]}:{address[1]}")
                    
                    # Criar thread para lidar com este cliente
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, address),
                        daemon=True
                    )
                    client_thread.start()
                    
                except Exception as e:
                    if self.running:
                        print(f"[TelemetryServer] ⚠️ Erro ao aceitar conexão: {e}")
        
        except Exception as e:
            print(f"[TelemetryServer] ❌ Erro ao iniciar servidor: {e}")
            raise
    
    def handle_client(self, client_socket, address):
        """
        Lidar com cliente individual (rover) - PROTOCOLO BINÁRIO
        
        Args:
            client_socket: Socket do cliente
            address: Endereço (IP, porta) do cliente
        """
        rover_id = None
        buffer = b''  # Buffer binário
        
        try:
            while self.running:
                # Receber dados (até 4KB por vez)
                data = client_socket.recv(4096)
                
                if not data:
                    # Conexão fechada pelo cliente
                    break
                
                # Adicionar ao buffer
                buffer += data
                
                # Processar pacotes completos (header + payload)
                while len(buffer) >= HEADER_SIZE:
                    try:
                        # Tentar decodificar header para saber tamanho do pacote
                        from common.header import unpack_header as unpack_hdr
                        header_info = unpack_hdr(buffer[:HEADER_SIZE])
                        packet_size = HEADER_SIZE + header_info['payload_size']
                        
                        # Verificar se temos pacote completo
                        if len(buffer) < packet_size:
                            break  # Aguardar mais dados
                        
                        # Extrair pacote completo
                        packet = buffer[:packet_size]
                        buffer = buffer[packet_size:]
                        
                        # Decodificar mensagem
                        message = decode_message(packet)
                        
                        if message['type'] == 'TELEMETRY':
                            # decode_message retorna {'type': 'TELEMETRY', 'seq_num': X, 'data': {...}}
                            # onde 'data' contém a telemetria com rover_id
                            if 'data' in message:
                                telemetry = message['data']
                            else:
                                # Fallback: telemetria pode estar no próprio message (versão antiga)
                                telemetry = {k: v for k, v in message.items() if k not in ['type', 'seq_num']}
                            
                            rover_id = telemetry.get("rover_id")
                            if not rover_id:
                                print(f"[TelemetryServer] ⚠️ Telemetria sem rover_id: {list(telemetry.keys())[:5]}")
                                continue
                            
                            # Armazenar telemetria
                            with self.telemetry_lock:
                                self.rover_telemetry[rover_id] = telemetry
                                self.rover_connections[rover_id] = client_socket
                                self.stats["total_messages"] += 1
                                self.stats["rovers_connected"] = len(self.rover_connections)
                            
                            # Log simplificado
                            status = telemetry.get("status", "?")
                            battery = telemetry.get("battery", 0)
                            pos = telemetry.get("position", {})
                            vel = telemetry.get("velocity", 0.0)
                            temp = telemetry.get("temperature", 0.0)
                            
                            print(f"[TS] 📊 {rover_id} | {status} | "
                                  f"Bat: {battery:.1f}% | "
                                  f"Pos: ({pos.get('x', 0):.1f}, {pos.get('y', 0):.1f}) | "
                                  f"Vel: {vel:.2f}m/s | Temp: {temp:.1f}°C")
                            
                            # Se em missão, mostrar progresso
                            if "mission" in telemetry:
                                mission = telemetry["mission"]
                                print(f"      └─ Missão {mission['mission_id']} "
                                      f"({mission['type']}): {mission['progress']:.1f}%")
                        else:
                            print(f"[TelemetryServer] ⚠️ Tipo de mensagem inesperado: {message['type']}")
                    
                    except ValueError as e:
                        print(f"[TelemetryServer] ⚠️ Erro ao decodificar pacote: {e}")
                        # Descartar header inválido
                        buffer = buffer[1:]
                    except Exception as e:
                        print(f"[TelemetryServer] ⚠️ Erro ao processar telemetria: {e}")
                        break
        
        except ConnectionResetError:
            print(f"[TelemetryServer] 🔌 Conexão resetada por {rover_id or address}")
        except Exception as e:
            print(f"[TelemetryServer] ⚠️ Erro no cliente {rover_id or address}: {e}")
        finally:
            # Limpar recursos
            if rover_id:
                with self.telemetry_lock:
                    if rover_id in self.rover_connections:
                        del self.rover_connections[rover_id]
                    self.stats["rovers_connected"] = len(self.rover_connections)
                print(f"[TelemetryServer] 👋 {rover_id} desconectado")
            
            try:
                client_socket.close()
            except:
                pass
    
    def get_rover_telemetry(self, rover_id):
        """
        Obter última telemetria de um rover específico
        
        Args:
            rover_id: ID do rover
        
        Returns:
            dict ou None: Última telemetria ou None se rover não encontrado
        """
        with self.telemetry_lock:
            return self.rover_telemetry.get(rover_id)
    
    def get_all_telemetry(self):
        """
        Obter telemetria de todos os rovers
        
        Returns:
            dict: {rover_id: telemetry}
        """
        with self.telemetry_lock:
            return self.rover_telemetry.copy()
    
    def get_stats(self):
        """Obter estatísticas do servidor"""
        with self.telemetry_lock:
            stats = self.stats.copy()
            if stats["start_time"]:
                stats["uptime"] = time.time() - stats["start_time"]
            return stats
    
    def stop(self):
        """Parar servidor"""
        print("\n[TelemetryServer] 🛑 Encerrando servidor...")
        self.running = False
        
        # Fechar todas as conexões de rovers
        with self.telemetry_lock:
            for rover_id, sock in list(self.rover_connections.items()):
                try:
                    sock.close()
                except:
                    pass
            self.rover_connections.clear()
        
        # Fechar socket principal
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        
        print("[TelemetryServer] ✓ Servidor encerrado")


# ========================
# TESTE STANDALONE
# ========================

if __name__ == "__main__":
    import sys
    import os
    
    # Unbuffered output para logs em tempo real
    sys.stdout = os.fdopen(sys.stdout.fileno(), 'w', buffering=1)
    
    print("\n🧪 Iniciando servidor de telemetria...")
    print("   (Pressiona Ctrl+C para parar)\n")
    
    server = TelemetryServer(host="0.0.0.0", port=5001)
    
    try:
        server.start()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrompido pelo utilizador")
        server.stop()
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        server.stop()
        sys.exit(1)
