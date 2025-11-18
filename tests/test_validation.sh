#!/bin/bash
# Teste SUPER simples - apenas validar imports e básico

echo "════════════════════════════════════════════════════════"
echo "  🧪 TESTE SUPER RÁPIDO - Validação Básica"
echo "════════════════════════════════════════════════════════"
echo ""

cd /home/francisco0504/uni/5semestre/CC/Trabalho

# Teste 1: Imports
echo "1️⃣  Testando imports..."
python3 << 'PYEOF'
import sys
sys.path.insert(0, '/home/francisco0504/uni/5semestre/CC/Trabalho/nave-mae')
sys.path.insert(0, '/home/francisco0504/uni/5semestre/CC/Trabalho/rover')

try:
    from utils_binary import *
    print("   ✅ utils_binary OK")
except Exception as e:
    print(f"   ❌ Erro: {e}")
    exit(1)

try:
    from mission_manager import MissionManager
    print("   ✅ MissionManager OK")
except Exception as e:
    print(f"   ❌ Erro: {e}")
    exit(1)

try:
    from rover_sim import RoverSimulator
    print("   ✅ RoverSimulator OK")
except Exception as e:
    print(f"   ❌ Erro: {e}")
    exit(1)
PYEOF

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Erro nos imports!"
    exit 1
fi

# Teste 2: Encoding/Decoding
echo ""
echo "2️⃣  Testando encoding/decoding..."
python3 << 'PYEOF'
import sys
sys.path.insert(0, '/home/francisco0504/uni/5semestre/CC/Trabalho/nave-mae')
from utils_binary import *

# Testar cada tipo
try:
    # REQUEST_MISSION
    p1 = encode_request_mission("R-001", 1, 1234567890)
    m1 = decode_message(p1)
    assert m1['type'] == 'REQUEST_MISSION'
    assert m1['rover_id'] == 'R-001'
    print("   ✅ REQUEST_MISSION OK")
    
    # ACK
    p2 = encode_ack(1)
    m2 = decode_message(p2)
    assert m2['type'] == 'ACK'
    print("   ✅ ACK OK")
    
    # MISSION_UPDATE
    p3 = encode_mission_update("R-001", "M-001", 50.0, 2, 1234567890)
    m3 = decode_message(p3)
    assert m3['type'] == 'MISSION_UPDATE'
    print("   ✅ MISSION_UPDATE OK")
    
    # MISSION_COMPLETE
    p4 = encode_mission_complete("R-001", "M-001", "SUCCESS", 3, 1234567890)
    m4 = decode_message(p4)
    assert m4['type'] == 'MISSION_COMPLETE'
    print("   ✅ MISSION_COMPLETE OK")
    
    # NACK
    p5 = encode_nack(1, "ROVER_BUSY")
    m5 = decode_message(p5)
    assert m5['type'] == 'NACK'
    print("   ✅ NACK OK")
    
    print("   ✅ Todos os tipos funcionam!")
    
except Exception as e:
    print(f"   ❌ Erro: {e}")
    import traceback
    traceback.print_exc()
    exit(1)
PYEOF

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Erro no encoding/decoding!"
    exit 1
fi

# Teste 3: Checksum
echo ""
echo "3️⃣  Testando checksum..."
python3 << 'PYEOF'
import sys
sys.path.insert(0, '/home/francisco0504/uni/5semestre/CC/Trabalho/nave-mae')
from utils_binary import *

try:
    # Criar pacote válido
    packet = encode_request_mission("R-001", 1, 1234567890)
    
    # Deve decodificar sem erro
    msg = decode_message(packet)
    print("   ✅ Checksum válido aceito")
    
    # Corromper pacote
    corrupted = packet[:-1] + b'\xFF'
    
    # Deve rejeitar
    try:
        decode_message(corrupted)
        print("   ❌ ERRO: Checksum inválido não foi rejeitado!")
        exit(1)
    except ValueError as e:
        print("   ✅ Checksum inválido rejeitado")
    
except Exception as e:
    print(f"   ❌ Erro: {e}")
    import traceback
    traceback.print_exc()
    exit(1)
PYEOF

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Erro no checksum!"
    exit 1
fi

# Teste 4: Tamanhos
echo ""
echo "4️⃣  Verificando tamanhos de pacotes..."
python3 << 'PYEOF'
import sys
sys.path.insert(0, '/home/francisco0504/uni/5semestre/CC/Trabalho/nave-mae')
from utils_binary import *

try:
    sizes = {
        "REQUEST_MISSION": 40,
        "ACK": 16,
        "NACK": 17,
        "MISSION_UPDATE": 56,
        "MISSION_COMPLETE": 53
    }
    
    p1 = encode_request_mission("R-001", 1, 1234567890)
    assert len(p1) == sizes["REQUEST_MISSION"], f"REQUEST_MISSION: {len(p1)} != {sizes['REQUEST_MISSION']}"
    
    p2 = encode_ack(1)
    assert len(p2) == sizes["ACK"], f"ACK: {len(p2)} != {sizes['ACK']}"
    
    p3 = encode_nack(1, "ROVER_BUSY")
    assert len(p3) == sizes["NACK"], f"NACK: {len(p3)} != {sizes['NACK']}"
    
    p4 = encode_mission_update("R-001", "M-001", 50.0, 2, 1234567890)
    assert len(p4) == sizes["MISSION_UPDATE"], f"MISSION_UPDATE: {len(p4)} != {sizes['MISSION_UPDATE']}"
    
    p5 = encode_mission_complete("R-001", "M-001", "SUCCESS", 3, 1234567890)
    assert len(p5) == sizes["MISSION_COMPLETE"], f"MISSION_COMPLETE: {len(p5)} != {sizes['MISSION_COMPLETE']}"
    
    print("   ✅ Todos os tamanhos corretos!")
    
except AssertionError as e:
    print(f"   ❌ Tamanho incorreto: {e}")
    exit(1)
except Exception as e:
    print(f"   ❌ Erro: {e}")
    exit(1)
PYEOF

if [ $? -ne 0 ]; then
    echo ""
    echo "❌ Erro nos tamanhos!"
    exit 1
fi

# Sucesso!
echo ""
echo "════════════════════════════════════════════════════════"
echo "  ✅ TODOS OS TESTES PASSARAM!"
echo "════════════════════════════════════════════════════════"
echo ""
echo "📋 Resumo:"
echo "   ✓ Imports funcionam"
echo "   ✓ Encoding/Decoding funciona"
echo "   ✓ Checksum CRC32 funciona"
echo "   ✓ Tamanhos de pacotes corretos"
echo ""
echo "🚀 O protocolo binário está funcional!"
echo ""
echo "📌 Próximo passo: Testar servidor + cliente manualmente"
echo "   Terminal 1: cd nave-mae && python3 ml_Server_binary.py"
echo "   Terminal 2: cd rover && python3 ml_Client_binary.py R-001 127.0.0.1 5000"
echo ""
