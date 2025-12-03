"""
Protocol Decoding Functions
Trabalho Prático 2 - Comunicações por Computador

Funções para descodificar mensagens (Bytes → Dict)
"""
import struct
from .constants import (
    HEADER_SIZE, MISSION_TYPES_INV, RESULT_STATUS_INV, NACK_REASONS_INV
)
from .header import unpack_header, unpack_string, calculate_checksum
from .telemetry import decode_telemetry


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
