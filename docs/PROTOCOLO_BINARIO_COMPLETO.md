# 📡 Protocolo Binário - Estrutura de Dados

**Trabalho Prático 2 - Comunicações por Computador**  
**Fase 3 - MissionLink (UDP) com Encoding Binário**  
**Data:** 18 de Novembro de 2025

---

## 🎯 Visão Geral

O protocolo MissionLink utiliza **serialização binária** em vez de JSON para:
- ✅ **Eficiência:** Menos bytes transmitidos
- ✅ **Performance:** Sem parsing JSON
- ✅ **Profissionalismo:** Protocolos de rede reais usam binário
- ✅ **Controlo total:** Estrutura de dados determinística

---

## 📦 Estrutura Geral do Pacote

Todos os pacotes seguem a mesma estrutura básica:

```
┌─────────────────────────────────────────────────────────────┐
│                    HEADER (16 bytes)                        │
├─────────────────────────────────────────────────────────────┤
│                   PAYLOAD (variável)                        │
└─────────────────────────────────────────────────────────────┘
```

### **HEADER (16 bytes fixos)**

| Campo | Tamanho | Tipo | Descrição |
|-------|---------|------|-----------|
| Magic Number | 2 bytes | uint16 | `0xCC02` - Identificador do protocolo |
| Version | 1 byte | uint8 | `0x01` - Versão atual |
| Message Type | 1 byte | uint8 | Código do tipo de mensagem (0x01-0x06) |
| Sequence Number | 4 bytes | uint32 | Número de sequência |
| Payload Size | 2 bytes | uint16 | Tamanho do payload em bytes |
| Reserved | 2 bytes | uint16 | `0x0000` - Reservado para uso futuro |
| Checksum | 4 bytes | uint32 | CRC32 do header (sem checksum) + payload |

**Formato struct:** `>HBBIHHI` (big-endian)

**Nota:** O checksum é calculado sobre: `header[0:12] + payload`

---

## 🔢 Códigos de Mensagem

### Tipos de Mensagem (1 byte)

| Código | Nome | Descrição |
|--------|------|-----------|
| `0x01` | REQUEST_MISSION | Rover pede missão |
| `0x02` | MISSION_ASSIGNMENT | Nave atribui missão |
| `0x03` | MISSION_UPDATE | Rover reporta progresso |
| `0x04` | MISSION_COMPLETE | Rover conclui missão |
| `0x05` | ACK | Confirmação |
| `0x06` | NACK | Rejeição com razão |

### Tipos de Missão (1 byte)

| Código | Nome | Duração | Update Interval |
|--------|------|---------|-----------------|
| `0x01` | CAPTURE_IMAGE | 1800s | 120s |
| `0x02` | COLLECT_SAMPLE | 2400s | 180s |
| `0x03` | SCIENTIFIC_ANALYSIS | 3000s | 300s |
| `0x04` | PATROL_AREA | 3600s | 240s |
| `0x05` | MEASURE_RADIATION | 3000s | 300s |

### Códigos de Resultado (1 byte)

| Código | Nome | Descrição |
|--------|------|-----------|
| `0x01` | SUCCESS | Missão concluída com sucesso |
| `0x02` | FAILED | Missão falhou |
| `0x03` | ABORTED | Missão abortada (ex: bateria baixa) |

### Códigos de Erro NACK (1 byte)

| Código | Razão | Descrição |
|--------|-------|-----------|
| `0x01` | INVALID_CHECKSUM | Checksum CRC32 inválido |
| `0x02` | MALFORMED_MESSAGE | Mensagem mal formada |
| `0x03` | ROVER_BUSY | Rover já tem missão ativa |
| `0x04` | UNKNOWN_MISSION | Mission ID desconhecido |
| `0x05` | NO_MISSIONS | Sem missões disponíveis |

---

## 📋 Estrutura Detalhada por Tipo de Mensagem

### 1. **REQUEST_MISSION** (40 bytes total)

**Payload:** 24 bytes

| Campo | Offset | Tamanho | Tipo | Descrição |
|-------|--------|---------|------|-----------|
| rover_id | 0 | 16 bytes | string | ID do rover (null-padded) |
| timestamp | 16 | 4 bytes | uint32 | Unix timestamp |
| padding | 20 | 4 bytes | - | Zeros para alinhamento |

**Formato struct:** `16sI4s`

**Exemplo:**
```
Header: cc 02 01 01 00 00 00 01 00 18 00 00 [checksum]
Payload: 52 2d 30 30 31 00 00 00 00 00 00 00 00 00 00 00  (R-001)
         51 90 14 5e                                      (timestamp)
         00 00 00 00                                      (padding)
```

---

### 2. **MISSION_ASSIGNMENT** (144 bytes total)

**Payload:** 128 bytes

| Campo | Offset | Tamanho | Tipo | Descrição |
|-------|--------|---------|------|-----------|
| mission_id | 0 | 16 bytes | string | ID da missão |
| mission_type | 16 | 1 byte | uint8 | Código do tipo |
| area_x1 | 17 | 4 bytes | float | Coordenada X1 da área |
| area_y1 | 21 | 4 bytes | float | Coordenada Y1 da área |
| area_x2 | 25 | 4 bytes | float | Coordenada X2 da área |
| area_y2 | 29 | 4 bytes | float | Coordenada Y2 da área |
| target_x | 33 | 4 bytes | float | Coordenada X do alvo |
| target_y | 37 | 4 bytes | float | Coordenada Y do alvo |
| duration | 41 | 4 bytes | uint32 | Duração em segundos |
| update_interval | 45 | 4 bytes | uint32 | Intervalo de update em segundos |
| padding | 49 | 79 bytes | - | Zeros até 128 bytes |

**Formato struct:** `16sBffffII` + padding

**Exemplo:**
```
Header: cc 02 01 02 00 00 00 01 00 80 00 00 [checksum]
Payload: 4d 2d 30 30 31 00 00 00 00 00 00 00 00 00 00 00  (M-001)
         04                                               (PATROL_AREA)
         42 c8 00 00 43 48 00 00 43 16 00 00 43 79 00 00  (área: floats)
         42 fa 00 00 43 60 80 00                          (target: floats)
         00 00 07 08 00 00 00 78                          (1800s, 120s)
         [79 bytes de padding]
```

---

### 3. **MISSION_UPDATE** (56 bytes total)

**Payload:** 40 bytes

| Campo | Offset | Tamanho | Tipo | Descrição |
|-------|--------|---------|------|-----------|
| rover_id | 0 | 16 bytes | string | ID do rover |
| mission_id | 16 | 16 bytes | string | ID da missão |
| progress | 32 | 4 bytes | float | Progresso (0.0 a 100.0) |
| timestamp | 36 | 4 bytes | uint32 | Unix timestamp |

**Formato struct:** `16s16sfI`

**Exemplo:**
```
Header: cc 02 01 03 00 00 00 02 00 28 00 00 [checksum]
Payload: 52 2d 30 30 31 00 00 00 00 00 00 00 00 00 00 00  (R-001)
         4d 2d 30 30 31 00 00 00 00 00 00 00 00 00 00 00  (M-001)
         41 cb 00 00                                      (25.5 float)
         51 90 14 5e                                      (timestamp)
```

---

### 4. **MISSION_COMPLETE** (53 bytes total)

**Payload:** 37 bytes

| Campo | Offset | Tamanho | Tipo | Descrição |
|-------|--------|---------|------|-----------|
| rover_id | 0 | 16 bytes | string | ID do rover |
| mission_id | 16 | 16 bytes | string | ID da missão |
| result | 32 | 1 byte | uint8 | Código do resultado |
| timestamp | 33 | 4 bytes | uint32 | Unix timestamp |

**Formato struct:** `16s16sBI`

**Exemplo:**
```
Header: cc 02 01 04 00 00 00 03 00 25 00 00 [checksum]
Payload: 52 2d 30 30 31 00 00 00 00 00 00 00 00 00 00 00  (R-001)
         4d 2d 30 30 31 00 00 00 00 00 00 00 00 00 00 00  (M-001)
         01                                               (SUCCESS)
         51 90 14 5e                                      (timestamp)
```

---

### 5. **ACK** (16 bytes total)

**Payload:** 0 bytes (só header)

```
Header: cc 02 01 05 00 00 00 01 00 00 00 00 [checksum]
        (apenas 16 bytes)
```

---

### 6. **NACK** (17 bytes total)

**Payload:** 1 byte

| Campo | Offset | Tamanho | Tipo | Descrição |
|-------|--------|---------|------|-----------|
| reason | 0 | 1 byte | uint8 | Código da razão |

**Formato struct:** `B`

**Exemplo:**
```
Header: cc 02 01 06 00 00 00 01 00 01 00 00 [checksum]
Payload: 03                                               (ROVER_BUSY)
```

---

## 🔐 Checksum CRC32

### Algoritmo

Usa a biblioteca padrão `zlib.crc32()` do Python:

```python
import zlib

def calculate_checksum(data):
    return zlib.crc32(data) & 0xFFFFFFFF
```

### Como é Calculado

1. **Construir dados para checksum:**
   - Header (primeiros 12 bytes, sem o checksum)
   - Payload completo

2. **Calcular CRC32:**
   ```python
   checksum_data = header[0:12] + payload
   checksum = zlib.crc32(checksum_data) & 0xFFFFFFFF
   ```

3. **Inserir no header:**
   ```python
   final_header = header[0:12] + struct.pack('>I', checksum)
   packet = final_header + payload
   ```

### Verificação

```python
def verify_checksum(packet):
    header_size = 16
    received_checksum = struct.unpack('>I', packet[12:16])[0]
    
    data_for_check = packet[0:12] + packet[header_size:]
    calculated = zlib.crc32(data_for_check) & 0xFFFFFFFF
    
    return calculated == received_checksum
```

---

## 🔧 Encoding/Decoding

### Python - Biblioteca `struct`

```python
import struct

# Encoding (big-endian >)
data = struct.pack('>HBBIHHI', 
    0xCC02,      # Magic
    0x01,        # Version
    0x01,        # Type
    1,           # Seq num
    24,          # Payload size
    0x0000,      # Reserved
    0x12345678   # Checksum
)

# Decoding
magic, version, msg_type, seq_num, payload_size, reserved, checksum = \
    struct.unpack('>HBBIHHI', data)
```

### Tipos de Dados

| Python | struct | C | Tamanho |
|--------|--------|---|---------|
| int | `B` | unsigned char | 1 byte |
| int | `H` | unsigned short | 2 bytes |
| int | `I` | unsigned int | 4 bytes |
| float | `f` | float | 4 bytes |
| str | `16s` | char[16] | 16 bytes (fixo) |

---

## 📊 Comparação JSON vs Binário

### Exemplo: REQUEST_MISSION

**JSON (88 bytes):**
```json
{
  "type": "REQUEST_MISSION",
  "rover_id": "R-001",
  "seq_num": 1,
  "timestamp": 1763483762,
  "checksum": "a3f5c2d1"
}
```

**Binário (40 bytes):**
```
cc 02 01 01 00 00 00 01 00 18 00 00 [checksum-4bytes]
52 2d 30 30 31 00 00 00 00 00 00 00 00 00 00 00
51 90 14 5e 00 00 00 00
```

**Redução:** 54.5% menos bytes! ✅

---

## 🛠️ Funções de Conveniência

### Codificar Mensagem

```python
from utils_binary import encode_request_mission, encode_ack

# REQUEST_MISSION
packet = encode_request_mission("R-001", seq_num=1, timestamp=1234567890)

# ACK
packet = encode_ack(seq_num=1)
```

### Decodificar Mensagem

```python
from utils_binary import decode_message

try:
    message = decode_message(received_data)
    print(f"Tipo: {message['type']}")
    print(f"Seq: {message['seq_num']}")
except ValueError as e:
    print(f"Erro: {e}")
```

---

## ✅ Vantagens do Protocolo Binário

1. **Eficiência de banda:** ~50% menos bytes
2. **Performance:** Sem overhead de parsing JSON
3. **Validação robusta:** CRC32 detecta corrupção de dados
4. **Estrutura fixa:** Tamanhos previsíveis facilitam debugging
5. **Profissional:** Protocolos de rede reais (HTTP/2, MQTT, etc.) usam binário

---

## 🧪 Teste

Execute o teste completo:

```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/nave-mae
python3 utils_binary.py
```

---

**Última Atualização:** 18 de Novembro de 2025  
**Status:** ✅ Protocolo binário completo e testado
