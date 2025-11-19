"""
Funções auxiliares para Protocolo Binário - Nave-Mãe
Trabalho Prático 2 - Comunicações por Computador

ESTRUTURA DO PROTOCOLO BINÁRIO:
================================
Header (16 bytes fixos):
  - Magic Number (2 bytes): 0xCC02
  - Versão (1 byte): 0x01
  - Tipo Mensagem (1 byte): código 0x01-0x06
  - Seq Number (4 bytes): uint32
  - Payload Size (2 bytes): uint16
  - Reserved (2 bytes): 0x0000
  - Checksum CRC32 (4 bytes): uint32

Payload (variável, máx 1456 bytes):
  - Estrutura específica por tipo de mensagem
"""
import struct
import time
import zlib


# ========================
# CONSTANTES DO PROTOCOLO
# ========================

MAGIC_NUMBER = 0xCC02  # Identificador do protocolo
VERSION = 0x01         # Versão atual
MAX_PAYLOAD_SIZE = 1456  # bytes (1472 MTU - 16 header)
HEADER_SIZE = 16       # bytes

# Tipos de mensagens (1 byte)
MSG_TYPES = {
    'REQUEST_MISSION': 0x01,
    'MISSION_ASSIGNMENT': 0x02,
    'MISSION_UPDATE': 0x03,
    'MISSION_COMPLETE': 0x04,
    'ACK': 0x05,
    'NACK': 0x06,
    'TELEMETRY': 0x07  # Novo: TelemetryStream
}

MSG_TYPES_INV = {v: k for k, v in MSG_TYPES.items()}

# Tipos de missão (1 byte)
MISSION_TYPES = {
    'CAPTURE_IMAGE': 0x01,
    'COLLECT_SAMPLE': 0x02,
    'SCIENTIFIC_ANALYSIS': 0x03,
    'PATROL_AREA': 0x04,
    'MEASURE_RADIATION': 0x05
}

MISSION_TYPES_INV = {v: k for k, v in MISSION_TYPES.items()}

# Status de resultado (1 byte)
RESULT_STATUS = {
    'SUCCESS': 0x01,
    'FAILED': 0x02,
    'ABORTED': 0x03
}

RESULT_STATUS_INV = {v: k for k, v in RESULT_STATUS.items()}

# Códigos de erro NACK (1 byte)
NACK_REASONS = {
    'INVALID_CHECKSUM': 0x01,
    'MALFORMED_MESSAGE': 0x02,
    'ROVER_BUSY': 0x03,
    'UNKNOWN_MISSION': 0x04,
    'NO_MISSIONS': 0x05
}

NACK_REASONS_INV = {v: k for k, v in NACK_REASONS.items()}


# ========================
# FUNÇÕES DE CHECKSUM
# ========================

def calculate_checksum(data):
    """
    Calcular checksum CRC32
    
    Args:
        data: bytes
    
    Returns:
        int: CRC32 (4 bytes)
    """
    return zlib.crc32(data) & 0xFFFFFFFF


# ========================
# HEADER
# ========================

def pack_header(msg_type, seq_num, payload_size):
    """
    Empacotar header (16 bytes)
    
    Estrutura: >HBBIHHI (big-endian)
    - Magic (2B)
    - Version (1B)
    - Type (1B)
    - SeqNum (4B)
    - PayloadSize (2H)
    - Reserved (2B)
    - Checksum (4B) - será preenchido depois
    
    Args:
        msg_type: str - tipo da mensagem
        seq_num: int - número de sequência
        payload_size: int - tamanho do payload
    
    Returns:
        bytes: Header (16 bytes)
    """
    msg_type_code = MSG_TYPES.get(msg_type, 0x00)
    
    # Empacotar sem checksum primeiro (placeholder 0x00000000)
    header = struct.pack(
        '>HBBIHHI',
        MAGIC_NUMBER,
        VERSION,
        msg_type_code,
        seq_num,
        payload_size,
        0x0000,  # Reserved
        0x00000000  # Checksum placeholder
    )
    
    return header


def unpack_header(data):
    """
    Desempacotar header
    
    Args:
        data: bytes (mínimo 16 bytes)
    
    Returns:
        dict: {magic, version, msg_type, seq_num, payload_size, checksum}
    
    Raises:
        ValueError: Se header inválido
    """
    if len(data) < HEADER_SIZE:
        raise ValueError(f"Header muito pequeno: {len(data)} bytes (esperado {HEADER_SIZE})")
    
    magic, version, msg_type_code, seq_num, payload_size, reserved, checksum = struct.unpack(
        '>HBBIHHI',
        data[:HEADER_SIZE]
    )
    
    if magic != MAGIC_NUMBER:
        raise ValueError(f"Magic number inválido: 0x{magic:04X} (esperado 0x{MAGIC_NUMBER:04X})")
    
    if version != VERSION:
        raise ValueError(f"Versão inválida: {version} (esperado {VERSION})")
    
    msg_type = MSG_TYPES_INV.get(msg_type_code, f'UNKNOWN_0x{msg_type_code:02X}')
    
    return {
        'magic': magic,
        'version': version,
        'msg_type': msg_type,
        'msg_type_code': msg_type_code,
        'seq_num': seq_num,
        'payload_size': payload_size,
        'checksum': checksum
    }


# ========================
# STRING HELPERS
# ========================

def pack_string(s, max_len):
    """
    Empacotar string com tamanho fixo (null-padded)
    
    Args:
        s: str
        max_len: int - tamanho em bytes
    
    Returns:
        bytes
    """
    s_bytes = s.encode('utf-8')[:max_len]
    return s_bytes + b'\x00' * (max_len - len(s_bytes))


def unpack_string(data):
    """
    Desempacotar string (null-terminated)
    
    Args:
        data: bytes
    
    Returns:
        str
    """
    null_idx = data.find(b'\x00')
    if null_idx == -1:
        null_idx = len(data)
    return data[:null_idx].decode('utf-8', errors='ignore')


# ========================
# ENCODERS (Dict → Bytes)
# ========================

def encode_request_mission(rover_id, seq_num, timestamp):
    """
    Codificar REQUEST_MISSION
    
    Payload (24 bytes):
    - rover_id (16 bytes): string null-padded
    - timestamp (4 bytes): uint32
    - padding (4 bytes)
    
    Returns:
        bytes: Pacote completo (header + payload)
    """
    # Payload
    payload = pack_string(rover_id, 16)
    payload += struct.pack('>I', timestamp)
    payload += b'\x00' * 4  # padding
    
    # Header (sem checksum)
    header = pack_header('REQUEST_MISSION', seq_num, len(payload))
    
    # Calcular checksum (header[:-4] + payload)
    data_for_checksum = header[:-4] + payload
    checksum = calculate_checksum(data_for_checksum)
    
    # Inserir checksum no header
    header_with_checksum = header[:-4] + struct.pack('>I', checksum)
    
    return header_with_checksum + payload


def encode_mission_assignment(mission, seq_num):
    """
    Codificar MISSION_ASSIGNMENT
    
    Payload (128 bytes):
    - mission_id (16 bytes): string
    - mission_type (1 byte): código
    - area_x1, area_y1, area_x2, area_y2 (4 floats = 16 bytes)
    - target_x, target_y (2 floats = 8 bytes)
    - duration (4 bytes): uint32
    - update_interval (4 bytes): uint32
    - padding até 128 bytes
    
    Returns:
        bytes: Pacote completo
    """
    mission_type_code = MISSION_TYPES.get(mission['type'], 0x00)
    area = mission['area']
    target = mission.get('target', {'x': 0.0, 'y': 0.0})
    
    # Payload
    payload = pack_string(mission['mission_id'], 16)
    payload += struct.pack('>B', mission_type_code)
    payload += struct.pack('>ffff', area['x1'], area['y1'], area['x2'], area['y2'])
    payload += struct.pack('>ff', target['x'], target['y'])
    payload += struct.pack('>II', mission['duration'], mission['update_interval'])
    
    # Padding até 128 bytes
    payload += b'\x00' * (128 - len(payload))
    
    # Header
    header = pack_header('MISSION_ASSIGNMENT', seq_num, len(payload))
    
    # Checksum
    checksum = calculate_checksum(header[:-4] + payload)
    header_with_checksum = header[:-4] + struct.pack('>I', checksum)
    
    return header_with_checksum + payload


def encode_mission_update(rover_id, mission_id, progress, seq_num, timestamp):
    """
    Codificar MISSION_UPDATE
    
    Payload (40 bytes):
    - rover_id (16 bytes)
    - mission_id (16 bytes)
    - progress (4 bytes): float
    - timestamp (4 bytes): uint32
    
    Returns:
        bytes: Pacote completo
    """
    payload = pack_string(rover_id, 16)
    payload += pack_string(mission_id, 16)
    payload += struct.pack('>f', progress)
    payload += struct.pack('>I', timestamp)
    
    header = pack_header('MISSION_UPDATE', seq_num, len(payload))
    checksum = calculate_checksum(header[:-4] + payload)
    header_with_checksum = header[:-4] + struct.pack('>I', checksum)
    
    return header_with_checksum + payload


def encode_mission_complete(rover_id, mission_id, result, seq_num, timestamp):
    """
    Codificar MISSION_COMPLETE
    
    Payload (37 bytes):
    - rover_id (16 bytes)
    - mission_id (16 bytes)
    - result (1 byte): código
    - timestamp (4 bytes): uint32
    
    Returns:
        bytes: Pacote completo
    """
    result_code = RESULT_STATUS.get(result, 0x00)
    
    payload = pack_string(rover_id, 16)
    payload += pack_string(mission_id, 16)
    payload += struct.pack('>B', result_code)
    payload += struct.pack('>I', timestamp)
    
    header = pack_header('MISSION_COMPLETE', seq_num, len(payload))
    checksum = calculate_checksum(header[:-4] + payload)
    header_with_checksum = header[:-4] + struct.pack('>I', checksum)
    
    return header_with_checksum + payload


def encode_ack(seq_num):
    """
    Codificar ACK
    
    Payload (0 bytes): vazio
    
    Returns:
        bytes: Pacote completo (só header)
    """
    header = pack_header('ACK', seq_num, 0)
    checksum = calculate_checksum(header[:-4])
    header_with_checksum = header[:-4] + struct.pack('>I', checksum)
    
    return header_with_checksum


def encode_nack(seq_num, reason):
    """
    Codificar NACK
    
    Payload (1 byte):
    - reason_code (1 byte)
    
    Returns:
        bytes: Pacote completo
    """
    reason_code = NACK_REASONS.get(reason, 0x00)
    payload = struct.pack('>B', reason_code)
    
    header = pack_header('NACK', seq_num, len(payload))
    checksum = calculate_checksum(header[:-4] + payload)
    header_with_checksum = header[:-4] + struct.pack('>I', checksum)
    
    return header_with_checksum + payload


# ========================
# DECODERS (Bytes → Dict)
# ========================

def decode_message(data):
    """
    Descodificar mensagem binária completa
    
    Args:
        data: bytes
    
    Returns:
        dict: Mensagem descodificada
    
    Raises:
        ValueError: Se mensagem inválida
    """
    if len(data) < HEADER_SIZE:
        raise ValueError(f"Mensagem muito pequena: {len(data)} bytes")
    
    # 1. Desempacotar header
    header = unpack_header(data)
    msg_type = header['msg_type']
    seq_num = header['seq_num']
    payload_size = header['payload_size']
    received_checksum = header['checksum']
    
    # 2. Validar tamanho
    expected_size = HEADER_SIZE + payload_size
    if len(data) < expected_size:
        raise ValueError(f"Payload incompleto: {len(data)} < {expected_size}")
    
    # 3. Verificar checksum
    payload = data[HEADER_SIZE:expected_size]
    calculated_checksum = calculate_checksum(data[:HEADER_SIZE-4] + payload)
    
    if calculated_checksum != received_checksum:
        raise ValueError(
            f"Checksum inválido: 0x{received_checksum:08X} != 0x{calculated_checksum:08X}"
        )
    
    # 4. Descodificar payload conforme tipo
    if msg_type == 'REQUEST_MISSION':
        return decode_request_mission(payload, seq_num)
    
    elif msg_type == 'MISSION_ASSIGNMENT':
        return decode_mission_assignment(payload, seq_num)
    
    elif msg_type == 'MISSION_UPDATE':
        return decode_mission_update(payload, seq_num)
    
    elif msg_type == 'MISSION_COMPLETE':
        return decode_mission_complete(payload, seq_num)
    
    elif msg_type == 'ACK':
        return {'type': 'ACK', 'seq_num': seq_num}
    
    elif msg_type == 'NACK':
        return decode_nack(payload, seq_num)
    
    elif msg_type == 'TELEMETRY':
        # Reconstruir pacote completo (header + payload) para decode_telemetry
        full_packet = data[:HEADER_SIZE + payload_size]
        telemetry_data = decode_telemetry(full_packet)
        return {
            'type': 'TELEMETRY',
            'seq_num': seq_num,
            'data': telemetry_data
        }
    
    else:
        raise ValueError(f"Tipo de mensagem desconhecido: {msg_type}")


def decode_request_mission(payload, seq_num):
    """Descodificar REQUEST_MISSION"""
    rover_id = unpack_string(payload[:16])
    timestamp, = struct.unpack('>I', payload[16:20])
    
    return {
        'type': 'REQUEST_MISSION',
        'rover_id': rover_id,
        'seq_num': seq_num,
        'timestamp': timestamp
    }


def decode_mission_assignment(payload, seq_num):
    """Descodificar MISSION_ASSIGNMENT"""
    mission_id = unpack_string(payload[:16])
    mission_type_code, = struct.unpack('>B', payload[16:17])
    mission_type = MISSION_TYPES_INV.get(mission_type_code, 'UNKNOWN')
    
    area_x1, area_y1, area_x2, area_y2 = struct.unpack('>ffff', payload[17:33])
    target_x, target_y = struct.unpack('>ff', payload[33:41])
    duration, update_interval = struct.unpack('>II', payload[41:49])
    
    return {
        'type': 'MISSION_ASSIGNMENT',
        'seq_num': seq_num,
        'mission': {
            'mission_id': mission_id,
            'type': mission_type,
            'area': {
                'x1': area_x1,
                'y1': area_y1,
                'x2': area_x2,
                'y2': area_y2
            },
            'target': {
                'x': target_x,
                'y': target_y
            },
            'duration': duration,
            'update_interval': update_interval
        }
    }


def decode_mission_update(payload, seq_num):
    """Descodificar MISSION_UPDATE"""
    rover_id = unpack_string(payload[:16])
    mission_id = unpack_string(payload[16:32])
    progress, = struct.unpack('>f', payload[32:36])
    timestamp, = struct.unpack('>I', payload[36:40])
    
    return {
        'type': 'MISSION_UPDATE',
        'rover_id': rover_id,
        'mission_id': mission_id,
        'progress': progress,
        'seq_num': seq_num,
        'timestamp': timestamp
    }


def decode_mission_complete(payload, seq_num):
    """Descodificar MISSION_COMPLETE"""
    rover_id = unpack_string(payload[:16])
    mission_id = unpack_string(payload[16:32])
    result_code, = struct.unpack('>B', payload[32:33])
    result = RESULT_STATUS_INV.get(result_code, 'UNKNOWN')
    timestamp, = struct.unpack('>I', payload[33:37])
    
    return {
        'type': 'MISSION_COMPLETE',
        'rover_id': rover_id,
        'mission_id': mission_id,
        'result': result,
        'seq_num': seq_num,
        'timestamp': timestamp
    }


def decode_nack(payload, seq_num):
    """Descodificar NACK"""
    reason_code, = struct.unpack('>B', payload[:1])
    reason = NACK_REASONS_INV.get(reason_code, 'UNKNOWN')
    
    return {
        'type': 'NACK',
        'seq_num': seq_num,
        'reason': reason
    }


# ========================
# UTILITIES
# ========================

def get_timestamp():
    """Retornar timestamp Unix atual"""
    return int(time.time())


# ========================
# TELEMETRY (FASE 4)
# ========================

def encode_telemetry(rover_id, timestamp, battery, position_x, position_y, 
                     status, velocity, temperature, mission_id=None, 
                     mission_type=None, mission_progress=None, seq_num=0):
    """
    Codificar mensagem TELEMETRY (binário)
    
    Estrutura do Payload (52 bytes fixos):
      - Rover ID (16 bytes): string fixed
      - Timestamp (4 bytes): uint32
      - Battery (4 bytes): float
      - Position X (4 bytes): float
      - Position Y (4 bytes): float
      - Status (1 byte): 0x01=IDLE, 0x02=WAITING, 0x03=IN_MISSION, 0x04=CHARGING, 0x05=ERROR
      - Velocity (4 bytes): float
      - Temperature (4 bytes): float
      - Has Mission (1 byte): 0x00=No, 0x01=Yes
      - Mission ID (16 bytes): string fixed (se has_mission=1)
      - Mission Type (1 byte): código do tipo (se has_mission=1)
      - Mission Progress (4 bytes): float 0-100 (se has_mission=1)
    
    Payload total: 53 bytes (sem missão) ou 74 bytes (com missão)
    
    Args:
        rover_id: str - ID do rover
        timestamp: int - Unix timestamp
        battery: float - nível bateria 0-100
        position_x: float - coordenada X
        position_y: float - coordenada Y
        status: str - IDLE, WAITING_MISSION, IN_MISSION, CHARGING, ERROR
        velocity: float - velocidade em m/s
        temperature: float - temperatura em celsius
        mission_id: str (opcional) - ID da missão
        mission_type: str (opcional) - tipo da missão
        mission_progress: float (opcional) - progresso 0-100
        seq_num: int - número de sequência
    
    Returns:
        bytes: Pacote binário completo
    """
    # Mapear status para código
    STATUS_CODES = {
        'IDLE': 0x01,
        'WAITING_MISSION': 0x02,
        'IN_MISSION': 0x03,
        'CHARGING': 0x04,
        'ERROR': 0x05
    }
    status_code = STATUS_CODES.get(status, 0x01)
    
    # Determinar se tem missão
    has_mission = 0x01 if (mission_id and mission_type) else 0x00
    
    # Payload base (37 bytes): rover_id(16) + timestamp(4) + battery(4) + pos_x(4) + pos_y(4) + status(1) + velocity(4) + temperature(4)
    payload = struct.pack(
        '>16sIfffBff',
        pack_string(rover_id, 16),
        timestamp,
        battery,
        position_x,
        position_y,
        status_code,
        velocity,
        temperature
    )
    
    # Adicionar flag has_mission (1 byte)
    payload += struct.pack('>B', has_mission)
    
    # Adicionar dados de missão se existirem (21 bytes)
    if has_mission:
        mission_type_code = MISSION_TYPES.get(mission_type, 0x00)
        payload += struct.pack(
            '>16sBf',
            pack_string(mission_id, 16),
            mission_type_code,
            mission_progress if mission_progress else 0.0
        )
    
    # Criar header
    payload_size = len(payload)
    header = pack_header('TELEMETRY', seq_num, payload_size)
    
    # Calcular checksum (header sem checksum + payload)
    header_without_checksum = header[:-4]
    checksum = calculate_checksum(header_without_checksum + payload)
    
    # Substituir checksum no header
    header = header[:-4] + struct.pack('>I', checksum)
    
    # Pacote completo
    packet = header + payload
    
    return packet


def decode_telemetry(data):
    """
    Decodificar mensagem TELEMETRY
    
    Args:
        data: bytes - pacote binário completo
    
    Returns:
        dict: Dados da telemetria
    
    Raises:
        ValueError: Se formato inválido
    """
    if len(data) < HEADER_SIZE + 42:
        raise ValueError(f"Pacote TELEMETRY muito pequeno: {len(data)} bytes")
    
    payload = data[HEADER_SIZE:]
    
    # Desempacotar payload base (42 bytes): rover_id(16) + timestamp(4) + battery(4) + pos_x(4) + pos_y(4) + status(1) + velocity(4) + temperature(4) + has_mission(1)
    rover_id_bytes, timestamp, battery, pos_x, pos_y, status_code, velocity, temperature, has_mission = struct.unpack(
        '>16sIfffBffB',
        payload[:42]
    )
    
    rover_id = unpack_string(rover_id_bytes)
    
    # Mapear status code para string
    STATUS_CODES_INV = {
        0x01: 'IDLE',
        0x02: 'WAITING_MISSION',
        0x03: 'IN_MISSION',
        0x04: 'CHARGING',
        0x05: 'ERROR'
    }
    status = STATUS_CODES_INV.get(status_code, 'UNKNOWN')
    
    telemetry = {
        'rover_id': rover_id,
        'timestamp': timestamp,
        'battery': round(battery, 2),
        'position': {
            'x': round(pos_x, 2),
            'y': round(pos_y, 2)
        },
        'status': status,
        'velocity': round(velocity, 2),
        'temperature': round(temperature, 1)
    }
    
    # Desempacotar missão se existir
    if has_mission == 0x01 and len(payload) >= 63:
        mission_id_bytes, mission_type_code, mission_progress = struct.unpack(
            '>16sBf',
            payload[42:63]
        )
        
        mission_id = unpack_string(mission_id_bytes)
        mission_type = MISSION_TYPES_INV.get(mission_type_code, 'UNKNOWN')
        
        telemetry['mission'] = {
            'mission_id': mission_id,
            'type': mission_type,
            'progress': round(mission_progress, 1)
        }
    
    return telemetry


# ========================
# TESTES
# ========================

if __name__ == "__main__":
    print("🧪 Testando Protocolo Binário\n")
    print("=" * 70)
    
    # Teste 1: REQUEST_MISSION
    print("\n1️⃣  REQUEST_MISSION")
    print("-" * 70)
    packet = encode_request_mission("R-001", 1, get_timestamp())
    print(f"   Tamanho: {len(packet)} bytes")
    print(f"   Hex: {packet[:32].hex()}...")
    decoded = decode_message(packet)
    print(f"   Decodificado: {decoded}")
    
    # Teste 2: MISSION_ASSIGNMENT
    print("\n2️⃣  MISSION_ASSIGNMENT")
    print("-" * 70)
    mission = {
        'mission_id': 'M-001',
        'type': 'PATROL_AREA',
        'area': {'x1': 100.0, 'y1': 200.0, 'x2': 150.0, 'y2': 250.0},
        'target': {'x': 125.0, 'y': 225.0},
        'duration': 1800,
        'update_interval': 120
    }
    packet = encode_mission_assignment(mission, 1)
    print(f"   Tamanho: {len(packet)} bytes")
    decoded = decode_message(packet)
    print(f"   Missão: {decoded['mission']['mission_id']} ({decoded['mission']['type']})")
    
    # Teste 3: MISSION_UPDATE
    print("\n3️⃣  MISSION_UPDATE")
    print("-" * 70)
    packet = encode_mission_update("R-001", "M-001", 25.5, 2, get_timestamp())
    print(f"   Tamanho: {len(packet)} bytes")
    decoded = decode_message(packet)
    print(f"   Progresso: {decoded['progress']}%")
    
    # Teste 4: MISSION_COMPLETE
    print("\n4️⃣  MISSION_COMPLETE")
    print("-" * 70)
    packet = encode_mission_complete("R-001", "M-001", "SUCCESS", 3, get_timestamp())
    print(f"   Tamanho: {len(packet)} bytes")
    decoded = decode_message(packet)
    print(f"   Resultado: {decoded['result']}")
    
    # Teste 5: ACK
    print("\n5️⃣  ACK")
    print("-" * 70)
    packet = encode_ack(1)
    print(f"   Tamanho: {len(packet)} bytes (só header)")
    decoded = decode_message(packet)
    print(f"   Tipo: {decoded['type']}, Seq: {decoded['seq_num']}")
    
    # Teste 6: NACK
    print("\n6️⃣  NACK")
    print("-" * 70)
    packet = encode_nack(1, "ROVER_BUSY")
    print(f"   Tamanho: {len(packet)} bytes")
    decoded = decode_message(packet)
    print(f"   Razão: {decoded['reason']}")
    
    # Teste 7: Checksum inválido
    print("\n7️⃣  Teste de Checksum Inválido")
    print("-" * 70)
    packet = encode_ack(99)
    corrupted = packet[:-1] + b'\xFF'  # Corromper último byte
    try:
        decode_message(corrupted)
        print("   ❌ Deveria ter falhado!")
    except ValueError as e:
        print(f"   ✅ Erro detectado: {e}")
    
    print("\n" + "=" * 70)
    print("✅ Todos os testes concluídos!\n")
