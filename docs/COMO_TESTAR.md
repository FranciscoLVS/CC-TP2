# 🧪 Guia Completo de Testes - Protocolo Binário

**Como testar se está tudo a funcionar corretamente**

---

## 📋 Checklist de Testes

- [ ] **Teste 1:** Validar utils_binary.py (encoding/decoding)
- [ ] **Teste 2:** Validar checksums CRC32
- [ ] **Teste 3:** Servidor + Cliente em localhost
- [ ] **Teste 4:** Ciclo completo de missão
- [ ] **Teste 5:** Mecanismos de fiabilidade (timeout, retransmissão)
- [ ] **Teste 6:** Verificar compatibilidade com código existente

---

## ✅ TESTE 1: Validar utils_binary.py

**O que testa:** Encoding/decoding de todos os tipos de mensagem + checksum

### Comando:
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/nave-mae
python3 utils_binary.py
```

### ✅ Saída esperada:
```
🧪 Testando Protocolo Binário

======================================================================

1️⃣  REQUEST_MISSION
----------------------------------------------------------------------
   Tamanho: 40 bytes
   Hex: cc0201010000000100180000...
   Decodificado: {'type': 'REQUEST_MISSION', 'rover_id': 'R-001', ...}

2️⃣  MISSION_ASSIGNMENT
----------------------------------------------------------------------
   Tamanho: 144 bytes
   Missão: M-001 (PATROL_AREA)

3️⃣  MISSION_UPDATE
----------------------------------------------------------------------
   Tamanho: 56 bytes
   Progresso: 25.5%

4️⃣  MISSION_COMPLETE
----------------------------------------------------------------------
   Tamanho: 53 bytes
   Resultado: SUCCESS

5️⃣  ACK
----------------------------------------------------------------------
   Tamanho: 16 bytes (só header)
   Tipo: ACK, Seq: 1

6️⃣  NACK
----------------------------------------------------------------------
   Tamanho: 17 bytes
   Razão: ROVER_BUSY

7️⃣  Teste de Checksum Inválido
----------------------------------------------------------------------
   ✅ Erro detectado: Checksum inválido: 0x... != 0x...

======================================================================
✅ Todos os testes concluídos!
```

### ❌ Se falhar:
- Verificar se `utils_binary.py` existe
- Verificar imports (struct, zlib, json, time)

---

## ✅ TESTE 2: Validar Checksums CRC32

**O que testa:** Integridade dos dados com checksum

### Script de teste:
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho
python3 -c "
from nave_mae.utils_binary import *

# Criar pacote
packet = encode_request_mission('R-001', 1, 1234567890)
print(f'✓ Pacote criado: {len(packet)} bytes')

# Decodificar
msg = decode_message(packet)
print(f'✓ Decodificado: {msg[\"type\"]}')

# Corromper pacote
corrupted = packet[:-1] + b'\xFF'
try:
    decode_message(corrupted)
    print('❌ ERRO: Deveria rejeitar checksum inválido!')
except ValueError as e:
    print(f'✓ Checksum inválido detectado: {e}')

print('\n✅ Teste de checksum PASSOU!')
"
```

### ✅ Saída esperada:
```
✓ Pacote criado: 40 bytes
✓ Decodificado: REQUEST_MISSION
✓ Checksum inválido detectado: Checksum inválido: 0x... != 0x...

✅ Teste de checksum PASSOU!
```

---

## ✅ TESTE 3: Servidor + Cliente (Manual)

**O que testa:** Comunicação UDP básica entre servidor e cliente

### Passo 1: Abrir 2 terminais lado a lado

### Terminal 1 - SERVIDOR:
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/nave-mae
python3 ml_Server_binary.py
```

### ✅ Saída esperada do servidor:
```
[MissionManager] Inicializado
[MissionManager] Gerando 10 missões iniciais...
[MissionManager] ✓ Criada: M-001 (PATROL_AREA)
[MissionManager] ✓ Criada: M-002 (CAPTURE_IMAGE)
...
[ML Server] ✓ Iniciado em 0.0.0.0:5000
[ML Server] ✓ Mission Manager ativo
[ML Server] ✓ Protocolo BINÁRIO ativo (CRC32)

======================================================================
🚀 MISSIONLINK SERVER ATIVO (PROTOCOLO BINÁRIO)
======================================================================
Porta UDP: 5000
Missões na fila: 10
Auto-generate: True
Encoding: BINÁRIO (struct + CRC32)
======================================================================

[ML Server] 👂 A aguardar mensagens...
```

### Terminal 2 - CLIENTE:
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/rover
python3 ml_Client_binary.py R-001 127.0.0.1 5000
```

> **📝 NOTA - Testes no CORE:**  
> Para testar na topologia CORE, substitui `127.0.0.1` pelo IP da Mother-ship: `10.0.10.20`
> ```bash
> # Exemplo para CORE:
> python3 ml_Client_binary.py R-001 10.0.10.20 5000
> ```

### ✅ Saída esperada do cliente:
```
[R-001] Simulador inicializado
[R-001] Cliente ML iniciado (BINÁRIO)
[R-001] Nave-Mãe: 127.0.0.1:5000

======================================================================
🤖 ROVER R-001 ATIVO (PROTOCOLO BINÁRIO)
======================================================================

[R-001] Status: IDLE - ✅ Pode pedir missão

[R-001] 📤 Pedindo nova missão (status=IDLE)...
[R-001] → Nave-Mãe | REQUEST_MISSION | seq=1
[R-001] ← Nave-Mãe | MISSION_ASSIGNMENT | seq=1
[R-001] 🚀 Missão iniciada: M-001 (PATROL_AREA)
[R-001] → Nave-Mãe | ACK | seq=1

[R-001] Status: IN_MISSION
[R-001] Progresso: 5.0% | Bateria: 99.8%

... (updates periódicos) ...

[R-001] ✅ Missão M-001 COMPLETA!
[R-001] → Nave-Mãe | MISSION_COMPLETE | seq=X
[R-001] ← Nave-Mãe | ACK | seq=X

[R-001] Status: IDLE - ✅ Pode pedir missão
```

### ✅ O que verificar:
1. ✓ Servidor inicia sem erros
2. ✓ Cliente conecta e pede missão
3. ✓ Servidor atribui missão
4. ✓ Cliente confirma com ACK
5. ✓ Updates periódicos funcionam
6. ✓ Missão completa e volta a IDLE

### ⏹️ Para parar:
- **CTRL+C** em ambos os terminais

---

## ✅ TESTE 4: Ciclo Completo (Automatizado)

**O que testa:** Ciclo completo REQUEST → ASSIGNMENT → UPDATEs → COMPLETE

### Script automatizado:
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho
./tests/test_binary_full_cycle.sh
```

### Se o script não existir, cria:
```bash
cat > tests/test_binary_full_cycle.sh << 'EOF'
#!/bin/bash
echo "🧪 Teste de Ciclo Completo - Protocolo Binário"
echo "=============================================="

BASE_DIR="/home/francisco0504/uni/5semestre/CC/Trabalho"
cd "$BASE_DIR"

# Limpar processos anteriores
pkill -f "ml_Server_binary.py" 2>/dev/null
sleep 1

# Iniciar servidor
echo "1️⃣  Iniciando servidor..."
cd nave-mae
python3 ml_Server_binary.py > /tmp/server_test.log 2>&1 &
SERVER_PID=$!
sleep 3

# Verificar se servidor iniciou
if ! ps -p $SERVER_PID > /dev/null; then
    echo "❌ Servidor não iniciou!"
    cat /tmp/server_test.log
    exit 1
fi
echo "✓ Servidor rodando (PID: $SERVER_PID)"

# Iniciar cliente (1 ciclo rápido)
echo ""
echo "2️⃣  Iniciando cliente..."
cd "$BASE_DIR/rover"
timeout 90s python3 ml_Client_binary.py R-001 127.0.0.1 5000 &
CLIENT_PID=$!

# Aguardar teste
echo "⏳ Aguardando 90 segundos..."
sleep 90

# Verificar resultados
echo ""
echo "3️⃣  Verificando resultados..."

# Parar processos
kill $SERVER_PID 2>/dev/null
kill $CLIENT_PID 2>/dev/null

# Analisar log do servidor
if grep -q "MISSION_COMPLETE" /tmp/server_test.log; then
    echo "✅ Missão completada com sucesso!"
else
    echo "⚠️  Missão não foi completada"
fi

if grep -q "ROVER_BUSY" /tmp/server_test.log; then
    echo "❌ ERRO: ROVER_BUSY detectado"
else
    echo "✓ Sem erros ROVER_BUSY"
fi

echo ""
echo "📄 Log completo em: /tmp/server_test.log"
echo ""
echo "✅ Teste concluído!"
EOF

chmod +x tests/test_binary_full_cycle.sh
```

### Executar:
```bash
./tests/test_binary_full_cycle.sh
```

### ✅ Saída esperada:
```
🧪 Teste de Ciclo Completo - Protocolo Binário
==============================================
1️⃣  Iniciando servidor...
✓ Servidor rodando (PID: 12345)

2️⃣  Iniciando cliente...
⏳ Aguardando 90 segundos...

3️⃣  Verificando resultados...
✅ Missão completada com sucesso!
✓ Sem erros ROVER_BUSY

📄 Log completo em: /tmp/server_test.log

✅ Teste concluído!
```

---

## ✅ TESTE 5: Mecanismos de Fiabilidade

**O que testa:** Timeout, retransmissão, deteção de duplicados

### Teste de Timeout (parar servidor):

**Terminal 1:**
```bash
# NÃO iniciar servidor (para forçar timeout)
```

**Terminal 2:**
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/rover
timeout 20s python3 ml_Client_binary.py R-001 127.0.0.1 5000
```

### ✅ Saída esperada (retransmissões):
```
[R-001] → Nave-Mãe | REQUEST_MISSION | seq=1 | tentativa=1
[R-001] ⏱️ Timeout (3.0s)
[R-001] ⚠️ Sem resposta, retransmitindo...
[R-001] → Nave-Mãe | REQUEST_MISSION | seq=1 | tentativa=2
[R-001] ⏱️ Timeout (3.0s)
[R-001] ⚠️ Sem resposta, retransmitindo...
[R-001] → Nave-Mãe | REQUEST_MISSION | seq=1 | tentativa=3
[R-001] ⏱️ Timeout (3.0s)
[R-001] ⚠️ Sem resposta, retransmitindo...
[R-001] → Nave-Mãe | REQUEST_MISSION | seq=1 | tentativa=4
[R-001] ⏱️ Timeout (3.0s)
[R-001] ⚠️ Sem resposta, retransmitindo...
[R-001] → Nave-Mãe | REQUEST_MISSION | seq=1 | tentativa=5
[R-001] ⏱️ Timeout (3.0s)
[R-001] ❌ Falha após 5 tentativas
```

### ✅ Verificações:
- ✓ Cliente tenta 5 vezes (MAX_RETRIES)
- ✓ Espera 3 segundos entre tentativas (TIMEOUT)
- ✓ Desiste após 5 falhas

---

## ✅ TESTE 6: Comparação JSON vs Binário

**O que testa:** Verificar se ambas as implementações funcionam

### Teste JSON (antigo):
```bash
# Terminal 1
cd nave-mae
python3 ml_Server.py

# Terminal 2
cd rover
python3 ml_Client.py R-001 127.0.0.1 5000
```

### Teste Binário (novo):
```bash
# Terminal 1
cd nave-mae
python3 ml_Server_binary.py

# Terminal 2
cd rover
python3 ml_Client_binary.py R-001 127.0.0.1 5000
```

### ✅ Ambos devem funcionar igualmente!

---

## 🔍 Debug e Troubleshooting

### Ver logs do servidor:
```bash
tail -f /tmp/server_test.log
```

### Ver pacotes em hexadecimal:
```python
# Adicionar no cliente ou servidor
print(f"Pacote HEX: {packet.hex()}")
```

### Verificar porta 5000 ocupada:
```bash
lsof -i :5000
# Se ocupada:
pkill -f ml_Server
```

### Verificar processos rodando:
```bash
ps aux | grep ml_
```

### Matar todos os processos:
```bash
pkill -f ml_Server
pkill -f ml_Client
```

---

## 📊 Checklist Final

Antes de considerar testado:

- [ ] ✅ `utils_binary.py` passa todos os testes
- [ ] ✅ Servidor inicia sem erros
- [ ] ✅ Cliente conecta e pede missão
- [ ] ✅ MISSION_ASSIGNMENT recebida
- [ ] ✅ ACK enviado corretamente
- [ ] ✅ Updates periódicos funcionam
- [ ] ✅ MISSION_COMPLETE enviado
- [ ] ✅ Rover volta a IDLE
- [ ] ✅ Pode pedir nova missão
- [ ] ✅ Timeout e retransmissão funcionam
- [ ] ✅ Checksum detecta corrupção
- [ ] ✅ Sem crashes ou exceptions

---

## 🎯 Teste Rápido (2 minutos)

Se tiveres pouco tempo:

```bash
# 1. Testar utils
cd /home/francisco0504/uni/5semestre/CC/Trabalho/nave-mae
python3 utils_binary.py

# 2. Iniciar servidor (terminal 1)
python3 ml_Server_binary.py &
sleep 3

# 3. Testar cliente (terminal 2)
cd ../rover
timeout 30s python3 ml_Client_binary.py R-001 127.0.0.1 5000

# 4. Limpar
pkill -f ml_Server
```

### ✅ Se vires:
- "REQUEST_MISSION" → "MISSION_ASSIGNMENT" → "ACK" → "UPDATE"
- **Está a funcionar!** ✅

---

## 📞 Preciso de Ajuda?

### Problemas comuns:

**1. "AttributeError: 'MissionManager' object has no attribute 'get_queue_size'"**
- ✅ **JÁ CORRIGIDO!** Usa `len(self.mission_manager.mission_queue)`

**2. "Timeout" constante**
- Verificar se servidor está rodando: `ps aux | grep ml_Server`
- Verificar firewall/porta 5000

**3. "Checksum inválido"**
- Normal se houver perda de pacotes na rede
- Deve retransmitir automaticamente

**4. "ROVER_BUSY"**
- Rover já tem missão ativa
- Comportamento de proteção (correto!)

---

**Última Atualização:** 18 de Novembro de 2025  
**Status:** ✅ Guia de testes completo
