"""
Funções auxiliares para API Observation Protocol (Binário)
Trabalho Prático 2 - Comunicações por Computador
Fase 5 - API Observation (TCP)

ESTRUTURA DO PROTOCOLO API:
============================
Header (16 bytes fixos):
  - Magic Number (4 bytes): 0x4343434D ("CCCM")
  - Tipo Mensagem (1 byte): código 0x10-0x14
  - Payload Size (2 bytes): uint16
  - Checksum CRC32 (4 bytes): uint32
  - Reserved (5 bytes): padding

Payload (variável):
  - Estrutura específica por comando
"""
import struct
import time
import zlib


# ========================
# CONSTANTES DO PROTOCOLO
# ========================

API_MAGIC = 0x4343434D  # "CCCM" em hex
HEADER_SIZE = 16        # bytes
MAX_PAYLOAD_SIZE = 65535  # 64KB (uint16 max)

# Tipos de comandos API (1 byte)
API_COMMANDS = {
    'LIST_ROVERS': 0x10,
    'GET_TELEMETRY': 0x11,
    'GET_TELEMETRY_HISTORY': 0x12,
    'LIST_MISSIONS': 0x13,
    'GET_STATUS': 0x14,
    'ERROR': 0xFF
}

API_COMMANDS_INV = {v: k for k, v in API_COMMANDS.items()}

# Status de rovers
ROVER_STATUS = {
    'IDLE': 0,
    'IN_MISSION': 1,
    'CHARGING': 2,
    'ERROR': 3
}

ROVER_STATUS_INV = {v: k for k, v in ROVER_STATUS.items()}

# Status de missões
MISSION_STATUS = {
    'PENDING': 0,
    'IN_PROGRESS': 1,
    'COMPLETED': 2,
    'FAILED': 3
}

MISSION_STATUS_INV = {v: k for k, v in MISSION_STATUS.items()}

# Tipos de missão
MISSION_TYPES = {
    'CAPTURE_IMAGE': 0,
    'COLLECT_SAMPLE': 1,
    'MEASURE_RADIATION': 2,
    'PATROL_AREA': 3
}

MISSION_TYPES_INV = {v: k for k, v in MISSION_TYPES.items()}


# ========================
# FUNÇÕES DE CODIFICAÇÃO
# ========================

def calculate_crc32(data):
    """
    Calcular CRC32 de dados binários
    
    Args:
        data: bytes
    
    Returns:
        int: CRC32 (32-bit unsigned)
    """
    return zlib.crc32(data) & 0xFFFFFFFF


def encode_header(msg_type, payload_size, checksum=0):
    """
    Codificar header do protocolo API
    
    Args:
        msg_type: int (tipo de comando)
        payload_size: int (tamanho do payload)
        checksum: int (CRC32 do payload)
    
    Returns:
        bytes: Header de 16 bytes
    """
    return struct.pack(
        '>I B H I 5x',  # big-endian
        API_MAGIC,      # 4 bytes
        msg_type,       # 1 byte
        payload_size,   # 2 bytes
        checksum,       # 4 bytes
        # 5 bytes padding
    )


def decode_header(header_bytes):
    """
    Descodificar header do protocolo API
    
    Args:
        header_bytes: bytes (16 bytes)
    
    Returns:
        dict: {'magic', 'msg_type', 'payload_size', 'checksum'}
    
    Raises:
        ValueError: Se header inválido
    """
    if len(header_bytes) < HEADER_SIZE:
        raise ValueError(f"Header incompleto: {len(header_bytes)} bytes")
    
    magic, msg_type, payload_size, checksum = struct.unpack('>I B H I 5x', header_bytes)
    
    if magic != API_MAGIC:
        raise ValueError(f"Magic number inválido: 0x{magic:08X}")
    
    return {
        'magic': magic,
        'msg_type': msg_type,
        'payload_size': payload_size,
        'checksum': checksum
    }


def encode_response(msg_type, payload):
    """
    Codificar resposta completa (header + payload)
    
    Args:
        msg_type: int (tipo de resposta)
        payload: bytes (dados da resposta)
    
    Returns:
        bytes: Pacote completo
    """
    checksum = calculate_crc32(payload) if payload else 0
    header = encode_header(msg_type, len(payload), checksum)
    return header + payload


def encode_error(error_message):
    """
    Codificar mensagem de erro
    
    Args:
        error_message: str
    
    Returns:
        bytes: Pacote de erro
    """
    error_bytes = error_message.encode('utf-8')[:255]
    payload = struct.pack('>B', len(error_bytes)) + error_bytes
    return encode_response(API_COMMANDS['ERROR'], payload)


# ========================
# CODIFICAÇÃO DE PAYLOADS
# ========================

def encode_list_rovers_response(rovers_dict):
    """
    Codificar resposta LIST_ROVERS
    
    Args:
        rovers_dict: dict {rover_id: {'status', 'last_seen', 'mission'}}
    
    Returns:
        bytes: Payload codificado
    """
    payload = struct.pack('>B', len(rovers_dict))  # num_rovers
    
    for rover_id, info in rovers_dict.items():
        # Rover ID
        rover_id_bytes = rover_id.encode('utf-8')
        payload += struct.pack('>B', len(rover_id_bytes))
        payload += rover_id_bytes
        
        # Status
        status_str = info.get('status', 'IDLE')
        status = ROVER_STATUS.get(status_str, 0)
        payload += struct.pack('>B', status)
        
        # Last seen
        last_seen = info.get('last_seen', time.time())
        payload += struct.pack('>d', last_seen)
        
        # Mission info
        mission = info.get('mission')
        if mission:
            payload += struct.pack('>B', 1)  # has_mission
            
            mission_id = mission.get('mission_id', '')
            mission_id_bytes = mission_id.encode('utf-8')
            payload += struct.pack('>B', len(mission_id_bytes))
            payload += mission_id_bytes
            
            progress = mission.get('progress', 0.0)
            payload += struct.pack('>f', progress)
        else:
            payload += struct.pack('>B', 0)  # has_mission=False
    
    return payload


def encode_telemetry_response(telemetry_dict, found=True):
    """
    Codificar resposta GET_TELEMETRY
    
    Args:
        telemetry_dict: dict ou None
        found: bool
    
    Returns:
        bytes: Payload codificado
    """
    if not found or not telemetry_dict:
        return struct.pack('>B', 0)  # found=False
    
    payload = struct.pack('>B', 1)  # found=True
    
    # Timestamp
    timestamp = telemetry_dict.get('timestamp', time.time())
    payload += struct.pack('>d', timestamp)
    
    # Status
    status_str = telemetry_dict.get('status', 'IDLE')
    status = ROVER_STATUS.get(status_str, 0)
    payload += struct.pack('>B', status)
    
    # Position
    pos = telemetry_dict.get('position', {})
    x = pos.get('x', 0.0)
    y = pos.get('y', 0.0)
    payload += struct.pack('>ff', x, y)
    
    # Battery, velocity, temperature
    battery = telemetry_dict.get('battery', 0.0)
    velocity = telemetry_dict.get('velocity', 0.0)
    temperature = telemetry_dict.get('temperature', 0.0)
    payload += struct.pack('>fff', battery, velocity, temperature)
    
    # Mission info
    mission = telemetry_dict.get('mission')
    if mission:
        payload += struct.pack('>B', 1)  # has_mission
        
        mission_id = mission.get('mission_id', '')
        mission_id_bytes = mission_id.encode('utf-8')
        payload += struct.pack('>B', len(mission_id_bytes))
        payload += mission_id_bytes
        
        progress = mission.get('progress', 0.0)
        payload += struct.pack('>f', progress)
    else:
        payload += struct.pack('>B', 0)  # has_mission=False
    
    return payload


def encode_status_response(ml_active, ts_active, api_active, stats):
    """
    Codificar resposta GET_STATUS
    
    Args:
        ml_active: bool
        ts_active: bool
        api_active: bool
        stats: dict {'rovers_online', 'missions_active', 'missions_completed', 'telemetry_received'}
    
    Returns:
        bytes: Payload codificado
    """
    payload = struct.pack('>B', 1 if ml_active else 0)
    payload += struct.pack('>H', 5000)  # ML port
    
    payload += struct.pack('>B', 1 if ts_active else 0)
    payload += struct.pack('>H', 5001)  # TS port
    
    payload += struct.pack('>B', 1 if api_active else 0)
    payload += struct.pack('>H', 8080)  # API port
    
    payload += struct.pack('>H', stats.get('rovers_online', 0))
    payload += struct.pack('>H', stats.get('missions_active', 0))
    payload += struct.pack('>H', stats.get('missions_completed', 0))
    payload += struct.pack('>I', stats.get('telemetry_received', 0))
    
    payload += struct.pack('>d', time.time())  # timestamp
    
    return payload


# ========================
# DESCODIFICAÇÃO DE PAYLOADS
# ========================

def decode_request(header_info, payload):
    """
    Descodificar request do Ground Control
    
    Args:
        header_info: dict (resultado de decode_header)
        payload: bytes
    
    Returns:
        dict: Request descodificado
    """
    msg_type = header_info['msg_type']
    
    if msg_type == API_COMMANDS['LIST_ROVERS']:
        return {'type': 'LIST_ROVERS'}
    
    elif msg_type == API_COMMANDS['GET_TELEMETRY']:
        offset = 0
        rover_id_len = struct.unpack_from('>B', payload, offset)[0]
        offset += 1
        rover_id = payload[offset:offset+rover_id_len].decode('utf-8')
        return {'type': 'GET_TELEMETRY', 'rover_id': rover_id}
    
    elif msg_type == API_COMMANDS['GET_TELEMETRY_HISTORY']:
        offset = 0
        rover_id_len = struct.unpack_from('>B', payload, offset)[0]
        offset += 1
        rover_id = payload[offset:offset+rover_id_len].decode('utf-8')
        offset += rover_id_len
        limit = struct.unpack_from('>H', payload, offset)[0]
        return {'type': 'GET_TELEMETRY_HISTORY', 'rover_id': rover_id, 'limit': limit}
    
    elif msg_type == API_COMMANDS['LIST_MISSIONS']:
        return {'type': 'LIST_MISSIONS'}
    
    elif msg_type == API_COMMANDS['GET_STATUS']:
        return {'type': 'GET_STATUS'}
    
    else:
        raise ValueError(f"Comando desconhecido: 0x{msg_type:02X}")


def decode_list_rovers_response(payload):
    """
    Descodificar resposta LIST_ROVERS
    
    Args:
        payload: bytes
    
    Returns:
        list: [{'rover_id', 'status', 'last_seen', 'mission'}, ...]
    """
    rovers = []
    offset = 0
    
    num_rovers = struct.unpack_from('>B', payload, offset)[0]
    offset += 1
    
    for _ in range(num_rovers):
        rover = {}
        
        # Rover ID
        rover_id_len = struct.unpack_from('>B', payload, offset)[0]
        offset += 1
        rover['rover_id'] = payload[offset:offset+rover_id_len].decode('utf-8')
        offset += rover_id_len
        
        # Status
        status_code = struct.unpack_from('>B', payload, offset)[0]
        rover['status'] = ROVER_STATUS_INV.get(status_code, 'UNKNOWN')
        offset += 1
        
        # Last seen
        rover['last_seen'] = struct.unpack_from('>d', payload, offset)[0]
        offset += 8
        
        # Mission
        has_mission = struct.unpack_from('>B', payload, offset)[0]
        offset += 1
        
        if has_mission:
            mission = {}
            
            mission_id_len = struct.unpack_from('>B', payload, offset)[0]
            offset += 1
            mission['mission_id'] = payload[offset:offset+mission_id_len].decode('utf-8')
            offset += mission_id_len
            
            mission['progress'] = struct.unpack_from('>f', payload, offset)[0]
            offset += 4
            
            rover['mission'] = mission
        else:
            rover['mission'] = None
        
        rovers.append(rover)
    
    return rovers


def decode_telemetry_response(payload):
    """
    Descodificar resposta GET_TELEMETRY
    
    Args:
        payload: bytes
    
    Returns:
        dict ou None: Telemetria ou None se não encontrado
    """
    offset = 0
    found = struct.unpack_from('>B', payload, offset)[0]
    offset += 1
    
    if not found:
        return None
    
    telemetry = {}
    
    # Timestamp
    telemetry['timestamp'] = struct.unpack_from('>d', payload, offset)[0]
    offset += 8
    
    # Status
    status_code = struct.unpack_from('>B', payload, offset)[0]
    telemetry['status'] = ROVER_STATUS_INV.get(status_code, 'UNKNOWN')
    offset += 1
    
    # Position
    x, y = struct.unpack_from('>ff', payload, offset)
    telemetry['position'] = {'x': x, 'y': y}
    offset += 8
    
    # Battery, velocity, temperature
    battery, velocity, temperature = struct.unpack_from('>fff', payload, offset)
    telemetry['battery'] = battery
    telemetry['velocity'] = velocity
    telemetry['temperature'] = temperature
    offset += 12
    
    # Mission
    has_mission = struct.unpack_from('>B', payload, offset)[0]
    offset += 1
    
    if has_mission:
        mission = {}
        
        mission_id_len = struct.unpack_from('>B', payload, offset)[0]
        offset += 1
        mission['mission_id'] = payload[offset:offset+mission_id_len].decode('utf-8')
        offset += mission_id_len
        
        mission['progress'] = struct.unpack_from('>f', payload, offset)[0]
        
        telemetry['mission'] = mission
    else:
        telemetry['mission'] = None
    
    return telemetry


def decode_status_response(payload):
    """
    Descodificar resposta GET_STATUS
    
    Args:
        payload: bytes
    
    Returns:
        dict: Estado do sistema
    """
    offset = 0
    
    ml_active = struct.unpack_from('>B', payload, offset)[0]
    offset += 1
    ml_port = struct.unpack_from('>H', payload, offset)[0]
    offset += 2
    
    ts_active = struct.unpack_from('>B', payload, offset)[0]
    offset += 1
    ts_port = struct.unpack_from('>H', payload, offset)[0]
    offset += 2
    
    api_active = struct.unpack_from('>B', payload, offset)[0]
    offset += 1
    api_port = struct.unpack_from('>H', payload, offset)[0]
    offset += 2
    
    rovers_online = struct.unpack_from('>H', payload, offset)[0]
    offset += 2
    missions_active = struct.unpack_from('>H', payload, offset)[0]
    offset += 2
    missions_completed = struct.unpack_from('>H', payload, offset)[0]
    offset += 2
    telemetry_received = struct.unpack_from('>I', payload, offset)[0]
    offset += 4
    
    timestamp = struct.unpack_from('>d', payload, offset)[0]
    
    return {
        'system': {
            'ml_server': {'active': bool(ml_active), 'port': ml_port},
            'ts_server': {'active': bool(ts_active), 'port': ts_port},
            'api_server': {'active': bool(api_active), 'port': api_port}
        },
        'stats': {
            'rovers_online': rovers_online,
            'missions_active': missions_active,
            'missions_completed': missions_completed,
            'telemetry_received': telemetry_received
        },
        'timestamp': timestamp
    }
