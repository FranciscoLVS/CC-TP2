"""
Funções auxiliares partilhadas - Nave-Mãe
Trabalho Prático 2 - Comunicações por Computador
"""
import hashlib
import json
import time


def calculate_checksum(message_dict):
    """
    Calcula checksum SHA256 simplificado (primeiros 8 chars)
    
    Args:
        message_dict: Dicionário da mensagem (sem campo 'checksum')
    
    Returns:
        String hexadecimal do checksum
    """
    # Remover checksum se existir
    msg_copy = {k: v for k, v in message_dict.items() if k != 'checksum'}
    
    # Serializar JSON de forma determinística
    json_str = json.dumps(msg_copy, sort_keys=True, separators=(',', ':'))
    
    # Calcular hash SHA256
    hash_obj = hashlib.sha256(json_str.encode('utf-8'))
    
    # Retornar primeiros 8 caracteres hex
    return hash_obj.hexdigest()[:8]


def verify_checksum(message_dict):
    """
    Verificar se checksum está correto
    
    Args:
        message_dict: Dicionário com campo 'checksum'
    
    Returns:
        True se válido, False caso contrário
    """
    if 'checksum' not in message_dict:
        return False
    
    received_checksum = message_dict['checksum']
    calculated = calculate_checksum(message_dict)
    
    return received_checksum == calculated


def create_message(msg_type, **kwargs):
    """
    Criar mensagem com checksum automático
    
    Args:
        msg_type: Tipo da mensagem (REQUEST_MISSION, etc)
        **kwargs: Campos adicionais
    
    Returns:
        Dicionário da mensagem com checksum
    """
    message = {"type": msg_type}
    message.update(kwargs)
    message["checksum"] = calculate_checksum(message)
    
    return message


def get_timestamp():
    """Retornar timestamp Unix atual"""
    return int(time.time())


# Testes
if __name__ == "__main__":
    print("🧪 Testando funções auxiliares...\n")
    
    # Teste 1: Criar mensagem
    msg = create_message(
        "REQUEST_MISSION",
        rover_id="R-001",
        seq_num=1,
        timestamp=get_timestamp()
    )
    print(f"✅ Mensagem criada:")
    print(f"   {json.dumps(msg, indent=2)}")
    
    # Teste 2: Verificar checksum
    is_valid = verify_checksum(msg)
    print(f"\n✅ Checksum válido: {is_valid}")
    
    # Teste 3: Checksum inválido
    msg_corrupted = msg.copy()
    msg_corrupted["rover_id"] = "R-999"  # Alterar dado
    is_valid_corrupted = verify_checksum(msg_corrupted)
    print(f"❌ Checksum inválido (esperado): {not is_valid_corrupted}")
    
    print("\n✅ Testes concluídos!")
