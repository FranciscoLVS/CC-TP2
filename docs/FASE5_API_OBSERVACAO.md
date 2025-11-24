# Fase 5 - API de Observação + Ground Control

**Status:** 🚧 EM DESENVOLVIMENTO  
**Data início:** 24 Novembro 2025

---

## 📋 **Objetivos da Fase 5**

Implementar um servidor de observação na Nave-Mãe com **protocolo binário** que permita ao Ground Control consultar:

1. **Rovers Online:** Lista de rovers conectados (via MissionLink)
2. **Telemetria em Tempo Real:** Última telemetria recebida de cada rover
3. **Estado de Missões:** Missões ativas, progresso, histórico
4. **Consultas Históricas:** Telemetria passada (últimos N registos)

⚠️ **ATENÇÃO:** Toda a comunicação é em **BINÁRIO** (não JSON/HTTP)!

---

## 🏗️ **Arquitetura**

```
┌─────────────────┐   TCP BINÁRIO (port 8080)  ┌─────────────────┐
│                 │ ◄────────────────────────── │                 │
│  Ground Control │      REQUEST (tipo)         │  API Observação │
│   (Cliente TCP) │ ───────────────────────────►│   (TCP Server)  │
│                 │   RESPONSE (dados binários) │                 │
└─────────────────┘                             └────────┬────────┘
                                                         │
                                                         │ Lê dados
                                                         │ internos
                                                         ▼
                                        ┌────────────────────────────┐
                                        │      Nave-Mãe              │
                                        │  ┌──────────────────────┐  │
                                        │  │  MissionLink Server  │  │
                                        │  │  (UDP binary 5000)   │  │
                                        │  └──────────────────────┘  │
                                        │  ┌──────────────────────┐  │
                                        │  │ TelemetryStream      │  │
                                        │  │ Server (TCP bin 5001)│  │
                                        │  └──────────────────────┘  │
                                        └────────────────────────────┘
```

---

## 🔌 **Comandos da API (Binário)**

### **Protocolo de Requisição:**
```
[HEADER: 16 bytes]
  - magic (4 bytes): 0x4343434D ("CCCM")
  - msg_type (1 byte): tipo de comando
  - payload_len (2 bytes): tamanho do payload
  - checksum (4 bytes): CRC32
  - reserved (5 bytes): padding

[PAYLOAD: variável]
  - dados específicos do comando
```

### **1. LIST_ROVERS (0x10)**
Lista todos os rovers conectados ao MissionLink.

**Request:** `[HEADER com msg_type=0x10]` (sem payload)

**Response:**
```
[HEADER: 16 bytes]
[PAYLOAD:]
  - num_rovers (1 byte)
  Para cada rover:
    - rover_id_len (1 byte)
    - rover_id (N bytes, string)
    - status (1 byte): 0=IDLE, 1=IN_MISSION, 2=CHARGING, 3=ERROR
    - last_seen (8 bytes, timestamp float64)
    - has_mission (1 byte): 0=não, 1=sim
    Se has_mission=1:
      - mission_id_len (1 byte)
      - mission_id (N bytes)
      - progress (4 bytes, float32)
```

---

### **2. GET_TELEMETRY (0x11)**
Última telemetria recebida de um rover específico.

**Request:**
```
[HEADER com msg_type=0x11]
[PAYLOAD:]
  - rover_id_len (1 byte)
  - rover_id (N bytes, string)
```

**Response:**
```
[HEADER: 16 bytes]
[PAYLOAD:]
  - found (1 byte): 0=não encontrado, 1=encontrado
  Se found=1:
    - timestamp (8 bytes, float64)
    - status (1 byte)
    - x (4 bytes, float32)
    - y (4 bytes, float32)
    - battery (4 bytes, float32)
    - velocity (4 bytes, float32)
    - temperature (4 bytes, float32)
    - has_mission (1 byte)
    Se has_mission=1:
      - mission_id_len (1 byte)
      - mission_id (N bytes)
      - progress (4 bytes, float32)
```

---

### **3. GET_TELEMETRY_HISTORY (0x12)**
Histórico de telemetria de um rover (últimos N registos).

**Request:**
```
[HEADER com msg_type=0x12]
[PAYLOAD:]
  - rover_id_len (1 byte)
  - rover_id (N bytes, string)
  - limit (2 bytes, uint16): máximo de registos
```

**Response:**
```
[HEADER: 16 bytes]
[PAYLOAD:]
  - count (2 bytes, uint16): número de registos retornados
  Para cada registo:
    - timestamp (8 bytes, float64)
    - battery (4 bytes, float32)
    - x (4 bytes, float32)
    - y (4 bytes, float32)
    - progress (4 bytes, float32)
```

---

### **4. LIST_MISSIONS (0x13)**
Lista todas as missões (ativas, completas, falhadas).

**Request:** `[HEADER com msg_type=0x13]` (sem payload)

**Response:**
```
[HEADER: 16 bytes]
[PAYLOAD:]
  - num_missions (2 bytes, uint16)
  Para cada missão:
    - mission_id_len (1 byte)
    - mission_id (N bytes, string)
    - mission_type (1 byte): 0=COLLECT, 1=EXPLORE, 2=TRANSPORT, 3=REPAIR
    - rover_id_len (1 byte)
    - rover_id (N bytes, string)
    - status (1 byte): 0=PENDING, 1=IN_PROGRESS, 2=COMPLETED, 3=FAILED
    - progress (4 bytes, float32)
    - started_at (8 bytes, float64)
    - target_x (4 bytes, float32)
    - target_y (4 bytes, float32)
```

---

### **5. GET_STATUS (0x14)**
Estado geral do sistema.

**Request:** `[HEADER com msg_type=0x14]` (sem payload)

**Response:**
```
[HEADER: 16 bytes]
[PAYLOAD:]
  - ml_server_active (1 byte): 0=inativo, 1=ativo
  - ml_server_port (2 bytes, uint16)
  - ts_server_active (1 byte): 0=inativo, 1=ativo
  - ts_server_port (2 bytes, uint16)
  - api_server_active (1 byte): 0=inativo, 1=ativo
  - api_server_port (2 bytes, uint16)
  - rovers_online (2 bytes, uint16)
  - missions_active (2 bytes, uint16)
  - missions_completed (2 bytes, uint16)
  - telemetry_received (4 bytes, uint32)
  - timestamp (8 bytes, float64)
```

---

## 📦 **Estrutura de Ficheiros**

```
nave-mae/
├── api_server_binary.py       # Servidor TCP binário (port 8080)
├── ml_Server_binary.py        # (já existe - MissionLink UDP)
├── ts_Server_binary.py        # (já existe - TelemetryStream TCP)
└── mission_manager.py         # (já existe)

ground-control/
├── gc_client_binary.py        # Cliente TCP binário para consultar API
└── gc_dashboard.py            # (OPCIONAL) Dashboard em tempo real
```

---

## 🛠️ **Tecnologias**

### **API Server:**
- **Python `socket`** (TCP Server, stdlib - sem dependências) ✅
- **Python `struct`** (codificação/descodificação binária)
- **Python `threading`** (múltiplos clientes simultâneos)
- CRC32 para validação de integridade

### **Ground Control:**
- **Python `socket`** (TCP Client, stdlib - sem dependências)
- **Python `struct`** (codificação/descodificação binária)
- CRC32 para validação de integridade

---

## 🔧 **Implementação - Passos**

### **Passo 1: API Server - Acesso Direto aos Dados**

O API Server acede **diretamente** aos dados dos servidores ML e TS (memória partilhada):

```python
# api_server_binary.py
import socket
import struct
import threading
from ml_Server_binary import MissionLinkServer
from ts_Server_binary import TelemetryServer

class APIServer:
    def __init__(self, host, port, ml_server, ts_server):
        self.host = host
        self.port = port
        self.ml_server = ml_server  # Referência ao MissionLink
        self.ts_server = ts_server  # Referência ao TelemetryStream
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    def handle_list_rovers(self):
        """Retorna lista de rovers do ML Server"""
        rovers = self.ml_server.rovers  # Acesso direto
        # Codificar em binário...
    
    def handle_get_telemetry(self, rover_id):
        """Retorna telemetria do TS Server"""
        with self.ts_server.telemetry_lock:
            telem = self.ts_server.rover_telemetry.get(rover_id)
        # Codificar em binário...
```

⚠️ **Nota:** Não há ficheiros JSON! O API Server lê diretamente da memória dos servidores ML/TS.

### **Passo 2: API Server (`nave-mae/api_server_binary.py`)**

```python
import socket
import struct
import threading
import time

# MSG_TYPES
LIST_ROVERS = 0x10
GET_TELEMETRY = 0x11
GET_TELEMETRY_HISTORY = 0x12
LIST_MISSIONS = 0x13
GET_STATUS = 0x14

class APIServer:
    def __init__(self, host, port, ml_server, ts_server):
        self.host = host
        self.port = port
        self.ml_server = ml_server
        self.ts_server = ts_server
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.running = False
    
    def start(self):
        self.sock.bind((self.host, self.port))
        self.sock.listen(5)
        self.running = True
        print(f"✅ API Server TCP escutando em {self.host}:{self.port}")
        
        while self.running:
            try:
                client_sock, addr = self.sock.accept()
                thread = threading.Thread(target=self.handle_client, args=(client_sock, addr))
                thread.daemon = True
                thread.start()
            except Exception as e:
                if self.running:
                    print(f"❌ Erro ao aceitar cliente: {e}")
    
    def handle_client(self, client_sock, addr):
        try:
            # Ler header (16 bytes)
            header = client_sock.recv(16)
            if len(header) < 16:
                return
            
            magic, msg_type, payload_len, checksum = struct.unpack('>I B H I 5x', header)
            
            if magic != 0x4343434D:  # "CCCM"
                return
            
            # Ler payload
            payload = b''
            if payload_len > 0:
                payload = client_sock.recv(payload_len)
            
            # Processar comando
            if msg_type == LIST_ROVERS:
                response = self.handle_list_rovers()
            elif msg_type == GET_TELEMETRY:
                response = self.handle_get_telemetry(payload)
            elif msg_type == GET_STATUS:
                response = self.handle_get_status()
            else:
                response = self.encode_error("Comando desconhecido")
            
            client_sock.sendall(response)
        except Exception as e:
            print(f"❌ Erro ao processar cliente {addr}: {e}")
        finally:
            client_sock.close()
    
    def handle_list_rovers(self):
        """Retorna lista de rovers (msg_type=0x10)"""
        rovers = self.ml_server.rovers
        num_rovers = len(rovers)
        
        payload = struct.pack('>B', num_rovers)
        
        for rover_id, info in rovers.items():
            rover_id_bytes = rover_id.encode('utf-8')
            payload += struct.pack('>B', len(rover_id_bytes))
            payload += rover_id_bytes
            payload += struct.pack('>B', info.get('status', 0))
            payload += struct.pack('>d', info.get('last_seen', 0.0))
            # ...
        
        return self.encode_response(LIST_ROVERS, payload)
```

### **Passo 3: Ground Control (`ground-control/gc_client_binary.py`)**

```python
import socket
import struct
import sys
import time

API_HOST = "127.0.0.1"
API_PORT = 8080

LIST_ROVERS = 0x10
GET_TELEMETRY = 0x11
GET_TELEMETRY_HISTORY = 0x12
LIST_MISSIONS = 0x13
GET_STATUS = 0x14

def send_request(msg_type, payload=b''):
    """Envia requisição binária para API Server"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((API_HOST, API_PORT))
        
        # Construir header
        magic = 0x4343434D  # "CCCM"
        payload_len = len(payload)
        checksum = 0  # Simplificado (calcular CRC32 em produção)
        
        header = struct.pack('>I B H I 5x', magic, msg_type, payload_len, checksum)
        
        # Enviar request
        sock.sendall(header + payload)
        
        # Receber response
        response_header = sock.recv(16)
        if len(response_header) < 16:
            return None
        
        magic, resp_type, resp_len, checksum = struct.unpack('>I B H I 5x', response_header)
        
        response_payload = b''
        if resp_len > 0:
            response_payload = sock.recv(resp_len)
        
        sock.close()
        return (resp_type, response_payload)
    except Exception as e:
        print(f"❌ Erro: {e}")
        return None

def get_rovers():
    """Listar rovers online"""
    result = send_request(LIST_ROVERS)
    if not result:
        return
    
    resp_type, payload = result
    
    # Descodificar
    offset = 0
    num_rovers = struct.unpack_from('>B', payload, offset)[0]
    offset += 1
    
    print("\n🤖 ROVERS ONLINE:")
    print("=" * 70)
    
    for _ in range(num_rovers):
        rover_id_len = struct.unpack_from('>B', payload, offset)[0]
        offset += 1
        rover_id = payload[offset:offset+rover_id_len].decode('utf-8')
        offset += rover_id_len
        
        status = struct.unpack_from('>B', payload, offset)[0]
        offset += 1
        
        last_seen = struct.unpack_from('>d', payload, offset)[0]
        offset += 8
        
        status_str = ["IDLE", "IN_MISSION", "CHARGING", "ERROR"][status]
        print(f"  {rover_id} - {status_str}")
        print(f"    └─ Last seen: {time.ctime(last_seen)}")

def get_telemetry(rover_id):
    """Obter telemetria de um rover"""
    rover_id_bytes = rover_id.encode('utf-8')
    payload = struct.pack('>B', len(rover_id_bytes)) + rover_id_bytes
    
    result = send_request(GET_TELEMETRY, payload)
    if not result:
        return
    
    resp_type, resp_payload = result
    
    # Descodificar
    offset = 0
    found = struct.unpack_from('>B', resp_payload, offset)[0]
    offset += 1
    
    if not found:
        print(f"❌ Rover {rover_id} não encontrado")
        return
    
    timestamp = struct.unpack_from('>d', resp_payload, offset)[0]
    offset += 8
    status = struct.unpack_from('>B', resp_payload, offset)[0]
    offset += 1
    x, y = struct.unpack_from('>ff', resp_payload, offset)
    offset += 8
    battery, velocity, temperature = struct.unpack_from('>fff', resp_payload, offset)
    offset += 12
    
    print(f"\n📊 TELEMETRIA: {rover_id}")
    print("=" * 70)
    print(f"  Status: {['IDLE', 'IN_MISSION', 'CHARGING', 'ERROR'][status]}")
    print(f"  Bateria: {battery:.1f}%")
    print(f"  Posição: ({x:.1f}, {y:.1f})")
    print(f"  Velocidade: {velocity:.1f} m/s")
    print(f"  Temperatura: {temperature:.1f}°C")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python3 gc_client_binary.py [--rovers | --telemetry <id> | --status]")
        sys.exit(1)
    
    if sys.argv[1] == "--rovers":
        get_rovers()
    elif sys.argv[1] == "--telemetry" and len(sys.argv) > 2:
        get_telemetry(sys.argv[2])
    elif sys.argv[1] == "--status":
        get_status()
    else:
        print("Comando inválido")
```

---

## 📝 **Exemplo de Uso**

### **Terminal 1 - Nave-Mãe (todos os servidores):**
```bash
cd nave-mae

# Iniciar script que lança ML + TS + API em paralelo
python3 start_all_servers.py

# OU lançar manualmente:
python3 ml_Server_binary.py 127.0.0.1 5000 &
python3 ts_Server_binary.py 127.0.0.1 5001 &
python3 api_server_binary.py 127.0.0.1 8080
```

### **Terminal 2 - Rover:**
```bash
cd rover
python3 ml_Client_binary.py R-001 127.0.0.1 5000 5001
```

### **Terminal 3 - Ground Control:**
```bash
cd ground-control
python3 gc_client_binary.py --rovers
python3 gc_client_binary.py --telemetry R-001
python3 gc_client_binary.py --status
```

⚠️ **Nota:** Todos os protocolos são binários:
- MissionLink: UDP binário (port 5000)
- TelemetryStream: TCP binário (port 5001)
- API Observação: TCP binário (port 8080)

---

## 🎯 **Critérios de Sucesso**

- [ ] API Server TCP responde a requests binários
- [ ] Comando LIST_ROVERS (0x10) lista rovers conectados via ML
- [ ] Comando GET_TELEMETRY (0x11) retorna última telemetria do TS
- [ ] Comando GET_STATUS (0x14) retorna estado do sistema
- [ ] Ground Control envia requests binários e descodifica responses
- [ ] Dados atualizados em tempo real (rovers, telemetria)
- [ ] **Protocolo TCP binário com CRC32** (não HTTP/JSON)
- [ ] Múltiplos clientes GC podem conectar simultaneamente

---

## 🧪 **Testes**

### **Teste 1: API Server escuta TCP**
```bash
# Verificar se porta 8080 está aberta
netstat -tuln | grep 8080

# OU
ss -tuln | grep 8080
```

### **Teste 2: Enviar request binário manual (nc + hexdump)**
```bash
# Criar request LIST_ROVERS (0x10) em binário
echo -ne '\x43\x43\x43\x4D\x10\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00' | nc 127.0.0.1 8080 | hexdump -C
```

### **Teste 3: Listar rovers via Ground Control**
```bash
python3 gc_client_binary.py --rovers
# Output esperado:
# 🤖 ROVERS ONLINE:
# ==================================================================
#   R-001 - IN_MISSION
#     └─ Last seen: Sun Nov 24 14:32:10 2025
```

### **Teste 4: Telemetria via Ground Control**
```bash
python3 gc_client_binary.py --telemetry R-001
# Output esperado:
# 📊 TELEMETRIA: R-001
# ==================================================================
#   Status: IN_MISSION
#   Bateria: 82.5%
#   Posição: (3.5, 6.2)
#   Velocidade: 2.3 m/s
#   Temperatura: 25.3°C
```

### **Teste 5: Estado do sistema**
```bash
python3 gc_client_binary.py --status
```

---

## 📊 **Progresso**

- [ ] Adicionar referências ML/TS no `api_server_binary.py` (acesso direto à memória)
- [ ] Criar `api_server_binary.py` (TCP server, 5 comandos binários)
- [ ] Implementar codificação/descodificação binária (struct + CRC32)
- [ ] Criar `gc_client_binary.py` (TCP client binário)
- [ ] Testar comandos com `nc` e `hexdump`
- [ ] Testar integração completa ML+TS+API+GC
- [ ] Criar script `start_all_servers.py` para lançar 3 servidores
- [ ] (OPCIONAL) Dashboard em tempo real

---

**Próxima Ação:** Modificar `ml_Server_binary.py` e `ts_Server_binary.py` para serem importáveis como módulos (permitir acesso direto aos dados sem ficheiros JSON)!
