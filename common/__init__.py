"""
Common Protocol Module
Trabalho Prático 2 - Comunicações por Computador

Módulo centralizado para protocolo binário (MissionLink + TelemetryStream)
"""

# Import main components for easy access
from .constants import *
from .header import *
from .encoding import *
from .decoding import *
from .telemetry import *

__all__ = [
    # Constants
    'MAGIC_NUMBER', 'VERSION', 'HEADER_SIZE', 'MAX_PAYLOAD_SIZE',
    'MSG_TYPES', 'MSG_TYPES_INV',
    'MISSION_TYPES', 'MISSION_TYPES_INV',
    'RESULT_STATUS', 'RESULT_STATUS_INV',
    'NACK_REASONS', 'NACK_REASONS_INV',
    
    # Header functions
    'pack_header', 'unpack_header', 'calculate_checksum',
    'pack_string', 'unpack_string',
    
    # Encoding functions
    'encode_request_mission', 'encode_mission_assignment',
    'encode_mission_update', 'encode_mission_complete',
    'encode_ack', 'encode_nack',
    
    # Decoding functions
    'decode_message',
    
    # Telemetry functions
    'encode_telemetry', 'decode_telemetry',
    
    # Utilities
    'get_timestamp'
]
