# 🚨 DIAGNÓSTICO FINAL: Bugs Críticos Identificados

**Data:** 2025-12-04  
**Status:** 4 BUGS CRÍTICOS CONFIRMADOS

---

## 🔥 BUG #1: Cache com Chave Incorreta (CRÍTICO)

### **Problema:**
```python
# ml_Server_binary.py
self.response_cache[(rover_id, seq_num)] = packet
```

**Chave do cache:** `(rover_id, seq_num)`  
**Falta:** `msg_type` na chave!

### **Consequência:**
```
REQUEST seq=5  → cache[(R-001, 5)] = MISSION_ASSIGNMENT
UPDATE  seq=5  → cache[(R-001, 5)] = ACK  ← SOBRESCREVE!
REQUEST seq=5 (retransmitido) → pega ACK em vez de ASSIGNMENT!
```

Quando rover reutiliza `seq_num`, cache retorna resposta ERRADA!

### **Solução:**
```python
# CORRETO:
self.response_cache[(rover_id, seq_num, msg_type)] = packet
```

---

## 🔥 BUG #2: seq_num do Servidor vs Rover (CRÍTICO)

### **Problema no Código:**
```python
# ml_Server_binary.py - handle_request_mission()
packet = encode_mission_assignment(mission, self._next_seq_num())  # ❌ ERRADO!
```

**Usa `self._next_seq_num()`** (seq do servidor) em vez de **`seq_num` do REQUEST do rover**!

### **Evidência nos Logs:**
```
ROVER:
[R-001] » REQUEST_MISSION | seq=5 tentativa=1
[R-001] » MISSION_ASSIGNMENT | seq=2  ← ❌ seq=2 em vez de seq=5!
```

### **Solução:**
```python
# CORRETO:
packet = encode_mission_assignment(mission, seq_num)  # seq do REQUEST do rover
```

---

## 🔥 BUG #3: MISSION_ASSIGNMENT Não Enviado (seq=9)

### **Evidência nos Logs:**
```
[ML Server] REQUEST_MISSION de R-001
[MissionManager] ✓ Missão M-004 atribuída (fila: 9)
[ML Server] / M-004 atribuído a R-001
[ML Server] < 10.0.2.20:54014 | ACK | seq=3  ← ❌ ENVIOU ACK seq=3!
```

Servidor atribuiu M-004 mas **NUNCA ENVIOU `MISSION_ASSIGNMENT`!** Enviou **ACK seq=3** (atrasado).

### **Causa:**
Pacote ACK seq=3 (de mensagem antiga) chegou AGORA e foi processado DEPOIS do REQUEST seq=9.

**Ordem real:**
1. Rover envia REQUEST seq=9
2. Servidor processa REQUEST seq=9
3. Servidor atribui M-004
4. **Pacote ACK seq=3 (atrasado) chega**
5. Servidor tenta enviar MISSION_ASSIGNMENT mas **buffer já tem ACK seq=3 pendente**
6. **ACK seq=3 é enviado em vez de MISSION_ASSIGNMENT!**

### **Solução:**
Servidor deve **garantir que MISSION_ASSIGNMENT é enviado imediatamente** após atribuir missão, **antes de processar qualquer outro pacote**.

---

## 🔥 BUG #4: msg_type Incorreto nos Logs (0x02 vs 0x03)

### **Evidência:**
```
[ML Server] 💡 DEBUG | type=MISSION_UPDATE (0x02) | seq=2 | rover=R-001
```

**ERRADO!** `MISSION_UPDATE` deveria ser `0x03`, não `0x02`!

### **Constantes Corretas:**
```python
MSG_TYPES = {
    'REQUEST_MISSION': 0x01,
    'MISSION_ASSIGNMENT': 0x02,
    'MISSION_UPDATE': 0x03,     ← 0x03!
    'MISSION_COMPLETE': 0x04,
    'ACK': 0x05,
    'NACK': 0x06,
    'TELEMETRY': 0x07
}
```

### **Possíveis Causas:**
1. **Rover tem versão diferente de `constants.py`** (improvável, mas possível)
2. **Decode está retornando `msg_type_code` errado** do header
3. **Pacote está corrompido mas checksum não detecta** (CRC32 falhou)

### **Como Confirmar:**
```python
# Adicionar em decode_message():
print(f"[DECODE] Raw header bytes: {data[:16].hex()}")
print(f"[DECODE] Byte 3 (msg_type): 0x{data[3]:02X}")
```

Se byte 3 for `0x02` quando deveria ser `0x03`, **pacote está corrompido e CRC32 não detectou!**

---

## 🐛 BUG #5: Telemetry Incompleta (NÃO CRÍTICO)

### **Problema:**
Telemetria mostra apenas `Battery` e `Pos`, **falta:**
- `mission_id`
- `mission_type`
- `mission_target` (coordenadas do alvo)
- `mission_duration`
- `mission_progress`

### **Evidência:**
```
[TS] ⌚ R-001 | IN_MISSION | Battery: 100.0% | Pos: (0.0, 0.0)
```

**Falta:**
```
[TS] ⌚ R-001 | IN_MISSION | Mission: M-001 (CAPTURE_IMAGE) | Target: (302.0, 927.8) | Progress: 36% | Battery: 100.0% | Pos: (0.0, 0.0)
```

### **Solução:**
Verificar `telemetry_server_binary.py` e `telemetry_client_binary.py` - garantir que todos os campos estão sendo enviados/recebidos.

---

## 🛠️ PRIORIDADES DE CORREÇÃO

### **P0 - URGENTE (Sistema Quebrado):**
1. ✅ **BUG #1:** Adicionar `msg_type` à chave do cache
2. ✅ **BUG #2:** Usar `seq_num` do rover na resposta MISSION_ASSIGNMENT
3. ✅ **BUG #3:** Garantir que MISSION_ASSIGNMENT é enviado imediatamente

### **P1 - IMPORTANTE (Debug):**
4. ✅ **BUG #4:** Adicionar hex dump para confirmar msg_type no pacote raw

### **P2 - MELHORIAS (Funcionalidade):**
5. ⚠️ **BUG #5:** Adicionar campos faltando na telemetria

---

## 📝 CORREÇÕES APLICAR

### **Correção #1: Cache com msg_type**
```python
# nave-mae/ml_Server_binary.py

# ANTES:
self.response_cache[(rover_id, seq_num)] = packet

# DEPOIS:
self.response_cache[(rover_id, msg_type, seq_num)] = packet

# E ao buscar:
cached_response = self.response_cache.get((rover_id, msg_type, seq_num))
```

### **Correção #2: seq_num nas Respostas**
```python
# nave-mae/ml_Server_binary.py - handle_request_mission()

# ANTES:
packet = encode_mission_assignment(mission, self._next_seq_num())

# DEPOIS:
packet = encode_mission_assignment(mission, seq_num)  # seq do REQUEST
```

### **Correção #3: Flush Buffer Antes de Enviar**
```python
# nave-mae/ml_Server_binary.py - handle_request_mission()

def handle_request_mission(self, message, addr):
    # ... processar missão ...
    
    # GARANTIR envio imediato
    packet = encode_mission_assignment(mission, seq_num)
    self.socket.sendto(packet, addr)  # Enviar AGORA
    
    # DEPOIS cachear
    self.response_cache[(rover_id, 'REQUEST_MISSION', seq_num)] = packet
    self._mark_as_received(rover_id, seq_num)
```

### **Correção #4: Debug Hex Dump**
```python
# common/decoding.py

def decode_message(data):
    # Logo no início:
    print(f"[DECODE] 📦 Raw packet (first 32 bytes): {data[:32].hex()}")
    print(f"[DECODE] 📦 Byte 3 (msg_type): 0x{data[3]:02X}")
    
    # ... resto do código ...
```

---

## ✅ COMO TESTAR APÓS CORREÇÕES

### **Teste 1: Cache Funciona Corretamente**
```
Rover envia REQUEST seq=5
→ Servidor responde MISSION_ASSIGNMENT
→ Rover ACK

Rover envia UPDATE seq=5
→ Servidor responde ACK
→ Rover continua missão

Rover RETRANSMITE REQUEST seq=5
→ Cache retorna MISSION_ASSIGNMENT ✅ (não ACK!)
```

### **Teste 2: seq_num Correto nas Respostas**
```
Rover: REQUEST seq=10
Servidor: MISSION_ASSIGNMENT seq=10 ✅ (não seq=1!)
```

### **Teste 3: MISSION_ASSIGNMENT Sempre Enviado**
```
Rover: REQUEST seq=9
Servidor: MISSION_ASSIGNMENT seq=9 ✅
(mesmo com pacotes atrasados chegando)
```

### **Teste 4: msg_type Correto**
```
[DECODE] Byte 3: 0x03 ← MISSION_UPDATE
[ML Server] DEBUG | type=MISSION_UPDATE (0x03) ✅
```

---

## 🎯 RESULTADO ESPERADO

Após correções, o sistema deve:
- ✅ Completar múltiplas missões sem travar
- ✅ Rover recebe MISSION_ASSIGNMENT corretamente
- ✅ Cache retorna resposta certa (mesmo msg_type)
- ✅ Não recebe mais NACK ROVER_BUSY infinito
- ✅ msg_type nos logs está correto (0x03 para UPDATE)

---

## 🚀 PRÓXIMOS PASSOS

1. **Aplicar Correções #1, #2, #3** (críticas)
2. **Testar no CORE** novamente
3. **Verificar logs** se msg_type está correto (Correção #4)
4. **Se ainda houver problema:** Analisar hex dump do pacote raw

