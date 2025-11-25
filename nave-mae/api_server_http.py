"""
API Observation Server - Servidor HTTP REST para Ground Control
Trabalho Prático 2 - Comunicações por Computador
Fase 5 - API Observation

Este servidor implementa:
- API HTTP REST (JSON)
- 5 endpoints: /rovers, /telemetry/<id>, /history/<id>, /missions, /status
- Acesso direto aos dados do MissionLink e TelemetryStream
- Múltiplos clientes simultâneos
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import threading
import time
from urllib.parse import urlparse, parse_qs


class APIHandler(BaseHTTPRequestHandler):
    """Handler HTTP para requisições da API"""
    
    def log_message(self, format, *args):
        """Sobrescrever log para formato customizado"""
        print(f"[API] {self.address_string()} - {format % args}")
    
    def _set_headers(self, status=200):
        """Configurar headers HTTP"""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
    
    def _send_json(self, data, status=200):
        """Enviar resposta JSON"""
        self._set_headers(status)
        response = json.dumps(data, indent=2)
        self.wfile.write(response.encode('utf-8'))
    
    def _send_error_json(self, message, status=400):
        """Enviar erro em JSON"""
        self._send_json({'error': message, 'status': status}, status)
    
    def do_GET(self):
        """Processar requisições GET"""
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        query = parse_qs(parsed_path.query)
        
        try:
            # GET /status
            if path == '/status':
                self.handle_status()
            
            # GET /rovers
            elif path == '/rovers':
                self.handle_list_rovers()
            
            # GET /telemetry/<rover_id>
            elif path.startswith('/telemetry/'):
                rover_id = path.split('/')[2]
                self.handle_get_telemetry(rover_id)
            
            # GET /history/<rover_id>?limit=N
            elif path.startswith('/history/'):
                rover_id = path.split('/')[2]
                limit = int(query.get('limit', [10])[0])
                self.handle_get_history(rover_id, limit)
            
            # GET /missions
            elif path == '/missions':
                self.handle_list_missions()
            
            else:
                self._send_error_json(f"Endpoint not found: {path}", 404)
        
        except Exception as e:
            print(f"[API] ❌ Erro ao processar {path}: {e}")
            self._send_error_json(str(e), 500)
    
    def handle_status(self):
        """GET /status - Estado geral do sistema"""
        ml_server = self.server.ml_server
        ts_server = self.server.ts_server
        
        data = {
            'timestamp': time.time(),
            'uptime': time.time() - self.server.start_time,
            'mission_link': {
                'active': True,
                'port': 5000,
                'rovers_connected': len(ml_server.rovers) if ml_server else 0,
                'missions_queue': len(ml_server.mission_manager.mission_queue) if ml_server else 0,
                'missions_active': len(ml_server.mission_manager.active_missions) if ml_server else 0,
                'missions_completed': len(ml_server.mission_manager.completed_missions) if ml_server else 0
            },
            'telemetry_stream': {
                'active': True,
                'port': 5001,
                'rovers_connected': len(ts_server.rover_telemetry) if ts_server else 0,
                'telemetry_count': ts_server.stats.get('total_messages', 0) if ts_server else 0
            },
            'api_server': {
                'port': self.server.server_address[1],
                'requests_served': self.server.requests_served
            }
        }
        
        self._send_json(data)
    
    def handle_list_rovers(self):
        """GET /rovers - Lista de rovers ativos"""
        ml_server = self.server.ml_server
        ts_server = self.server.ts_server
        
        if not ml_server:
            self._send_error_json("MissionLink Server not available", 503)
            return
        
        rovers = []
        for rover_id, rover_data in ml_server.rovers.items():
            # Obter telemetria mais recente (se disponível)
            telemetry = None
            if ts_server and rover_id in ts_server.rover_telemetry:
                tel = ts_server.rover_telemetry[rover_id]
                pos = tel.get('position', {'x': 0, 'y': 0})
                telemetry = {
                    'battery': tel.get('battery', 0),
                    'position': [pos.get('x', 0), pos.get('y', 0)] if isinstance(pos, dict) else pos,
                    'velocity': tel.get('velocity', 0),
                    'last_update': tel.get('timestamp', 0)
                }
            
            rovers.append({
                'rover_id': rover_id,
                'status': rover_data.get('status', 'UNKNOWN'),
                'last_seen': rover_data.get('last_seen', 0),
                'ip': rover_data.get('ip', 'unknown'),
                'mission': rover_data.get('mission'),
                'telemetry': telemetry
            })
        
        self._send_json({
            'count': len(rovers),
            'rovers': rovers
        })
    
    def handle_get_telemetry(self, rover_id):
        """GET /telemetry/<rover_id> - Telemetria atual de um rover"""
        ts_server = self.server.ts_server
        
        if not ts_server:
            self._send_error_json("TelemetryStream Server not available", 503)
            return
        
        if rover_id not in ts_server.rover_telemetry:
            self._send_error_json(f"Rover {rover_id} not found", 404)
            return
        
        telemetry = ts_server.rover_telemetry[rover_id]
        
        # Extrair posição de forma segura (position é dict {'x': ..., 'y': ...})
        pos = telemetry.get('position', {'x': 0, 'y': 0})
        
        if isinstance(pos, dict):
            pos_x = pos.get('x', 0)
            pos_y = pos.get('y', 0)
        elif isinstance(pos, list) and len(pos) >= 2:
            pos_x = pos[0]
            pos_y = pos[1]
        else:
            pos_x = pos_y = 0
        
        self._send_json({
            'rover_id': rover_id,
            'timestamp': telemetry.get('timestamp', 0),
            'status': telemetry.get('status', 'UNKNOWN'),
            'battery': telemetry.get('battery', 0),
            'position': {
                'x': pos_x,
                'y': pos_y
            },
            'velocity': telemetry.get('velocity', 0),
            'mission': telemetry.get('mission')
        })
    
    def handle_get_history(self, rover_id, limit):
        """GET /history/<rover_id>?limit=N - Histórico de telemetria"""
        ts_server = self.server.ts_server
        
        if not ts_server:
            self._send_error_json("TelemetryStream Server not available", 503)
            return
        
        # Verificar se histórico existe (pode não estar implementado)
        if not hasattr(ts_server, 'telemetry_history'):
            self._send_error_json("History feature not implemented in TelemetryServer", 501)
            return
        
        if rover_id not in ts_server.telemetry_history:
            self._send_error_json(f"Rover {rover_id} not found", 404)
            return
        
        history = ts_server.telemetry_history[rover_id][-limit:]
        
        entries = []
        for entry in history:
            # Extrair posição de forma segura
            pos = entry.get('position', [0, 0])
            if not isinstance(pos, list) or len(pos) < 2:
                pos = [0, 0]
            
            entries.append({
                'timestamp': entry.get('timestamp', 0),
                'status': entry.get('status', 'UNKNOWN'),
                'battery': entry.get('battery', 0),
                'position': {
                    'x': pos[0],
                    'y': pos[1]
                },
                'velocity': entry.get('velocity', 0),
                'mission': entry.get('mission')
            })
        
        self._send_json({
            'rover_id': rover_id,
            'count': len(entries),
            'history': entries
        })
    
    def handle_list_missions(self):
        """GET /missions - Lista de missões (ativas e completas)"""
        ml_server = self.server.ml_server
        
        if not ml_server:
            self._send_error_json("MissionLink Server not available", 503)
            return
        
        mm = ml_server.mission_manager
        
        # Missões na fila
        queue = []
        for mission in mm.mission_queue:
            queue.append({
                'mission_id': mission.get('mission_id', 'UNKNOWN'),
                'type': mission.get('type', 'UNKNOWN'),
                'area': mission.get('area', [0, 0, 0, 0]),
                'duration': mission.get('duration', 0)
            })
        
        # Missões ativas
        active = []
        for rover_id, mission_data in mm.active_missions.items():
            mission = mission_data.get('mission', {})
            active.append({
                'mission_id': mission.get('mission_id', 'UNKNOWN'),
                'rover_id': rover_id,
                'type': mission.get('type', 'UNKNOWN'),
                'progress': mission_data.get('progress', 0),
                'start_time': mission_data.get('start_time', 0),
                'area': mission.get('area', [0, 0, 0, 0])
            })
        
        # Missões completas (últimas 20)
        completed = []
        for mission_data in mm.completed_missions[-20:]:
            mission = mission_data.get('mission', {})
            completed.append({
                'mission_id': mission.get('mission_id', 'UNKNOWN'),
                'rover_id': mission_data.get('rover_id', 'unknown'),
                'type': mission.get('type', 'UNKNOWN'),
                'result': mission_data.get('result', 'UNKNOWN'),
                'start_time': mission_data.get('start_time', 0),
                'end_time': mission_data.get('end_time', 0),
                'duration': mission_data.get('end_time', 0) - mission_data.get('start_time', 0)
            })
        
        self._send_json({
            'queue': {
                'count': len(queue),
                'missions': queue
            },
            'active': {
                'count': len(active),
                'missions': active
            },
            'completed': {
                'count': len(completed),
                'missions': completed
            }
        })


class APIServer:
    """Servidor HTTP REST para Ground Control"""
    
    def __init__(self, host='0.0.0.0', port=8080, ml_server=None, ts_server=None):
        """
        Inicializar API Server
        
        Args:
            host: Endereço para bind
            port: Porta HTTP (padrão 8080)
            ml_server: Referência ao MissionLinkServer
            ts_server: Referência ao TelemetryServer
        """
        self.host = host
        self.port = port
        self.ml_server = ml_server
        self.ts_server = ts_server
        
        self.start_time = time.time()
        self.requests_served = 0
        self.running = False
        self.thread = None
        
        # Criar servidor HTTP
        self.server = HTTPServer((host, port), APIHandler)
        self.server.ml_server = ml_server
        self.server.ts_server = ts_server
        self.server.start_time = self.start_time
        self.server.requests_served = self.requests_served
        
        print(f"[API] ✓ HTTP REST Server inicializado em {host}:{port}")
    
    def start(self):
        """Iniciar servidor em thread separada"""
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self.run, daemon=True)
            self.thread.start()
    
    def stop(self):
        """Parar servidor HTTP"""
        if self.running:
            print("[API] 🛑 Encerrando servidor HTTP...")
            self.running = False
            try:
                self.server.shutdown()
                self.server.server_close()
            except:
                pass
            if self.thread and self.thread.is_alive():
                self.thread.join(timeout=2.0)
            print("[API] ✓ Servidor HTTP encerrado")
    
    def run(self):
        """Iniciar servidor HTTP"""
        print("\n" + "=" * 70)
        print("🌐 API OBSERVATION SERVER ATIVO (HTTP REST + JSON)")
        print("=" * 70)
        print(f"Porta HTTP: {self.port}")
        print(f"Endpoints disponíveis:")
        print(f"  GET /status              - Estado geral do sistema")
        print(f"  GET /rovers              - Lista de rovers ativos")
        print(f"  GET /telemetry/<id>      - Telemetria atual de um rover")
        print(f"  GET /history/<id>?limit  - Histórico de telemetria")
        print(f"  GET /missions            - Missões (fila, ativas, completas)")
        print("=" * 70)
        print()
        print("[API] 👂 A aguardar requisições HTTP...\n")
        
        try:
            # serve_forever() bloqueia até shutdown() ser chamado de outra thread
            self.server.serve_forever()
        except Exception as e:
            print(f"[API] ❌ Erro no servidor: {e}")
        finally:
            print("[API] 🔴 Thread do servidor terminou")


if __name__ == "__main__":
    # Teste standalone
    print("⚠️  Modo standalone - sem MissionLink/TelemetryStream")
    print("    Use start_all_servers.py para integração completa\n")
    
    server = APIServer()
    server.run()
