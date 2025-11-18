# Design dos Protocolos ML - Fase 2 e Fase 3

**Trabalho Prático 2 - Comunicações por Computador**  
**Data Atualização:** 18 de Novembro de 2025  
**Fases:** 2 (Design JSON) + 3 (Implementação Binária)

---

## 📖 Resumo do Documento

Este documento especifica o **protocolo MissionLink (ML)** ao nível aplicacional através de duas fases:

- **Fase 2 (Design Inicial):** Protocolo UDP com mensagens JSON, checksums SHA256
- **Fase 3 (Implementação Final):** Protocolo binário otimizado com CRC32, redução de 53% no tamanho

ML usa UDP com **6 tipos de mensagens** (REQUEST_MISSION, MISSION_ASSIGNMENT, MISSION_UPDATE, MISSION_COMPLETE, ACK, NACK) e implementa **5 mecanismos de fiabilidade**: números de sequência, ACKs/NACKs, checksums CRC32, timeouts de 3s e deteção de duplicados.

**Implementação atual:** Protocolo binário (Fase 3) com encoding via Python struct. Para especificação técnica completa, ver `PROTOCOLO_BINARIO_COMPLETO.md`.

**Funcionalidades implementadas:** Comunicação fiável sobre UDP não-fiável + 7 diagramas de sequência + validação preventiva de bateria.

---

## �📋 Estrutura de Mensagens MissionLink (UDP)

### 1. REQUEST_MISSION
**Rover solicita nova missão**

```json
{
  "type": "REQUEST_MISSION",
  "rover_id": "R-001",
  "seq_num": 1,
  "timestamp": 1729533600,
  "checksum": "abc123"
}
```

---

### 2. MISSION_ASSIGNMENT
**Nave-Mãe atribui missão**

```json
{
  "type": "MISSION_ASSIGNMENT",
  "seq_num": 1,
  "mission": {
    "mission_id": "M-001",
    "type": "CAPTURE_IMAGE",
    "area": {"x1": 100.0, "y1": 200.0, "x2": 150.0, "y2": 250.0},
    "task": {"resolution": "HIGH", "num_photos": 3},
    "duration": 1800,
    "update_interval": 120
  },
  "checksum": "def456"
}
```

---

### 3. MISSION_UPDATE
**Rover reporta progresso**

```json
{
  "type": "MISSION_UPDATE",
  "rover_id": "R-001",
  "mission_id": "M-001",
  "progress": 25,
  "seq_num": 2,
  "timestamp": 1729533720,
  "checksum": "ghi789"
}
```

---

### 4. MISSION_COMPLETE
**Rover conclui missão**

```json
{
  "type": "MISSION_COMPLETE",
  "rover_id": "R-001",
  "mission_id": "M-001",
  "seq_num": 15,
  "timestamp": 1729535400,
  "result": "SUCCESS",
  "checksum": "jkl012"
}
```

**Valores possíveis para `result`:**
- `SUCCESS`: Missão concluída com sucesso
- `FAILED`: Missão falhou
- `ABORTED`: Missão abortada (ex: bateria baixa)

---

### 5. ACK
**Confirmação de receção**

```json
{
  "type": "ACK",
  "seq_num": 1,
  "checksum": "abc123"
}
```

---

### 6. NACK
**Negative Acknowledgment - Rejeição de mensagem**

```json
{
  "type": "NACK",
  "seq_num": 1,
  "reason": "INVALID_CHECKSUM",
  "checksum": "xyz789"
}
```

**Quando usar NACK:**
- Checksum inválido
- Mensagem malformada (JSON inválido)
- Rover ocupado (já tem missão ativa)
- ID de missão desconhecido

**Valores possíveis para `reason`:**
- `INVALID_CHECKSUM`: Checksum não corresponde
- `MALFORMED_MESSAGE`: JSON inválido ou campos em falta
- `ROVER_BUSY`: Rover já tem missão ativa
- `UNKNOWN_MISSION`: Mission_id não existe
- `NO_MISSIONS`: Sem missões disponíveis (Nave-Mãe)

**Comportamento após NACK:**
- Cliente deve tratar o erro conforme a razão
- Não deve retransmitir (exceto se for erro de rede temporário)
- Pode pedir nova missão ou abortar operação

---

## 🎯 Mecanismos de Fiabilidade UDP

**Conforme enunciado (Secção 5.1) - Implementados na Fase 3:**

### 1. **Números de Sequência**
- Cada mensagem tem `seq_num` único (uint32 - 4 bytes)
- Incrementa a cada nova mensagem
- Permite detetar mensagens perdidas
- Range: 0 a 4,294,967,295

### 2. **ACKs (Acknowledgments)**
- Confirmação de receção de cada mensagem
- ACK contém o `seq_num` da mensagem confirmada
- Tamanho mínimo: 16 bytes (apenas header)

### 3. **Checksum CRC32**
- Verificação de integridade da mensagem
- **CRC32** sobre header (primeiros 12 bytes) + payload completo
- Rejeitar mensagens com checksum inválido
- Enviar NACK (reason: INVALID_CHECKSUM) se detetar erro

**Evolução:** Fase 2 usava SHA256 (string hex), Fase 3 usa CRC32 (uint32 - mais eficiente)

### 4. **Timeouts e Retransmissão**
- Se não receber ACK em 3 segundos → retransmitir
- Timeout configurável: 3s (padrão)
- Máximo de tentativas: 5 retransmissões
- Após 5 falhas → reportar erro de comunicação

### 5. **Deteção de Duplicados**
- Verificar `seq_num` para detetar duplicados
- Descartar mensagens já processadas
- Enviar ACK mesmo para duplicados (importante!)
- Cache de seq_nums recentes por rover

### 6. **Validação Preventiva de Bateria** (Novo - Fase 3)
- Rover calcula bateria necessária ANTES de aceitar missão
- Fórmula: `bateria_necessaria = (taxa_drenagem × duração) + 5% margem`
- Se bateria insuficiente → rejeitar imediatamente
- Evita abortar missões a meio (desperdício de progresso)

**Taxas de drenagem por tipo de missão:**
- CAPTURE_IMAGE: 1.0%/s (total: ~35% para 30s)
- COLLECT_SAMPLE: 1.2%/s (total: ~53% para 40s)
- MEASURE_RADIATION: 0.8%/s (total: ~45% para 50s)
- PATROL_AREA: 1.5%/s (total: ~95% para 60s)

---

## 🔄 Diagramas de Sequência

### Atribuição de Missão (Caso Normal)

```
Rover                    Nave-Mãe
  |                          |
  |--- REQUEST_MISSION ----> |
  |                          |
  | <-- MISSION_ASSIGNMENT --|
  |                          |
  |--------- ACK ----------> |
  |                          |
```

### Atribuição com Perda de Pacote

```
Rover                    Nave-Mãe
  |                          |
  |--- REQUEST_MISSION ----> |
  |                          |
  | <-- MISSION_ASSIGNMENT --| (perdido)
  |                          |
  |      [TIMEOUT]           |
  |                          |
  | <-- MISSION_ASSIGNMENT --| (retransmissão)
  |                          |
  |--------- ACK ----------> |
  |                          |
```

### Updates Periódicos

```
Rover                    Nave-Mãe
  |                          |
  |--- MISSION_UPDATE -----> |
  | <-------- ACK ---------- |
  |                          |
  | [aguarda update_interval]|
  |                          |
  |--- MISSION_UPDATE -----> |
  | <-------- ACK ---------- |
  |                          |
```

### Checksum Inválido (com NACK)

```
Rover                    Nave-Mãe
  |                          |
  |--- MISSION_UPDATE -----> | (checksum inválido)
  |                          |
  | <------ NACK ----------- | (reason: INVALID_CHECKSUM)
  |                          |
  |--- MISSION_UPDATE -----> | (retransmitir com checksum correto)
  |                          |
  | <-------- ACK ---------- |
  |                          |
```

### Rover Ocupado (com NACK)

```
Rover                    Nave-Mãe
  |                          |
  | [já tem missão ativa]    |
  |                          |
  |--- REQUEST_MISSION ----> |
  |                          |
  | <------ NACK ----------- | (reason: ROVER_BUSY)
  |                          |
  | [aguarda conclusão]      |
  |                          |
```

### Missão Completa

```
Rover                    Nave-Mãe
  |                          |
  | [missão concluída]       |
  |                          |
  |-- MISSION_COMPLETE ----> | (result: SUCCESS)
  |                          |
  | <-------- ACK ---------- |
  |                          |
  | [pronto para nova missão]|
  |                          |
```

---

## 📡 TelemetryStream (TCP) - Não Implementado

**Nota:** Este protocolo foi definido na Fase 2 mas não foi implementado. O foco foi dado ao MissionLink (UDP) com protocolo binário.

### Estabelecimento de Conexão (Conceptual)

```
Rover                    Nave-Mãe
  |                          |
  |--- TCP SYN ------------> |
  | <-- TCP SYN-ACK -------- |
  |--- TCP ACK ------------> |
  |                          |
  | [Conexão estabelecida]   |
  |                          |
```

---

## 📦 Evolução do Formato: JSON (Fase 2) → Binário (Fase 3)

### Fase 2: JSON (Design Inicial - NÃO implementado)

**Vantagens do JSON:**
- ✅ Legível e fácil de debugar
- ✅ Standard web (REST, WebSocket)
- ✅ Biblioteca nativa Python
- ✅ Extensível

**Desvantagens identificadas:**
- ❌ Tamanho: JSON é verboso
- ❌ Performance: Parsing tem overhead
- ❌ Checksum: SHA256 em strings é custoso

### Fase 3: Binário (Implementação Final - ATUAL)

**Estrutura:**
```
┌────────────────────────────────────┐
│  Header (16 bytes fixos)           │
│  - Magic: 0xCC02                   │
│  - Version: 0x01                   │
│  - Type: 0x01-0x06                 │
│  - Seq Num: uint32                 │
│  - Payload Size: uint16            │
│  - Reserved: uint16                │
│  - Checksum CRC32: uint32          │
├────────────────────────────────────┤
│  Payload (variável, max 1456 B)    │
│  - Campos binários por tipo        │
└────────────────────────────────────┘
```

**Vantagens do protocolo binário:**
- ✅ **Eficiência:** Redução de ~53% no tamanho
- ✅ **Performance:** Sem parsing JSON
- ✅ **Checksum:** CRC32 mais rápido que SHA256
- ✅ **Profissionalismo:** Protocolos reais usam binário

**Comparação de tamanho:**
| Mensagem | JSON (estimado) | Binário | Redução |
|----------|-----------------|---------|---------|
| REQUEST_MISSION | ~85 bytes | 40 bytes | 53% |
| ACK | ~35 bytes | 16 bytes | 54% |
| MISSION_UPDATE | ~120 bytes | 56 bytes | 53% |

**📄 Para especificação técnica completa:** Ver `PROTOCOLO_BINARIO_COMPLETO.md`

---

## � Fluxo Completo de uma Missão

### Ciclo de Vida de uma Missão (do início ao fim)

```
Rover (R-001)                                      Nave-Mãe
     |                                                  |
     | [IDLE - sem missão]                             | [missões na fila]
     |                                                  |
1.   |──── REQUEST_MISSION (seq=1) ──────────────────> |
     |                                                  | [atribuir M-001]
2.   | <──── MISSION_ASSIGNMENT (seq=1, M-001) ─────── |
     |                                                  |
3.   |──── ACK (seq=1) ─────────────────────────────> |
     |                                                  |
     | [IN_MISSION - iniciar M-001]                    | [tracking M-001]
     | [deslocar para área objetivo]                   |
     |                                                  |
     | [após 120s - update_interval]                   |
4.   |──── MISSION_UPDATE (seq=2, progress=25%) ────> |
5.   | <──── ACK (seq=2) ───────────────────────────── |
     |                                                  |
     | [continuar missão]                              |
     | [após 120s]                                     |
6.   |──── MISSION_UPDATE (seq=3, progress=50%) ────> |
7.   | <──── ACK (seq=3) ───────────────────────────── |
     |                                                  |
     | [após 120s]                                     |
8.   |──── MISSION_UPDATE (seq=4, progress=75%) ────> |
9.   | <──── ACK (seq=4) ───────────────────────────── |
     |                                                  |
     | [concluir tarefa]                               |
10.  |──── MISSION_COMPLETE (seq=5, SUCCESS) ───────> |
11.  | <──── ACK (seq=5) ───────────────────────────── |
     |                                                  | [arquivo M-001]
     | [IDLE - pronto para nova missão]                |
     |                                                  |
```

**Total de mensagens:** 11 (1 REQUEST + 1 ASSIGNMENT + 5 ACKs + 3 UPDATEs + 1 COMPLETE)

**Duração:** ~6 minutos (3 updates × 2min = 6min) para missão de 30min

---

## �📦 Formato de Dados: JSON

### Por que JSON?

**Vantagens:**
- ✅ **Legível:** Fácil de ler e debugar (texto simples)
- ✅ **Standard:** Usado em APIs reais (REST, WebSocket)
- ✅ **Suportado:** Python tem biblioteca nativa (`json`)
- ✅ **Estruturado:** Suporta objetos aninhados, arrays, tipos
- ✅ **Extensível:** Fácil adicionar campos sem quebrar compatibilidade
- ✅ **Interoperável:** Funciona em qualquer linguagem

**Alternativas descartadas:**
- ❌ Formato binário custom (tipo:tamanho:dados) - difícil de debugar
- ❌ XML - demasiado verboso
- ❌ Pickle (Python) - específico de Python, problemas de segurança

### Estrutura de uma Mensagem

```
┌─────────────────────────────────────┐
│  Protocolo UDP/TCP                  │
├─────────────────────────────────────┤
│  Header (IP, Porta, etc)            │
├─────────────────────────────────────┤
│  Payload: String JSON               │
│  {                                  │
│    "type": "REQUEST_MISSION",       │
│    "rover_id": "R-001",             │
│    "seq_num": 1,                    │
│    "timestamp": 1729533600,         │
│    "checksum": "a3f5c2d1"           │
│  }                                  │
└─────────────────────────────────────┘
```

### Exemplo de Serialização/Deserialização

```python
import json

# Criar mensagem
message = {
    "type": "REQUEST_MISSION",
    "rover_id": "R-001",
    "seq_num": 1,
    "timestamp": 1729533600
}

# Adicionar checksum
message["checksum"] = calculate_checksum(message)

# Serializar para bytes (enviar)
data = json.dumps(message).encode('utf-8')

# ────────── ENVIAR PELA REDE ──────────

# Receber e deserializar
received_data = socket.recv(4096)  # ou recvfrom para UDP
message = json.loads(received_data.decode('utf-8'))

# Verificar tipo
if message["type"] == "REQUEST_MISSION":
    print(f"Rover {message['rover_id']} pediu missão")
```

---

## 🔧 Parâmetros de Configuração

### Timeouts e Retransmissões

```python
# Configurações ML (UDP)
ML_TIMEOUT = 3.0           # segundos para esperar ACK
ML_MAX_RETRIES = 5         # número máximo de tentativas
ML_PORT_MOTHERSHIP = 5000  # porta UDP da Nave-Mãe
ML_PORT_ROVER = 5001       # porta UDP base dos Rovers (+1 por rover)

# Configurações TS (TCP)
TS_PORT_MOTHERSHIP = 6000  # porta TCP da Nave-Mãe
TS_INTERVAL = 5.0          # segundos entre envios de telemetria
TS_RECONNECT_DELAY = 10.0  # segundos antes de tentar reconectar
```

### Cálculo de Checksum

```python
import hashlib
import json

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
    """Verificar se checksum está correto"""
    received_checksum = message_dict.get('checksum', '')
    calculated = calculate_checksum(message_dict)
    return received_checksum == calculated
```

---

## 📊 Tabela de Mensagens ML

| Tipo | Enviado por | Recebido por | Requer ACK? | Campos obrigatórios |
|------|-------------|--------------|-------------|---------------------|
| REQUEST_MISSION | Rover | Nave-Mãe | Não | type, rover_id, seq_num, timestamp |
| MISSION_ASSIGNMENT | Nave-Mãe | Rover | Sim | type, seq_num, mission, checksum |
| MISSION_UPDATE | Rover | Nave-Mãe | Sim | type, rover_id, mission_id, progress, seq_num, timestamp |
| MISSION_COMPLETE | Rover | Nave-Mãe | Sim | type, rover_id, mission_id, seq_num, timestamp, result |
| ACK | Ambos | Ambos | Não | type, seq_num, checksum |
| NACK | Ambos | Ambos | Não | type, seq_num, reason |

### Nova mensagem: NACK (Negative Acknowledgment)

**Quando usar:**
- Checksum inválido
- Mensagem malformada
- Rover ocupado (já tem missão)

```json
{
  "type": "NACK",
  "seq_num": 5,
  "reason": "INVALID_CHECKSUM",
  "checksum": "abc123"
}
```

**Razões possíveis:**
- `INVALID_CHECKSUM`: Checksum não corresponde
- `MALFORMED_MESSAGE`: JSON inválido
- `ROVER_BUSY`: Rover já tem missão ativa
- `UNKNOWN_MISSION`: Mission_id desconhecido

---

## 🔄 Diagrama de Estados - Rover

```
┌──────────┐
│   IDLE   │ ◄──────────────┐
└────┬─────┘                │
     │ REQUEST_MISSION      │
     ↓                      │
┌──────────────────┐        │
│ WAITING_MISSION  │        │
└────┬─────────────┘        │
     │ MISSION_ASSIGNMENT   │
     ↓                      │
┌──────────────┐            │
│  IN_MISSION  │            │
└────┬─────────┘            │
     │ (update_interval)    │
     ↓                      │
┌──────────────┐            │
│ SEND_UPDATE  │ ───┐       │
└──────────────┘    │       │
     ↑              │       │
     └──────────────┘       │
     │ MISSION_COMPLETE     │
     └──────────────────────┘
```

---

## 🔄 Diagrama de Estados - Nave-Mãe

```
┌────────────────┐
│  LISTENING     │ ◄─────┐
└────┬───────────┘       │
     │ REQUEST_MISSION   │
     ↓                   │
┌────────────────┐       │
│ ASSIGN_MISSION │       │
└────┬───────────┘       │
     │ MISSION_ASSIGNMENT│
     ↓                   │
┌────────────────┐       │
│ TRACK_MISSION  │       │
└────┬───────────┘       │
     │ MISSION_UPDATE    │
     ├───────────────────┘
     │ MISSION_COMPLETE
     └───────────────────┐
                         ↓
                    ┌─────────┐
                    │ ARCHIVE │
                    └─────────┘
```

---

## 💻 Pseudocódigo - Rover (Cliente ML)

```python
class RoverML:
    def __init__(self, rover_id, mothership_ip):
        self.rover_id = rover_id
        self.mothership_ip = mothership_ip
        self.seq_num = 0
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.current_mission = None
        
    def request_mission(self):
        """Solicitar nova missão"""
        self.seq_num += 1
        
        message = {
            "type": "REQUEST_MISSION",
            "rover_id": self.rover_id,
            "seq_num": self.seq_num,
            "timestamp": int(time.time())
        }
        message["checksum"] = calculate_checksum(message)
        
        # Enviar para Nave-Mãe
        self.send_message(message)
        
        # Aguardar MISSION_ASSIGNMENT
        response = self.receive_with_timeout(ML_TIMEOUT)
        
        if response and response["type"] == "MISSION_ASSIGNMENT":
            # Verificar checksum
            if verify_checksum(response):
                # Enviar ACK
                self.send_ack(response["seq_num"])
                self.current_mission = response["mission"]
                return True
            else:
                # Enviar NACK
                self.send_nack(response["seq_num"], "INVALID_CHECKSUM")
                return False
        
        return False
    
    def send_update(self, progress):
        """Enviar update de progresso"""
        self.seq_num += 1
        
        message = {
            "type": "MISSION_UPDATE",
            "rover_id": self.rover_id,
            "mission_id": self.current_mission["mission_id"],
            "progress": progress,
            "seq_num": self.seq_num,
            "timestamp": int(time.time())
        }
        message["checksum"] = calculate_checksum(message)
        
        # Enviar com retransmissão
        return self.send_with_retry(message)
    
    def send_with_retry(self, message):
        """Enviar mensagem com retransmissão automática"""
        for attempt in range(ML_MAX_RETRIES):
            self.send_message(message)
            
            # Aguardar ACK
            ack = self.receive_with_timeout(ML_TIMEOUT)
            
            if ack and ack["type"] == "ACK" and ack["seq_num"] == message["seq_num"]:
                return True
            
            print(f"Tentativa {attempt + 1}/{ML_MAX_RETRIES} falhou")
        
        return False  # Falhou após todas as tentativas
```

---

## 💻 Pseudocódigo - Nave-Mãe (Servidor ML)

```python
class MothershipML:
    def __init__(self):
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.bind(('0.0.0.0', ML_PORT_MOTHERSHIP))
        self.seq_num = 0
        self.mission_queue = []  # Fila de missões disponíveis
        self.active_missions = {}  # {rover_id: mission}
        self.received_seq = {}  # {rover_id: [seq_nums]} para detetar duplicados
        
    def listen(self):
        """Loop principal de escuta"""
        while True:
            data, addr = self.socket.recvfrom(4096)
            message = json.loads(data.decode())
            
            # Processar mensagem
            self.handle_message(message, addr)
    
    def handle_message(self, message, addr):
        """Processar mensagem recebida"""
        msg_type = message.get("type")
        
        if msg_type == "REQUEST_MISSION":
            self.handle_request_mission(message, addr)
            
        elif msg_type == "MISSION_UPDATE":
            if verify_checksum(message):
                # Verificar duplicado
                if not self.is_duplicate(message):
                    self.handle_mission_update(message)
                
                # Enviar ACK (mesmo para duplicados)
                self.send_ack(message["seq_num"], addr)
            else:
                self.send_nack(message["seq_num"], "INVALID_CHECKSUM", addr)
                
        elif msg_type == "MISSION_COMPLETE":
            if verify_checksum(message):
                if not self.is_duplicate(message):
                    self.handle_mission_complete(message)
                self.send_ack(message["seq_num"], addr)
            else:
                self.send_nack(message["seq_num"], "INVALID_CHECKSUM", addr)
    
    def handle_request_mission(self, message, addr):
        """Atribuir missão a rover"""
        rover_id = message["rover_id"]
        
        # Verificar se rover já tem missão
        if rover_id in self.active_missions:
            self.send_nack(message["seq_num"], "ROVER_BUSY", addr)
            return
        
        # Pegar próxima missão da fila
        if self.mission_queue:
            mission = self.mission_queue.pop(0)
            self.active_missions[rover_id] = mission
            
            self.seq_num += 1
            response = {
                "type": "MISSION_ASSIGNMENT",
                "seq_num": self.seq_num,
                "mission": mission
            }
            response["checksum"] = calculate_checksum(response)
            
            self.send_message(response, addr)
    
    def is_duplicate(self, message):
        """Verificar se mensagem é duplicada"""
        rover_id = message.get("rover_id")
        seq_num = message.get("seq_num")
        
        if rover_id not in self.received_seq:
            self.received_seq[rover_id] = []
        
        if seq_num in self.received_seq[rover_id]:
            return True
        
        # Adicionar à lista (manter últimos 100)
        self.received_seq[rover_id].append(seq_num)
        self.received_seq[rover_id] = self.received_seq[rover_id][-100:]
        
        return False
```

---

## 🛠️ Próxima Fase

**Fase 3:** Implementação do protocolo MissionLink (UDP)
- Criar `nave-mae/ml_server.py` - Servidor ML
- Criar `rover/ml_client.py` - Cliente ML
- Implementar mecanismos de fiabilidade
- Testar com topologia CORE

**Fase 4:** Implementação do TelemetryStream (TCP)
- Criar `nave-mae/ts_server.py` - Servidor TS
- Criar `rover/ts_client.py` - Cliente TS
- Streaming contínuo de telemetria
- Gestão de múltiplas conexões simultâneas

---

**Última Atualização:** 29 de Outubro de 2025
