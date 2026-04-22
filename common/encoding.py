"""
Protocol Encoding Functions
Trabalho Prático 2 - Comunicações por Computador

Funções para codificar mensagens (Dict → Bytes)
tbm presentes no relatório
"""
import struct
from .constants import MISSION_TYPES, RESULT_STATUS, NACK_REASONS
from .header import pack_header, pack_string, calculate_checksum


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
