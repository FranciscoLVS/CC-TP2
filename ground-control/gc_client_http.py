"""
Ground Control Client - Cliente HTTP REST para API Observation
Trabalho Prático 2 - Comunicações por Computador
Fase 5 - Ground Control

Este cliente implementa:
- Protocolo HTTP REST + JSON
- Comandos: --status, --rovers, --telemetry <id>, --missions
- Interface de linha de comando
"""
import requests
import sys
import os
import argparse
from datetime import datetime
from pathlib import Path


# ========================
# LOGGING SETUP
# ========================

LOG_DIR = "logs"

def setup_logging():
    """Redireciona stdout e stderr para um ficheiro de log e para a consola."""
    # Criar diretoria de logs se não existir
    log_path = Path(__file__).parent.joinpath(LOG_DIR)
    os.makedirs(log_path, exist_ok=True)
    
    # Nome do ficheiro com timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    log_file = log_path.joinpath(f"ground-control_{timestamp}.log")
    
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
    
    print(f"[LOGGING] A saída será guardada em: {log_file}")


# ========================
# LOGO
# ========================

def print_logo():
    """Mostrar logo do Ground Control"""
    logo = """
\033[96m╔═══════════════════════════════════════════════════════════════════╗
║                                                                   ║
║   ██████╗ ██████╗  ██████╗ ██╗   ██╗███╗   ██╗██████╗            ║
║  ██╔════╝ ██╔══██╗██╔═══██╗██║   ██║████╗  ██║██╔══██╗           ║
║  ██║  ███╗██████╔╝██║   ██║██║   ██║██╔██╗ ██║██║  ██║           ║
║  ██║   ██║██╔══██╗██║   ██║██║   ██║██║╚██╗██║██║  ██║           ║
║  ╚██████╔╝██║  ██║╚██████╔╝╚██████╔╝██║ ╚████║██████╔╝           ║
║   ╚═════╝ ╚═╝  ╚═╝ ╚═════╝  ╚═════╝ ╚═╝  ╚═══╝╚═════╝            ║
║                                                                   ║
║   ██████╗ ██████╗ ███╗   ██╗████████╗██████╗  ██████╗ ██╗        ║
║  ██╔════╝██╔═══██╗████╗  ██║╚══██╔══╝██╔══██╗██╔═══██╗██║        ║
║  ██║     ██║   ██║██╔██╗ ██║   ██║   ██████╔╝██║   ██║██║        ║
║  ██║     ██║   ██║██║╚██╗██║   ██║   ██╔══██╗██║   ██║██║        ║
║  ╚██████╗╚██████╔╝██║ ╚████║   ██║   ██║  ██║╚██████╔╝███████╗   ║
║   ╚═════╝ ╚═════╝ ╚═╝  ╚═══╝   ╚═╝   ╚═╝  ╚═╝ ╚═════╝ ╚══════╝   ║
║                                                                   ║
║              \033[93m🛰️  Mars Rover Mission Control Center 🛰️\033[96m              ║
║                   Comunicações por Computador                    ║
║                         Trabalho Prático 2                       ║
║                                                                   ║
╚═══════════════════════════════════════════════════════════════════╝\033[0m
"""
    print(logo)


# ========================
# HELPER FUNCTIONS
# ========================

def format_timestamp(ts):
    """Formatar timestamp Unix para string legível"""
    if ts == 0:
        return "N/A"
    return datetime.fromtimestamp(ts).strftime('%Y-%m-%d %H:%M:%S')


def format_duration(seconds):
    """Formatar duração em segundos para string legível"""
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        return f"{seconds/60:.1f}m"
    else:
        return f"{seconds/3600:.1f}h"


def cmd_status(api_url):
    """GET /status - Estado geral do sistema"""
    try:
        response = requests.get(f"{api_url}/status", timeout=5)
        response.raise_for_status()
        data = response.json()
        
        print("\n" + "="*70)
        print("📊 ESTADO DO SISTEMA")
        print("="*70)
        print(f"Timestamp: {format_timestamp(data['timestamp'])}")
        print(f"Uptime: {format_duration(data['uptime'])}")
        print()
        
        print("🛰️  MissionLink Server (UDP 5000):")
        ml = data['mission_link']
        print(f"  └─ Rovers conectados: {ml['rovers_connected']}")
        print(f"  └─ Missões na fila: {ml['missions_queue']}")
        print(f"  └─ Missões ativas: {ml['missions_active']}")
        print(f"  └─ Missões completas: {ml['missions_completed']}")
        print()
        
        print("📡 TelemetryStream Server (TCP 5001):")
        ts = data['telemetry_stream']
        print(f"  └─ Rovers conectados: {ts['rovers_connected']}")
        print(f"  └─ Telemetrias registadas: {ts['telemetry_count']}")
        print()
        
        print("🌐 API Server (HTTP 8080):")
        api = data['api_server']
        print(f"  └─ Porta: {api['port']}")
        print(f"  └─ Requisições servidas: {api['requests_served']}")
        print("="*70)
        
        return 0
    
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao contactar API: {e}")
        return 1


def cmd_rovers(api_url):
    """GET /rovers - Lista de rovers ativos"""
    try:
        response = requests.get(f"{api_url}/rovers", timeout=5)
        response.raise_for_status()
        data = response.json()
        
        print("\n" + "="*70)
        print(f"🤖 ROVERS ATIVOS ({data['count']})")
        print("="*70)
        
        if data['count'] == 0:
            print("Nenhum rover conectado.")
            return 0
        
        for rover in data['rovers']:
            print(f"\n{rover['rover_id']}:")
            print(f"  └─ Status: {rover['status']}")
            print(f"  └─ IP: {rover['ip']}")
            print(f"  └─ Última vez visto: {format_timestamp(rover['last_seen'])}")
            
            if rover['mission']:
                print(f"  └─ Missão: {rover['mission']}")
            
            if rover['telemetry']:
                tel = rover['telemetry']
                print(f"  └─ Bateria: {tel['battery']:.1f}%")
                pos = tel.get('position', [0, 0])
                if isinstance(pos, list) and len(pos) >= 2:
                    print(f"  └─ Posição: ({pos[0]:.1f}, {pos[1]:.1f})")
                print(f"  └─ Velocidade: {tel['velocity']:.2f} m/s")
        
        print("="*70)
        return 0
    
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao contactar API: {e}")
        return 1


def cmd_telemetry(api_url, rover_id):
    """GET /telemetry/<rover_id> - Telemetria atual"""
    try:
        response = requests.get(f"{api_url}/telemetry/{rover_id}", timeout=5)
        response.raise_for_status()
        data = response.json()
        
        print("\n" + "="*70)
        print(f"📊 TELEMETRIA - {data['rover_id']}")
        print("="*70)
        print(f"Timestamp: {format_timestamp(data['timestamp'])}")
        print(f"Status: {data['status']}")
        print(f"Bateria: {data['battery']:.1f}%")
        print(f"Posição: ({data['position']['x']:.2f}, {data['position']['y']:.2f})")
        print(f"Velocidade: {data['velocity']:.2f} m/s")
        
        if data['mission']:
            print(f"Missão: {data['mission']}")
        
        print("="*70)
        return 0
    
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 404:
            print(f"❌ Rover {rover_id} não encontrado")
        else:
            print(f"❌ Erro HTTP: {e}")
        return 1
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao contactar API: {e}")
        return 1


def cmd_missions(api_url):
    """GET /missions - Lista de missões"""
    try:
        response = requests.get(f"{api_url}/missions", timeout=5)
        response.raise_for_status()
        data = response.json()
        
        print("\n" + "="*70)
        print("📋 MISSÕES")
        print("="*70)
        
        # Fila
        print(f"\n🔵 NA FILA ({data['queue']['count']}):")
        if data['queue']['count'] == 0:
            print("  (vazia)")
        else:
            for mission in data['queue']['missions']:
                print(f"  └─ {mission['mission_id']}: {mission['type']} ({mission['duration']}s)")
        
        # Ativas
        print(f"\n🟢 ATIVAS ({data['active']['count']}):")
        if data['active']['count'] == 0:
            print("  (nenhuma)")
        else:
            for mission in data['active']['missions']:
                elapsed = datetime.now().timestamp() - mission['start_time']
                print(f"  └─ {mission['mission_id']} → {mission['rover_id']}")
                print(
                    f"      {mission['type']} | Progresso: {mission['progress']:.1f}% | "
                    f"Tempo: {format_duration(elapsed)}"
                )
        
        # Completas
        print(f"\n✅ COMPLETAS ({data['completed']['count']} últimas):")
        if data['completed']['count'] == 0:
            print("  (nenhuma)")
        else:
            for mission in data['completed']['missions'][-10:]:
                print(f"  └─ {mission['mission_id']} → {mission['rover_id']}")
                print(
                    f"      {mission['type']} | Resultado: {mission['result']} | "
                    f"Duração: {format_duration(mission['duration'])}"
                )
        
        print("="*70)
        return 0
    
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao contactar API: {e}")
        return 1


def main():
    """Interface de linha de comando"""
    # Setup de logging
    setup_logging()
    
    # Mostrar logo
    print_logo()
    
    parser = argparse.ArgumentParser(
        description='Ground Control Client - HTTP REST',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos (Localhost):
  %(prog)s --status                    # Estado do sistema
  %(prog)s --rovers                    # Lista rovers ativos
  %(prog)s --telemetry R-001           # Telemetria do R-001
  %(prog)s --missions                  # Lista missões

Exemplos (CORE):
  %(prog)s --host 10.0.5.21 --status   # API na Nave-Mãe eth2
  %(prog)s --host 10.0.5.21 --rovers   # Lista rovers via CORE
        """
    )
    
    # Default: variável ambiente API_HOST ou localhost
    default_host = os.environ.get('API_HOST', '127.0.0.1')
    parser.add_argument('--host', default=default_host,
                        help=f'Host do API Server (default: {default_host}, env: API_HOST)')
    parser.add_argument('--port', type=int, default=8080,
                        help='Porta do API Server (default: 8080)')
    
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--status', action='store_true',
                       help='GET /status - Estado do sistema')
    group.add_argument('--rovers', action='store_true',
                       help='GET /rovers - Lista rovers ativos')
    group.add_argument('--telemetry', metavar='ROVER_ID',
                       help='GET /telemetry/<id> - Telemetria atual')
    group.add_argument('--missions', action='store_true',
                       help='GET /missions - Lista missões')
    
    args = parser.parse_args()
    
    # Construir URL base
    api_url = f"http://{args.host}:{args.port}"
    
    # Executar comando
    try:
        if args.status:
            return cmd_status(api_url)
        elif args.rovers:
            return cmd_rovers(api_url)
        elif args.telemetry:
            return cmd_telemetry(api_url, args.telemetry)
        elif args.missions:
            return cmd_missions(api_url)
    except KeyboardInterrupt:
        print("\n\nInterrompido pelo utilizador")
        return 130


if __name__ == "__main__":
    sys.exit(main())
