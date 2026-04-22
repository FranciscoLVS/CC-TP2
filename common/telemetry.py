"""
Telemetry Protocol Functions
Trabalho Prático 2 - Comunicações por Computador

Funções específicas para codificar/descodificar telemetria
tbm presentes no relatório
"""
import struct
from .constants import (
    HEADER_SIZE, MISSION_TYPES, MISSION_TYPES_INV, STATUS_CODES, STATUS_CODES_INV
)
from .header import pack_header, pack_string, unpack_string, calculate_checksum


def encode_telemetry(rover_id, timestamp, battery, position_x, position_y, 
                     status, velocity, temperature, mission_id=None, 
                     mission_type=None, mission_progress=None, seq_num=0):
    """
    Codificar mensagem TELEMETRY (binário)
    
    Estrutura do Payload:
      - Rover ID (16 bytes): string fixed
      - Timestamp (4 bytes): uint32
      - Battery (4 bytes): float
      - Position X (4 bytes): float
      - Position Y (4 bytes): float
      - Status (1 byte): código do status
      - Velocity (4 bytes): float
      - Temperature (4 bytes): float
      - Has Mission (1 byte): 0x00=No, 0x01=Yes
      - Mission ID (16 bytes): string (se has_mission=1)
      - Mission Type (1 byte): código (se has_mission=1)
      - Mission Progress (4 bytes): float (se has_mission=1)
    
    Payload total: 42 bytes (sem missão) ou 63 bytes (com missão)
    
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
    status_code = STATUS_CODES.get(status, 0x01)
    
    # Determinar se tem missão
    has_mission = 0x01 if (mission_id and mission_type) else 0x00
    
    # Payload base (42 bytes)
    payload = struct.pack(
        '>16sIfffBffB',
        pack_string(rover_id, 16),
        timestamp,
        battery,
        position_x,
        position_y,
        status_code,
        velocity,
        temperature,
        has_mission
    )
    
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
    
    # Calcular checksum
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
    
    # Desempacotar payload base (42 bytes)
    (
        rover_id_bytes, timestamp, battery, pos_x, pos_y,
        status_code, velocity, temperature, has_mission
    ) = struct.unpack('>16sIfffBffB', payload[:42])
    
    rover_id = unpack_string(rover_id_bytes)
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
