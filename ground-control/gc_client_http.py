"""
Ground Control Client - Cliente HTTP REST para API Observation
Trabalho Prático 2 - Comunicações por Computador
Fase 5 - Ground Control

Este cliente implementa:
- Protocolo HTTP REST + JSON
- Comandos: --rovers, --telemetry <id>, --history <id>, --missions, --status
- Interface de linha de comando
"""
import requests
import json
import sys
import os
import argparse
from datetime import datetime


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


def cmd_history(api_url, rover_id, limit=10):
    """GET /history/<rover_id>?limit=N - Histórico de telemetria"""
    try:
        response = requests.get(f"{api_url}/history/{rover_id}?limit={limit}", timeout=5)
        response.raise_for_status()
        data = response.json()
        
        print("\n" + "="*70)
        print(f"📜 HISTÓRICO - {data['rover_id']} (últimas {data['count']} entradas)")
        print("="*70)
        
        if data['count'] == 0:
            print("Sem histórico disponível.")
            return 0
        
        for i, entry in enumerate(data['history'], 1):
            print(f"\n[{i}] {format_timestamp(entry['timestamp'])}")
            print(f"    Status: {entry['status']} | Bateria: {entry['battery']:.1f}%")
            print(f"    Posição: ({entry['position']['x']:.2f}, {entry['position']['y']:.2f})")
            print(f"    Velocidade: {entry['velocity']:.2f} m/s")
            if entry['mission']:
                print(f"    Missão: {entry['mission']}")
        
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
                print(f"      {mission['type']} | Progresso: {mission['progress']:.1f}% | Tempo: {format_duration(elapsed)}")
        
        # Completas
        print(f"\n✅ COMPLETAS ({data['completed']['count']} últimas):")
        if data['completed']['count'] == 0:
            print("  (nenhuma)")
        else:
            for mission in data['completed']['missions'][-10:]:
                print(f"  └─ {mission['mission_id']} → {mission['rover_id']}")
                print(f"      {mission['type']} | Resultado: {mission['result']} | Duração: {format_duration(mission['duration'])}")
        
        print("="*70)
        return 0
    
    except requests.exceptions.RequestException as e:
        print(f"❌ Erro ao contactar API: {e}")
        return 1


def main():
    """Interface de linha de comando"""
    parser = argparse.ArgumentParser(
        description='Ground Control Client - HTTP REST',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  %(prog)s --status                    # Estado do sistema
  %(prog)s --rovers                    # Lista rovers ativos
  %(prog)s --telemetry R-001           # Telemetria do R-001
  %(prog)s --history R-001 --limit 20  # Histórico (últimas 20)
  %(prog)s --missions                  # Lista missões
  %(prog)s --host 192.168.1.100        # API em outro host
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
    group.add_argument('--history', metavar='ROVER_ID',
                       help='GET /history/<id> - Histórico de telemetria')
    group.add_argument('--missions', action='store_true',
                       help='GET /missions - Lista missões')
    
    parser.add_argument('--limit', type=int, default=10,
                        help='Limite de entradas no histórico (default: 10)')
    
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
        elif args.history:
            return cmd_history(api_url, args.history, args.limit)
        elif args.missions:
            return cmd_missions(api_url)
    except KeyboardInterrupt:
        print("\n\nInterrompido pelo utilizador")
        return 130


if __name__ == "__main__":
    sys.exit(main())
