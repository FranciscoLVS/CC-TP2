"""
Ground Control Client - Cliente TCP para API Observation (PROTOCOLO BINÁRIO)
Trabalho Prático 2 - Comunicações por Computador
Fase 5 - Ground Control

Este cliente implementa:
- Protocolo TCP BINÁRIO para consultar API
- Comandos: --rovers, --telemetry <id>, --status
- Interface de linha de comando
"""
import socket
import struct
import sys
import time


# ========================
# CONSTANTES DO PROTOCOLO
# ========================

API_MAGIC = 0x4343434D  # "CCCM"
HEADER_SIZE = 16

API_COMMANDS = {
    'LIST_ROVERS': 0x10,
    'GET_TELEMETRY': 0x11,
    'GET_TELEMETRY_HISTORY': 0x12,
    'LIST_MISSIONS': 0x13,
    'GET_STATUS': 0x14
}

ROVER_STATUS = {
    0: 'IDLE',
    1: 'IN_MISSION',
    2: 'CHARGING',
    3: 'ERROR'
}


# ========================
# FUNÇÕES DE COMUNICAÇÃO
# ========================

def send_request(api_host, api_port, msg_type, payload=b''):
    """
    Enviar request binário para API Server
    
    Args:
        api_host: IP do API Server
        api_port: Porta do API Server
        msg_type: Tipo de comando (0x10-0x14)
        payload: Dados do request
    
    Returns:
        tuple: (msg_type, payload) da resposta ou None se erro
    """
    try:
        # Conectar ao API Server
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5.0)  # 5 segundos timeout
        sock.connect((api_host, api_port))
        
        # Construir header
        checksum = 0  # Simplificado
        header = struct.pack('>I B H I 5x', API_MAGIC, msg_type, len(payload), checksum)
        
        # Enviar request
        sock.sendall(header + payload)
        
        # Receber response header
        response_header = sock.recv(HEADER_SIZE)
        if len(response_header) < HEADER_SIZE:
            print("❌ Resposta incompleta (header)")
            return None
        
        # Descodificar header
        magic, resp_type, resp_len, checksum = struct.unpack('>I B H I 5x', response_header)
        
        if magic != API_MAGIC:
            print(f"❌ Magic number inválido: 0x{magic:08X}")
            return None
        
        # Receber payload
        response_payload = b''
        if resp_len > 0:
            bytes_received = 0
            while bytes_received < resp_len:
                chunk = sock.recv(min(4096, resp_len - bytes_received))
                if not chunk:
                    break
                response_payload += chunk
                bytes_received += len(chunk)
        
        sock.close()
        return (resp_type, response_payload)
    
    except socket.timeout:
        print("❌ Timeout ao conectar ao API Server")
        return None
    except ConnectionRefusedError:
        print("❌ API Server não está ativo")
        return None
    except Exception as e:
        print(f"❌ Erro: {e}")
        return None


# ========================
# COMANDOS DO GROUND CONTROL
# ========================

def cmd_rovers(api_host, api_port):
    """
    Comando: Listar rovers online
    
    Args:
        api_host: IP do API Server
        api_port: Porta do API Server
    """
    print("\n🤖 ROVERS ONLINE:")
    print("=" * 70)
    
    result = send_request(api_host, api_port, API_COMMANDS['LIST_ROVERS'])
    
    if not result:
        return
    
    resp_type, payload = result
    
    # Descodificar resposta
    offset = 0
    num_rovers = struct.unpack_from('>B', payload, offset)[0]
    offset += 1
    
    if num_rovers == 0:
        print("  (Nenhum rover conectado)")
        print("=" * 70)
        return
    
    for i in range(num_rovers):
        # Rover ID
        rover_id_len = struct.unpack_from('>B', payload, offset)[0]
        offset += 1
        rover_id = payload[offset:offset+rover_id_len].decode('utf-8')
        offset += rover_id_len
        
        # Status
        status_code = struct.unpack_from('>B', payload, offset)[0]
        status = ROVER_STATUS.get(status_code, 'UNKNOWN')
        offset += 1
        
        # Last seen
        last_seen = struct.unpack_from('>d', payload, offset)[0]
        offset += 8
        
        # Mission
        has_mission = struct.unpack_from('>B', payload, offset)[0]
        offset += 1
        
        print(f"\n  [{i+1}] {rover_id}")
        print(f"      Status: {status}")
        print(f"      Last seen: {time.ctime(last_seen)}")
        
        if has_mission:
            mission_id_len = struct.unpack_from('>B', payload, offset)[0]
            offset += 1
            mission_id = payload[offset:offset+mission_id_len].decode('utf-8')
            offset += mission_id_len
            
            progress = struct.unpack_from('>f', payload, offset)[0]
            offset += 4
            
            print(f"      └─ Missão: {mission_id} ({progress:.1f}% completa)")
    
    print("\n" + "=" * 70)
    print(f"Total: {num_rovers} rover(s) conectado(s)")


def cmd_telemetry(api_host, api_port, rover_id):
    """
    Comando: Obter telemetria de um rover
    
    Args:
        api_host: IP do API Server
        api_port: Porta do API Server
        rover_id: ID do rover
    """
    print(f"\n📊 TELEMETRIA: {rover_id}")
    print("=" * 70)
    
    # Construir payload
    rover_id_bytes = rover_id.encode('utf-8')
    payload = struct.pack('>B', len(rover_id_bytes)) + rover_id_bytes
    
    result = send_request(api_host, api_port, API_COMMANDS['GET_TELEMETRY'], payload)
    
    if not result:
        return
    
    resp_type, resp_payload = result
    
    # Descodificar resposta
    offset = 0
    found = struct.unpack_from('>B', resp_payload, offset)[0]
    offset += 1
    
    if not found:
        print(f"  ⚠️  Rover {rover_id} não encontrado")
        print("=" * 70)
        return
    
    # Timestamp
    timestamp = struct.unpack_from('>d', resp_payload, offset)[0]
    offset += 8
    
    # Status
    status_code = struct.unpack_from('>B', resp_payload, offset)[0]
    status = ROVER_STATUS.get(status_code, 'UNKNOWN')
    offset += 1
    
    # Position
    x, y = struct.unpack_from('>ff', resp_payload, offset)
    offset += 8
    
    # Battery, velocity, temperature
    battery, velocity, temperature = struct.unpack_from('>fff', resp_payload, offset)
    offset += 12
    
    # Mission
    has_mission = struct.unpack_from('>B', resp_payload, offset)[0]
    offset += 1
    
    print(f"\n  Timestamp: {time.ctime(timestamp)}")
    print(f"  Status: {status}")
    print(f"  Posição: ({x:.2f}, {y:.2f})")
    print(f"  Bateria: {battery:.1f}%")
    print(f"  Velocidade: {velocity:.2f} m/s")
    print(f"  Temperatura: {temperature:.1f}°C")
    
    if has_mission:
        mission_id_len = struct.unpack_from('>B', resp_payload, offset)[0]
        offset += 1
        mission_id = resp_payload[offset:offset+mission_id_len].decode('utf-8')
        offset += mission_id_len
        
        progress = struct.unpack_from('>f', resp_payload, offset)[0]
        
        print(f"\n  🎯 Missão Ativa:")
        print(f"      ID: {mission_id}")
        print(f"      Progresso: {progress:.1f}%")
    
    print("\n" + "=" * 70)


def cmd_status(api_host, api_port):
    """
    Comando: Estado geral do sistema
    
    Args:
        api_host: IP do API Server
        api_port: Porta do API Server
    """
    print("\n🔧 ESTADO DO SISTEMA:")
    print("=" * 70)
    
    result = send_request(api_host, api_port, API_COMMANDS['GET_STATUS'])
    
    if not result:
        return
    
    resp_type, payload = result
    
    # Descodificar resposta
    offset = 0
    
    # ML Server
    ml_active = struct.unpack_from('>B', payload, offset)[0]
    offset += 1
    ml_port = struct.unpack_from('>H', payload, offset)[0]
    offset += 2
    
    # TS Server
    ts_active = struct.unpack_from('>B', payload, offset)[0]
    offset += 1
    ts_port = struct.unpack_from('>H', payload, offset)[0]
    offset += 2
    
    # API Server
    api_active = struct.unpack_from('>B', payload, offset)[0]
    offset += 1
    api_port_resp = struct.unpack_from('>H', payload, offset)[0]
    offset += 2
    
    # Stats
    rovers_online = struct.unpack_from('>H', payload, offset)[0]
    offset += 2
    missions_active = struct.unpack_from('>H', payload, offset)[0]
    offset += 2
    missions_completed = struct.unpack_from('>H', payload, offset)[0]
    offset += 2
    telemetry_received = struct.unpack_from('>I', payload, offset)[0]
    offset += 4
    
    timestamp = struct.unpack_from('>d', payload, offset)[0]
    
    print("\n  🖥️  SERVIDORES:")
    print(f"      MissionLink (UDP):    {'✓ ATIVO' if ml_active else '✗ INATIVO'} (porta {ml_port})")
    print(f"      TelemetryStream (TCP): {'✓ ATIVO' if ts_active else '✗ INATIVO'} (porta {ts_port})")
    print(f"      API Observation (TCP): {'✓ ATIVO' if api_active else '✗ INATIVO'} (porta {api_port_resp})")
    
    print("\n  📊 ESTATÍSTICAS:")
    print(f"      Rovers online: {rovers_online}")
    print(f"      Missões ativas: {missions_active}")
    print(f"      Missões completas: {missions_completed}")
    print(f"      Telemetrias recebidas: {telemetry_received}")
    
    print(f"\n  🕐 Timestamp: {time.ctime(timestamp)}")
    print("\n" + "=" * 70)


# ========================
# MAIN
# ========================

def print_usage():
    """Mostrar ajuda"""
    print("""
GROUND CONTROL CLIENT - Comando e Controle de Rovers

Uso:
    python3 gc_client_binary.py [--host IP] [--port PORT] <comando>

Comandos:
    --rovers                Listar todos os rovers online
    --telemetry <rover_id>  Obter telemetria de um rover específico
    --status                Estado geral do sistema

Opções:
    --host IP               IP do API Server (padrão: 127.0.0.1)
    --port PORT             Porta do API Server (padrão: 8080)

Exemplos:
    python3 gc_client_binary.py --rovers
    python3 gc_client_binary.py --telemetry R-001
    python3 gc_client_binary.py --status
    python3 gc_client_binary.py --host 192.168.1.100 --rovers
""")


def main():
    """Entry point"""
    # Configurações padrão
    api_host = '127.0.0.1'
    api_port = 8080
    
    # Parse argumentos
    args = sys.argv[1:]
    
    if len(args) == 0:
        print_usage()
        sys.exit(0)
    
    # Processar --host e --port
    i = 0
    while i < len(args):
        if args[i] == '--host' and i + 1 < len(args):
            api_host = args[i + 1]
            args = args[:i] + args[i+2:]
        elif args[i] == '--port' and i + 1 < len(args):
            api_port = int(args[i + 1])
            args = args[:i] + args[i+2:]
        else:
            i += 1
    
    # Processar comandos
    if len(args) == 0:
        print("❌ Comando não especificado")
        print_usage()
        sys.exit(1)
    
    if args[0] == '--rovers':
        cmd_rovers(api_host, api_port)
    
    elif args[0] == '--telemetry':
        if len(args) < 2:
            print("❌ Uso: --telemetry <rover_id>")
            sys.exit(1)
        rover_id = args[1]
        cmd_telemetry(api_host, api_port, rover_id)
    
    elif args[0] == '--status':
        cmd_status(api_host, api_port)
    
    elif args[0] in ['-h', '--help', 'help']:
        print_usage()
    
    else:
        print(f"❌ Comando desconhecido: {args[0]}")
        print_usage()
        sys.exit(1)


if __name__ == "__main__":
    main()
