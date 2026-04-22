"""
Protocol Constants
Trabalho Prático 2 - Comunicações por Computador

Constantes do protocolo binário (magic numbers, tipos de mensagens, etc.)
tbm presentes no relatório
"""

# ========================
# PROTOCOLO BASE
# ========================

MAGIC_NUMBER = 0xCC02  # Identificador do protocolo
VERSION = 0x01         # Versão atual
MAX_PAYLOAD_SIZE = 1456  # bytes (1472 MTU - 16 header)
HEADER_SIZE = 16       # bytes


# ========================
# TIPOS DE MENSAGENS
# ========================

# Tipos de mensagens (1 byte)
MSG_TYPES = {
    'REQUEST_MISSION': 0x01,
    'MISSION_ASSIGNMENT': 0x02,
    'MISSION_UPDATE': 0x03,
    'MISSION_COMPLETE': 0x04,
    'ACK': 0x05,
    'NACK': 0x06,
    'TELEMETRY': 0x07  # TelemetryStream
}

# Mapeamento inverso
MSG_TYPES_INV = {v: k for k, v in MSG_TYPES.items()}


# ========================
# TIPOS DE MISSÃO
# ========================

# Tipos de missão (1 byte)
MISSION_TYPES = {
    'CAPTURE_IMAGE': 0x01,
    'COLLECT_SAMPLE': 0x02,
    'SCIENTIFIC_ANALYSIS': 0x03,
    'PATROL_AREA': 0x04,
    'MEASURE_RADIATION': 0x05
}

MISSION_TYPES_INV = {v: k for k, v in MISSION_TYPES.items()}


# ========================
# STATUS E RESULTADOS
# ========================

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
    'NO_MISSIONS': 0x05,
    'INSUFFICIENT_BATTERY': 0x06
}

NACK_REASONS_INV = {v: k for k, v in NACK_REASONS.items()}

# Status do rover (para telemetria)
STATUS_CODES = {
    'IDLE': 0x01,
    'WAITING_MISSION': 0x02,
    'IN_MISSION': 0x03,
    'CHARGING': 0x04,
    'ERROR': 0x05
}

STATUS_CODES_INV = {v: k for k, v in STATUS_CODES.items()}


# ========================
# TIMEOUTS
# ========================

# Timeout para considerar rover inativo (segundos)
ROVER_TIMEOUT = 30  # 30 segundos sem mensagens = offline
