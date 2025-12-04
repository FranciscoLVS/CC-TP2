# 🧪 TESTE DEBUG: Identificar Bug ROVER_BUSY

**Data:** 2025-12-04  
**Objetivo:** Descobrir se problema é corrupção de pacotes ou bug no código

---

## 🎯 O QUE FOI ADICIONADO

### **1. Logs de Checksum Detalhados**
- **Arquivo:** `common/decoding.py` (linhas 43-51)
- **Comportamento:** Se checksum falhar, imprime:
  ```
  [DECODE] ❌ CHECKSUM INVÁLIDO!
  [DECODE]    Recebido:  0x12345678
  [DECODE]    Calculado: 0xABCDEF00
  [DECODE]    msg_type:  MISSION_UPDATE (0x03)
  [DECODE]    seq_num:   9
  [DECODE]    Data (primeiros 32 bytes): cc014d010000000900...
  ```

### **2. Logs de msg_type RAW**
- **Arquivo:** `nave-mae/ml_Server_binary.py` (linhas 307-311)
- **Comportamento:** Antes de processar REQUEST ou UPDATE, mostra:
  ```
  [ML Server] 🔍 DEBUG | type=MISSION_UPDATE (0x03) | seq=9 | rover=R-001
  ```

### **3. Campo _msg_type_code em Todas as Mensagens**
- **Arquivo:** `common/decoding.py` (funções decode)
- **Comportamento:** Adiciona campo `_msg_type_code` com valor raw do byte

---

## 🔬 COMO TESTAR

### **Passo 1: Rodar Sistema no CORE**
```bash
# Nave-mãe
python3 nave-mae/start_all_servers.py

# Rover (outro terminal)
python3 rover/ml_Client_binary.py R-001 10.0.10.20 5000 6000
```

### **Passo 2: Observar Logs**

#### **Cenário A: Checksum Funciona Corretamente**
- ✅ **NÃO** aparece mensagem `[DECODE] ❌ CHECKSUM INVÁLIDO!`
- ✅ **Conclusão:** Pacotes corrompidos estão sendo REJEITADOS
- ⚠️ **Problema está em outro lugar** (cache, duplicados, etc.)

#### **Cenário B: Checksum Nunca Detecta Corrupção**
- ❌ **NUNCA** aparece `[DECODE] ❌ CHECKSUM INVÁLIDO!`
- ❌ Mas servidor interpreta UPDATE como REQUEST
- ❌ **Conclusão:** Checksum não está funcionando OU corrupção não está acontecendo

#### **Cenário C: Checksum Detecta Alguns Erros**
- ⚠️ Aparece **ocasionalmente** `[DECODE] ❌ CHECKSUM INVÁLIDO!`
- ⚠️ Mas ainda há confusão UPDATE ↔ REQUEST
- ⚠️ **Conclusão:** Checksum funciona PARCIALMENTE

---

## 📊 O QUE PROCURAR

### **1. Confusão de msg_type**
```
[R-001] Nave-Mãe | MISSION_UPDATE | seq=9
[ML Server] 🔍 DEBUG | type=MISSION_UPDATE (0x03) | seq=9 | rover=R-001  ← ✅ CORRETO
[ML Server] ← 10.0.2.20:34974 | MISSION_UPDATE | seq=9

OU

[R-001] Nave-Mãe | MISSION_UPDATE | seq=9
[ML Server] 🔍 DEBUG | type=REQUEST_MISSION (0x01) | seq=9 | rover=R-001  ← ❌ ERRADO!
[ML Server] ← 10.0.2.20:34974 | REQUEST_MISSION | seq=9
```

### **2. Checksum Falhando**
```
[R-001] Nave-Mãe | MISSION_UPDATE | seq=9
[DECODE] ❌ CHECKSUM INVÁLIDO!
[DECODE]    msg_type:  REQUEST_MISSION (0x01)  ← Mudou de 0x03 para 0x01
[ML Server] ❌ Erro ao descodificar: Checksum inválido
```

---

## 🎯 INTERPRETAÇÃO DOS RESULTADOS

| Observação | Significado | Próximos Passos |
|------------|-------------|-----------------|
| Checksum NUNCA falha + msg_type CORRETO | **Bug no MissionManager** (is_rover_busy retorna True errado) | Investigar `mission_manager.py` |
| Checksum NUNCA falha + msg_type ERRADO | **Bug no encode/decode** (rover envia UPDATE mas codifica como REQUEST) | Verificar `encoding.py` no rover |
| Checksum DETECTA corrupção | **Packet loss está corrompendo** (sistema funciona corretamente!) | Ajustar timeouts/retries |
| msg_type muda de 0x03 → 0x01 | **Bit flip** (1 bit corrompido: `0000 0011` → `0000 0001`) | CRC32 pode não detectar single-bit flip? 🤔 |

---

## 🔧 AÇÕES BASEADAS NOS RESULTADOS

### **Se Checksum Funciona:**
1. Remover verificação de duplicado em MISSION_UPDATE
2. Tornar UPDATE idempotente (pode processar múltiplas vezes)
3. Aumentar ML_MAX_RETRIES para 10

### **Se Checksum Não Funciona:**
1. Verificar implementação do CRC32 (`zlib.crc32`)
2. Confirmar que checksum inclui header + payload
3. Testar com payload vazio (só header)

### **Se Bug no MissionManager:**
1. Adicionar log em `is_rover_busy()`
2. Verificar se rover é marcado IDLE após COMPLETE
3. Limpar estado de rover no servidor

---

## 📝 COMANDOS ÚTEIS

### **Ver Logs Apenas de DEBUG:**
```bash
# Nave-mãe
python3 nave-mae/start_all_servers.py 2>&1 | grep "🔍 DEBUG"

# Checksum
python3 nave-mae/start_all_servers.py 2>&1 | grep "CHECKSUM"
```

### **Capturar Pacotes (tcpdump):**
```bash
# No CORE (nó nave-mãe)
tcpdump -i eth0 -n port 5000 -X -s 0 > /tmp/packets.txt
```

### **Analisar Hex:**
```python
# Se vir: Data (primeiros 32 bytes): cc014d010000000900...
data = bytes.fromhex("cc014d010000000900...")
print(f"Magic: 0x{int.from_bytes(data[0:2], 'big'):04X}")  # 0xCC01
print(f"Version: {data[2]}")  # 0x4D = 77
print(f"msg_type: 0x{data[3]:02X}")  # 0x01 = REQUEST ou 0x03 = UPDATE?
print(f"seq_num: {int.from_bytes(data[4:8], 'big')}")
```

---

## ✅ CRITÉRIOS DE SUCESSO

### **Teste PASSA se:**
- ✅ Log mostra: `type=MISSION_UPDATE (0x03)` quando rover envia UPDATE
- ✅ Servidor processa UPDATE corretamente (não responde ROVER_BUSY)
- ✅ Checksum detecta pacotes corrompidos (se houver)

### **Teste FALHA se:**
- ❌ Log mostra: `type=REQUEST_MISSION (0x01)` quando rover envia UPDATE
- ❌ Servidor responde NACK ROVER_BUSY para UPDATE
- ❌ Checksum NUNCA detecta erros (mesmo com 50% packet loss)

---

## 🚀 PRONTO PARA TESTAR

Execute o sistema no CORE e observe:
1. **Procure** `🔍 DEBUG` nos logs
2. **Confirme** se msg_type está correto (0x01 vs 0x03)
3. **Veja** se checksum detecta corrupção
4. **Reporte** resultados para análise

**Se precisar reverter mudanças:**
```bash
git diff common/decoding.py
git checkout common/decoding.py  # Remove debug logs
```

