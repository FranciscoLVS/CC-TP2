"""
Protocol Header Functions
Trabalho Prático 2 - Comunicações por Computador

Funções para pack/unpack header, checksum e string helpers
tbm presentes no relatório
"""
import struct
import time
import zlib
from .constants import MAGIC_NUMBER, VERSION, HEADER_SIZE, MSG_TYPES, MSG_TYPES_INV


# ========================
# CHECKSUM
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
    - Checksum (4B) - placeholder, será preenchido depois
    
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
# UTILITIES
# ========================

def get_timestamp():
    """Retornar timestamp Unix atual"""
    return int(time.time())
