"""
API Observation Server - Servidor TCP para Ground Control (PROTOCOLO BINÁRIO)
Trabalho Prático 2 - Comunicações por Computador
Fase 5 - API Observation

Este servidor implementa:
- Protocolo TCP BINÁRIO para observação
- 5 comandos: LIST_ROVERS, GET_TELEMETRY, GET_TELEMETRY_HISTORY, LIST_MISSIONS, GET_STATUS
- Acesso direto aos dados do MissionLink e TelemetryStream
- Múltiplos clientes simultâneos (threading)
"""
import socket
import threading
import sys
import time
from utils_api_binary import (
    API_COMMANDS,
    HEADER_SIZE,
    decode_header,
    decode_request,
    encode_response,
    encode_error,
    encode_list_rovers_response,
    encode_telemetry_response,
    encode_status_response
)


class APIServer:
    """Servidor API para Ground Control - TCP Binário"""
    
    def __init__(self, host='0.0.0.0', port=8080, ml_server=None, ts_server=None):
        """
        Inicializar API Server
        
        Args:
            host: Endereço para bind
            port: Porta TCP (padrão 8080)
            ml_server: Referência ao MissionLinkServer
            ts_server: Referência ao TelemetryServer
        """
        self.host = host
        self.port = port
        self.ml_server = ml_server
        self.ts_server = ts_server
        
        self.socket = None
        self.running = False
        self.clients_served = 0
        
        print(f"[API Server] ✓ Inicializado")
        print(f"[API Server] ✓ Referências: ML={ml_server is not None}, TS={ts_server is not None}")
    
    def start(self):
        """Iniciar servidor TCP"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.socket.bind((self.host, self.port))
            self.socket.listen(10)
            self.running = True
            
            print("=" * 70)
            print("🌐 API OBSERVATION SERVER ATIVO (TCP - BINÁRIO)")
            print("=" * 70)
            print(f"IP: {self.host}, Porta: {self.port}")
            print(f"Protocolo: BINÁRIO (API)")
            print(f"Comandos: LIST_ROVERS, GET_TELEMETRY, GET_STATUS")
            print("=" * 70)
            print()
            
            while self.running:
                try:
                    client_socket, address = self.socket.accept()
                    self.clients_served += 1
                    
                    # Thread para cada cliente
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(client_socket, address),
                        daemon=True
                    )
                    client_thread.start()
                
                except Exception as e:
                    if self.running:
                        print(f"[API Server] ⚠️ Erro ao aceitar cliente: {e}")
        
        except Exception as e:
            print(f"[API Server] ❌ Erro ao iniciar: {e}")
            raise
    
    def handle_client(self, client_socket, address):
        """
        Lidar com cliente individual (Ground Control)
        
        Args:
            client_socket: Socket TCP do cliente
            address: (IP, porta) do cliente
        """
        try:
            # Configurar timeout do socket
            client_socket.settimeout(10.0)  # 10 segundos
            
            # Receber header (16 bytes)
            header_data = client_socket.recv(HEADER_SIZE)
            
            if len(header_data) < HEADER_SIZE:
                print(f"[API Server] ⚠️ Header incompleto de {address}")
                return
            
            # Descodificar header
            try:
                header_info = decode_header(header_data)
            except ValueError as e:
                print(f"[API Server] ❌ Header inválido de {address}: {e}")
                response = encode_error("INVALID_HEADER")
                client_socket.sendall(response)
                return
            
            # Receber payload (se existir)
            payload = b''
            if header_info['payload_size'] > 0:
                payload = client_socket.recv(header_info['payload_size'])
            
            # Descodificar request
            try:
                request = decode_request(header_info, payload)
            except ValueError as e:
                print(f"[API Server] ❌ Request inválido de {address}: {e}")
                response = encode_error("INVALID_REQUEST")
                client_socket.sendall(response)
                return
            
            # Log
            print(f"[API Server] ← {address[0]}:{address[1]} | {request['type']}")
            
            # Processar comando
            if request['type'] == 'LIST_ROVERS':
                response = self.handle_list_rovers()
            
            elif request['type'] == 'GET_TELEMETRY':
                rover_id = request['rover_id']
                response = self.handle_get_telemetry(rover_id)
            
            elif request['type'] == 'GET_STATUS':
                response = self.handle_get_status()
            
            elif request['type'] == 'GET_TELEMETRY_HISTORY':
                rover_id = request['rover_id']
                limit = request['limit']
                response = self.handle_get_telemetry_history(rover_id, limit)
            
            elif request['type'] == 'LIST_MISSIONS':
                response = self.handle_list_missions()
            
            else:
                response = encode_error("UNKNOWN_COMMAND")
            
            # Enviar resposta
            client_socket.sendall(response)
            print(f"[API Server] → {address[0]}:{address[1]} | Response sent ({len(response)} bytes)")
        
        except Exception as e:
            print(f"[API Server] ⚠️ Erro ao processar {address}: {e}")
            try:
                response = encode_error(str(e))
                client_socket.sendall(response)
            except:
                pass
        
        finally:
            try:
                client_socket.close()
            except:
                pass
    
    def handle_list_rovers(self):
        """
        Comando LIST_ROVERS: Listar todos os rovers conectados
        
        Returns:
            bytes: Resposta codificada
        """
        if not self.ml_server:
            return encode_error("ML_SERVER_NOT_AVAILABLE")
        
        # Aceder diretamente aos rovers do ML Server
        rovers_dict = self.ml_server.rovers
        
        # Codificar resposta
        payload = encode_list_rovers_response(rovers_dict)
        return encode_response(API_COMMANDS['LIST_ROVERS'], payload)
    
    def handle_get_telemetry(self, rover_id):
        """
        Comando GET_TELEMETRY: Obter última telemetria de um rover
        
        Args:
            rover_id: ID do rover
        
        Returns:
            bytes: Resposta codificada
        """
        if not self.ts_server:
            return encode_error("TS_SERVER_NOT_AVAILABLE")
        
        # Aceder diretamente à telemetria do TS Server
        telemetry = self.ts_server.get_rover_telemetry(rover_id)
        
        if telemetry is None:
            # Rover não encontrado
            payload = encode_telemetry_response(None, found=False)
        else:
            payload = encode_telemetry_response(telemetry, found=True)
        
        return encode_response(API_COMMANDS['GET_TELEMETRY'], payload)
    
    def handle_get_telemetry_history(self, rover_id, limit):
        """
        Comando GET_TELEMETRY_HISTORY: Histórico de telemetria
        
        Args:
            rover_id: ID do rover
            limit: Número máximo de registos
        
        Returns:
            bytes: Resposta codificada
        """
        # TODO: Implementar histórico (requer armazenamento de telemetria passada)
        # Por enquanto, retornar erro
        return encode_error("NOT_IMPLEMENTED")
    
    def handle_list_missions(self):
        """
        Comando LIST_MISSIONS: Listar todas as missões
        
        Returns:
            bytes: Resposta codificada
        """
        if not self.ml_server:
            return encode_error("ML_SERVER_NOT_AVAILABLE")
        
        # Aceder ao mission manager
        mission_manager = self.ml_server.mission_manager
        
        # TODO: Implementar codificação de lista de missões
        # Por enquanto, retornar lista vazia
        return encode_error("NOT_IMPLEMENTED")
    
    def handle_get_status(self):
        """
        Comando GET_STATUS: Estado geral do sistema
        
        Returns:
            bytes: Resposta codificada
        """
        # Verificar estado dos servidores
        ml_active = self.ml_server is not None
        ts_active = self.ts_server is not None
        api_active = True  # Este servidor está ativo
        
        # Estatísticas
        stats = {
            'rovers_online': len(self.ml_server.rovers) if self.ml_server else 0,
            'missions_active': len(self.ml_server.mission_manager.active_missions) if self.ml_server else 0,
            'missions_completed': len(self.ml_server.mission_manager.completed_missions) if self.ml_server else 0,
            'telemetry_received': self.ts_server.stats['total_messages'] if self.ts_server else 0
        }
        
        payload = encode_status_response(ml_active, ts_active, api_active, stats)
        return encode_response(API_COMMANDS['GET_STATUS'], payload)
    
    def stop(self):
        """Parar servidor"""
        print("\n[API Server] 🛑 Encerrando...")
        self.running = False
        
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        
        print(f"[API Server] ✓ Encerrado (serviu {self.clients_served} clientes)")


def main():
    """Entry point para teste standalone"""
    host = '0.0.0.0'
    port = 8080
    
    if len(sys.argv) > 1:
        host = sys.argv[1]
    if len(sys.argv) > 2:
        port = int(sys.argv[2])
    
    print("⚠️  API Server em modo STANDALONE (sem ML/TS)")
    print("   Use start_all_servers.py para modo completo\n")
    
    server = APIServer(host=host, port=port)
    
    try:
        server.start()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrompido pelo utilizador")
        server.stop()
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        server.stop()
        sys.exit(1)


if __name__ == "__main__":
    main()
