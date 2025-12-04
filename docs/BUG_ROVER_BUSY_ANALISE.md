# 🐛 ANÁLISE DO BUG: ROVER_BUSY Infinito

**Data:** 2025-12-04  
**Status:** BUG CRÍTICO IDENTIFICADO

---

## 📋 SINTOMAS

Rover envia `MISSION_UPDATE` mas servidor responde com NACK `ROVER_BUSY`:

```
[R-001] Nave-Mãe | MISSION_UPDATE | seq=9
[ML Server] ← 10.0.2.20:34974 | REQUEST_MISSION | seq=9
[ML Server] → R-001 | NACK | seq=9 | reason=ROVER_BUSY
```

---

## 🔍 CAUSA RAIZ

### **Problema 1: Marcação Prematura de Duplicados**

```python
# ml_Server_binary.py - handle_mission_update()
def handle_mission_update(self, message, addr):
    # ...
    if success:
        # ❌ PROBLEMA: Marca ANTES de confirmar que rover recebeu ACK
        self._mark_as_received(rover_id, seq_num)
        self._send_ack(seq_num, addr)
        # ...
```

**Sequência do Bug:**
1. Rover envia `MISSION_UPDATE seq=9` → **packet loss** (não chega)
2. Rover retransmite `MISSION_UPDATE seq=9` → **chega ao servidor**
3. Servidor processa → **marca seq=9 como recebido** → envia ACK
4. ACK se perde → **rover não recebe**
5. Rover retransmite `MISSION_UPDATE seq=9` **novamente**
6. Servidor detecta **duplicado** (seq=9 já em `received_seq`)
7. Servidor reenvia ACK do cache → **se perde de novo**
8. **Loop infinito:** rover retransmite, servidor detecta duplicado, ACK se perde

### **Problema 2: Pacotes Atrasados (Out-of-Order)**

```
Tempo    Rover                          Servidor
------------------------------------------------------------
T0       MISSION_UPDATE seq=9 ------X   [perdido]
T3       MISSION_UPDATE seq=9 ------X   [perdido]
T6       MISSION_UPDATE seq=9 --------> [recebido, marca seq=9]
                                         ACK seq=9 ------X [perdido]
T9       MISSION_UPDATE seq=9 --------> [duplicado, reenvia ACK]
                                         ACK seq=9 ------X [perdido]
T12      [desiste após 5 tentativas]
T12      REQUEST_MISSION seq=10 ------> [recebido]
T13      [pacote antigo] ------------>  MISSION_UPDATE seq=9 chega agora!
         [servidor confunde contexto]   Interpreta como REQUEST? 🤔
```

### **Problema 3: Rover Avança, Servidor Preso no Passado**

- Rover desiste de seq=9 após 5 tentativas
- Rover avança para **seq=10 com REQUEST_MISSION**
- Servidor ainda tem **seq=9 marcado como recebido**
- **Pacotes antigos seq=9** chegam com delay (reordenação)
- Servidor detecta duplicado e **reenvia ACK seq=9**
- **Mas rover já está em seq=10/11/12!**
- Confusão total: servidor acha que rover está pedindo nova missão
- **Responde ROVER_BUSY** (porque internamente rover ainda tem missão)

---

## 🧪 EVIDÊNCIAS NOS LOGS

### **Sequência Problemática:**

```
[R-001] Nave-Mãe | MISSION_UPDATE | seq=9
[R-001] Timeout (3.0s). Retransmitindo...
[ML Server] ← 10.0.2.20:34974 | REQUEST_MISSION | seq=9  ← ❌ INTERPRETADO ERRADO
[ML Server] → R-001 | NACK | seq=9 | reason=ROVER_BUSY

[R-001] Nave-Mãe | MISSION_UPDATE | seq=10
[ML Server] ← 10.0.2.20:34974 | REQUEST_MISSION | seq=10  ← ❌ INTERPRETADO ERRADO
[ML Server] → R-001 | NACK | seq=10 | reason=ROVER_BUSY

[R-001] Nave-Mãe | MISSION_UPDATE | seq=11
[ML Server] ← 10.0.2.20:34974 | REQUEST_MISSION | seq=11  ← ❌ INTERPRETADO ERRADO
[ML Server] → R-001 | NACK | seq=11 | reason=ROVER_BUSY
```

**Padrão:** Rover envia UPDATE, servidor lê como REQUEST.

---

## 💡 HIPÓTESES

### **Hipótese A: Bug no `decode_message()`**
- Checksum não está sendo validado corretamente
- Campo `msg_type` sendo extraído errado do header
- Corrupção no unpack do struct

### **Hipótese B: Corrupção Real de Pacotes**
- 50% packet loss está corrompendo bytes
- Byte `msg_type` (posição 0) sendo alterado:
  - `MISSION_UPDATE = 0x03`
  - `REQUEST_MISSION = 0x01`
  - Bit flip: `0x03` → `0x01` (apenas 1 bit)

### **Hipótese C: Cache Retorna Resposta Errada**
- `response_cache[(rover_id, seq_num)]` contém MISSION_ASSIGNMENT
- Servidor reenvia MISSION_ASSIGNMENT quando esperava ACK
- Rover interpreta como nova missão e fica confuso

### **Hipótese D: Sequence Number Collision**
- Rover usa mesmo seq_num para UPDATE e REQUEST
- Servidor confunde baseado em cache antigo
- `received_seq` não diferencia tipo de mensagem

---

## 🔧 SOLUÇÕES PROPOSTAS

### **Solução 1: Marcar Duplicado Apenas Após Confirmação**
```python
def handle_mission_update(self, message, addr):
    rover_id = message['rover_id']
    seq_num = message['seq_num']
    
    # Atualizar progresso
    success = self.mission_manager.update_progress(...)
    
    if success:
        # ✅ ENVIAR ACK PRIMEIRO
        self._send_ack(seq_num, addr)
        
        # ✅ MARCAR COMO RECEBIDO DEPOIS (mesmo que ACK se perca, rover pode retransmitir)
        self._mark_as_received(rover_id, seq_num)
        
        # Cache para retransmissões
        ack_packet = encode_ack(seq_num)
        self.response_cache[(rover_id, seq_num)] = ack_packet
```

**Problema:** Isso não resolve se ACK se perder - rover vai retransmitir de qualquer forma.

### **Solução 2: Não Marcar Duplicado em MISSION_UPDATE**
```python
# Remover verificação de duplicado para UPDATE
elif msg_type == "MISSION_UPDATE":
    rover_id = message['rover_id']
    
    # ❌ REMOVER: if self._is_duplicate(rover_id, seq_num):
    
    # Sempre processar UPDATE (idempotente)
    self.handle_mission_update(message, addr)
```

**Justificativa:** UPDATE é idempotente - pode ser processado múltiplas vezes sem problema.

### **Solução 3: Validar Checksum com Exceção Ruidosa**
```python
def decode_message(data):
    # ...
    if calculated_checksum != received_checksum:
        # Log DETALHADO do erro
        print(f"[DECODE] ❌ CHECKSUM INVÁLIDO!")
        print(f"[DECODE] Recebido: 0x{received_checksum:08X}")
        print(f"[DECODE] Calculado: 0x{calculated_checksum:08X}")
        print(f"[DECODE] msg_type: 0x{msg_type:02X}")
        print(f"[DECODE] Data (hex): {data.hex()}")
        raise ValueError(...)
```

### **Solução 4: Adicionar Estado ao Cache**
```python
# Cache deve incluir tipo de mensagem esperada
self.response_cache[(rover_id, seq_num)] = {
    'packet': ack_packet,
    'type': 'ACK_FOR_UPDATE',  # ou 'MISSION_ASSIGNMENT'
    'timestamp': time.time()
}
```

---

## 🎯 PRÓXIMOS PASSOS

1. **Adicionar logs detalhados** em `decode_message()` para ver `msg_type` real
2. **Testar sem verificação de duplicado** em MISSION_UPDATE
3. **Verificar se checksum está funcionando** (pode estar sempre passando)
4. **Analisar hex dump** de pacote quando erro ocorre

---

## 📊 IMPACTO

- **Severidade:** 🔴 CRÍTICA
- **Frequência:** 100% com 50% packet loss
- **Workaround:** Nenhum (sistema inutilizável)
- **Fases Afetadas:** Fase 3 (MissionLink), Fase 4 (Confiabilidade)

