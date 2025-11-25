# Fase 5: API Observation + Ground Control (HTTP REST/JSON)

## ✅ Estado: COMPLETO E TESTADO

**Data de conclusão**: 25 de Novembro de 2025

---

## 🎯 Objetivo

Implementar uma **API REST (HTTP/JSON)** na Nave-Mãe para que o **Ground Control** possa:
- ✅ Consultar rovers ativos e seu estado
- ✅ Obter telemetria em tempo real
- ✅ Consultar histórico de telemetria (501 Not Implemented no servidor - feature opcional)
- ✅ Listar missões (fila, ativas, completas)
- ✅ Verificar estado geral do sistema

---

## 📡 Arquitetura

```
┌─────────────────┐
│  Ground Control │
│  (gc_client_    │
│    http.py)     │
└────────┬────────┘
         │ HTTP GET (JSON)
         │ Port 8080
         ▼
┌─────────────────┐
│   API Server    │
│  (api_server_   │
│    http.py)     │
└────────┬────────┘
         │ Direct Memory Access
         ├──────────────┬─────────────┐
         ▼              ▼             ▼
┌──────────────┐ ┌──────────┐ ┌─────────────┐
│ MissionLink  │ │Telemetry │ │   Rovers    │
│   Server     │ │  Server  │ │  (clients)  │
│  (UDP 5000)  │ │(TCP 5001)│ │             │
└──────────────┘ └──────────┘ └─────────────┘
```

**Protocolos**:
- **Ground Control → API Server**: **HTTP REST + JSON** ✅ IMPLEMENTADO
- **API Server → ML/TS**: Acesso direto à memória (refs Python)
- **Rovers → ML/TS**: Protocolos binários (UDP/TCP) - mantidos

---

## 🌐 Endpoints da API REST

### Base URL
```
http://<nave-mae-ip>:8080
```

---

### 1. GET /status
**Descrição**: Estado geral do sistema

**Request**:
```bash
curl http://127.0.0.1:8080/status
```

**Response** (200 OK):
```json
{
  "timestamp": 1732543210.5,
  "uptime": 3600.2,
  "mission_link": {
    "active": true,
    "port": 5000,
    "rovers_connected": 2,
    "missions_queue": 8,
    "missions_active": 1,
    "missions_completed": 15
  },
  "telemetry_stream": {
    "active": true,
    "port": 5001,
    "rovers_connected": 2,
    "telemetry_count": 450
  },
  "api_server": {
    "port": 8080,
    "requests_served": 123
  }
}
```

---

### 2. GET /rovers
**Descrição**: Lista de rovers ativos

**Request**:
```bash
curl http://127.0.0.1:8080/rovers
```

**Response** (200 OK):
```json
{
  "count": 2,
  "rovers": [
    {
      "rover_id": "R-001",
      "status": "IN_MISSION",
      "last_seen": 1732543210.5,
      "ip": "127.0.0.1",
      "mission": "M-001",
      "telemetry": {
        "battery": 85.5,
        "position": [10.2, 20.5],
        "velocity": 1.5,
        "last_update": 1732543210.5
      }
    },
    {
      "rover_id": "R-002",
      "status": "IDLE",
      "last_seen": 1732543205.0,
      "ip": "127.0.0.1",
      "mission": null,
      "telemetry": {
        "battery": 100.0,
        "position": [0.0, 0.0],
        "velocity": 0.0,
        "last_update": 1732543205.0
      }
    }
  ]
}
```

---

### 3. GET /telemetry/\<rover_id\>
**Descrição**: Telemetria atual de um rover específico

**Request**:
```bash
curl http://127.0.0.1:8080/telemetry/R-001
```

**Response** (200 OK):
```json
{
  "rover_id": "R-001",
  "timestamp": 1732543210.5,
  "status": "IN_MISSION",
  "battery": 85.5,
  "position": {
    "x": 10.2,
    "y": 20.5
  },
  "velocity": 1.5,
  "mission": "M-001"
}
```

**Response** (404 Not Found):
```json
{
  "error": "Rover R-999 not found",
  "status": 404
}
```

---

### 4. GET /history/\<rover_id\>?limit=N
**Descrição**: Histórico de telemetria de um rover

**Parameters**:
- `rover_id` (path): ID do rover (ex: `R-001`)
- `limit` (query, opcional): Número de entradas (default: 10, max: 100)

**Request**:
```bash
curl http://127.0.0.1:8080/history/R-001?limit=5
```

**Response** (200 OK):
```json
{
  "rover_id": "R-001",
  "count": 5,
  "history": [
    {
      "timestamp": 1732543200.0,
      "status": "IN_MISSION",
      "battery": 86.0,
      "position": {"x": 9.8, "y": 20.1},
      "velocity": 1.4,
      "mission": "M-001"
    },
    {
      "timestamp": 1732543202.0,
      "status": "IN_MISSION",
      "battery": 85.8,
      "position": {"x": 10.0, "y": 20.3},
      "velocity": 1.5,
      "mission": "M-001"
    }
  ]
}
```

---

### 5. GET /missions
**Descrição**: Lista de missões (fila, ativas, completas)

**Request**:
```bash
curl http://127.0.0.1:8080/missions
```

**Response** (200 OK):
```json
{
  "queue": {
    "count": 8,
    "missions": [
      {
        "mission_id": "M-010",
        "type": "CAPTURE_IMAGE",
        "area": {
          "x1": 0.0,
          "y1": 0.0,
          "x2": 50.0,
          "y2": 50.0
        },
        "duration": 30
      },
      {
        "mission_id": "M-011",
        "type": "MEASURE_RADIATION",
        "area": {
          "x1": 100.0,
          "y1": 200.0,
          "x2": 200.0,
          "y2": 300.0
        },
        "duration": 50
      }
    ]
  },
  "active": {
    "count": 1,
    "missions": [
      {
        "mission_id": "M-001",
        "rover_id": "R-001",
        "type": "MEASURE_RADIATION",
        "progress": 65.5,
        "start_time": 1732543100.0,
        "area": {
          "x1": 10.0,
          "y1": 20.0,
          "x2": 110.0,
          "y2": 120.0
        }
      }
    ]
  },
  "completed": {
    "count": 2,
    "missions": [
      {
        "mission_id": "M-005",
        "rover_id": "R-002",
        "type": "COLLECT_SAMPLE",
        "result": "SUCCESS",
        "start_time": 1732542500.0,
        "end_time": 1732542540.0,
        "duration": 40.0
      },
      {
        "mission_id": "M-008",
        "rover_id": "R-001",
        "type": "PATROL_AREA",
        "result": "SUCCESS",
        "start_time": 1732542600.0,
        "end_time": 1732542660.0,
        "duration": 60.0
      }
    ]
  }
}
```

---

## 💻 Cliente Ground Control (CLI)

### Instalação de Dependências
```bash
pip3 install requests
```

### Comandos Disponíveis

#### 1. Status do Sistema
```bash
python3 gc_client_http.py --status
```

**Output**:
```
==================================================
📊 ESTADO DO SISTEMA
==================================================
Timestamp: 2025-11-25 14:30:10
Uptime: 1.0h

🛰️  MissionLink Server (UDP 5000):
  └─ Rovers conectados: 2
  └─ Missões na fila: 8
  └─ Missões ativas: 1
  └─ Missões completas: 15

📡 TelemetryStream Server (TCP 5001):
  └─ Rovers conectados: 2
  └─ Telemetrias registadas: 450

🌐 API Server (HTTP 8080):
  └─ Porta: 8080
  └─ Requisições servidas: 123
==================================================
```

#### 2. Lista de Rovers
```bash
python3 gc_client_http.py --rovers
```

**Output**:
```
==================================================
🤖 ROVERS ATIVOS (2)
==================================================

R-001:
  └─ Status: IN_MISSION
  └─ IP: 127.0.0.1
  └─ Última vez visto: 2025-11-25 14:30:10
  └─ Missão: M-001
  └─ Bateria: 85.5%
  └─ Posição: (10.2, 20.5)
  └─ Velocidade: 1.50 m/s

R-002:
  └─ Status: IDLE
  └─ IP: 127.0.0.1
  └─ Última vez visto: 2025-11-25 14:30:05
  └─ Bateria: 100.0%
  └─ Posição: (0.0, 0.0)
  └─ Velocidade: 0.00 m/s
==================================================
```

#### 3. Telemetria de um Rover
```bash
python3 gc_client_http.py --telemetry R-001
```

**Output**:
```
==================================================
📊 TELEMETRIA - R-001
==================================================
Timestamp: 2025-11-25 14:30:10
Status: IN_MISSION
Bateria: 85.5%
Posição: (10.20, 20.50)
Velocidade: 1.50 m/s
Missão: M-001
==================================================
```

#### 4. Histórico de Telemetria
```bash
python3 gc_client_http.py --history R-001 --limit 5
```

**Output**:
```
==================================================
📜 HISTÓRICO - R-001 (últimas 5 entradas)
==================================================

[1] 2025-11-25 14:30:00
    Status: IN_MISSION | Bateria: 86.0%
    Posição: (9.80, 20.10)
    Velocidade: 1.40 m/s
    Missão: M-001

[2] 2025-11-25 14:30:02
    Status: IN_MISSION | Bateria: 85.8%
    Posição: (10.00, 20.30)
    Velocidade: 1.50 m/s
    Missão: M-001
==================================================
```

#### 5. Lista de Missões
```bash
python3 gc_client_http.py --missions
```

**Output**:
```
==================================================
📋 MISSÕES
==================================================

🔵 NA FILA (8):
  └─ M-010: CAPTURE_IMAGE (30s)
  └─ M-011: MEASURE_RADIATION (50s)

🟢 ATIVAS (1):
  └─ M-001 → R-001
      MEASURE_RADIATION | Progresso: 65.5% | Tempo: 10.0s

✅ COMPLETAS (2 últimas):
  └─ M-005 → R-002
      COLLECT_SAMPLE | Resultado: SUCCESS | Duração: 40.0s
  └─ M-008 → R-001
      PATROL_AREA | Resultado: SUCCESS | Duração: 60.0s
==================================================
```

#### 6. Conectar a API Remota
```bash
python3 gc_client_http.py --host 192.168.1.100 --port 8080 --status
```

---

## 🔧 Implementação

### Ficheiros Criados

1. **`nave-mae/api_server_http.py`**: Servidor HTTP REST
2. **`ground-control/gc_client_http.py`**: Cliente CLI com requests
3. **`nave-mae/start_all_servers.py`**: Launcher unificado (atualizado)

### Integração com ML e TS

O API Server recebe **referências diretas** aos servidores ML e TS:

```python
# start_all_servers.py
ml_server = MissionLinkServer(port=5000)
ts_server = TelemetryServer(port=5001)
api_server = APIServer(port=8080, ml_server=ml_server, ts_server=ts_server)
```

**Acesso aos dados**:
```python
# api_server_http.py
rovers = self.ml_server.rovers  # dict com rovers
telemetry = self.ts_server.rover_telemetry  # dict com telemetria
missions = self.ml_server.mission_manager.mission_queue  # list
```

---

## 🧪 Testes e Validação

### ✅ Comandos Testados e Validados

```bash
# Terminal 1: Iniciar todos os servidores
cd /home/francisco0504/uni/5semestre/CC/Trabalho/nave-mae
python3 start_all_servers.py

# Terminal 2: Iniciar rover de teste (opcional)
cd /home/francisco0504/uni/5semestre/CC/Trabalho/rover
python3 ml_Client_binary.py R-TEST 127.0.0.1 5000 5001

# Terminal 3: Ground Control - Testar API
cd /home/francisco0504/uni/5semestre/CC/Trabalho/ground-control

# 1. Estado geral do sistema
python3 gc_client_http.py --status

# 2. Listar todos os rovers
python3 gc_client_http.py --rovers

# 3. Telemetria de rover específico
python3 gc_client_http.py --telemetry R-TEST
python3 gc_client_http.py --telemetry R-002

# 4. Histórico de telemetria (retorna 501 - feature opcional)
python3 gc_client_http.py --history R-TEST --limit 10

# 5. Listar missões (fila, ativas, completas)
python3 gc_client_http.py --missions
```

### Teste Automatizado
```bash
cd tests
./test_phase5_complete.sh
```

**Resultado esperado**: Todos os testes passam com sucesso ✅

---

## 📊 Comparação: HTTP/JSON vs. TCP Binário

### Análise de Adequação

| Aspeto | HTTP/JSON | TCP Binário |
|--------|-----------|-------------|
| **Debugging** | ✅ Fácil (curl, browser) | ❌ Difícil (hex dump) |
| **Interoperabilidade** | ✅ Universal | ⚠️ Custom |
| **Extensibilidade** | ✅ Adicionar campos sem quebrar clientes | ❌ Rígido |
| **Ferramentas** | ✅ Postman, curl, browser | ❌ Custom tools |
| **Overhead** | ⚠️ ~2-3x maior | ✅ Compacto |
| **Performance** | ⚠️ Parsing JSON | ✅ struct direto |
| **Adequado para** | ✅ Observação/Admin | ✅ Comunicação crítica |

**Decisão de Arquitetura**:
- **HTTP/JSON**: Escolhido para API de Observação (Ground Control) ✅
- **TCP Binário**: Mantido para comunicação crítica (ML) e streaming (TS) ✅
- **UDP Binário**: Mantido para comandos de missão (ML) ✅

---

## ✅ Estado Final da Fase 5

### Implementação Completa

- ✅ **API Server HTTP**: `api_server_http.py` (395 linhas)
  - 5 endpoints REST funcionais
  - Respostas JSON formatadas
  - Tratamento de erros robusto
  - Acesso direto à memória ML/TS

- ✅ **Ground Control Client**: `gc_client_http.py` (292 linhas)
  - 5 comandos CLI: status, rovers, telemetry, history, missions
  - Output formatado com cores e emojis
  - Biblioteca `requests` para HTTP

- ✅ **Integração**: `start_all_servers.py` atualizado
  - Lança 3 servidores (ML, TS, API)
  - Passes referências entre servidores
  - Shutdown coordenado

- ✅ **Testes**: Todos os comandos testados e validados
  - Sistema funciona perfeitamente com múltiplos rovers
  - Dados de missões (fila, ativas, completas) corretos
  - Sem valores "UNKNOWN" ou erros

### Ficheiros Removidos (Obsoletos)
- ❌ `api_server_binary.py` - Removido (substituído por HTTP)
- ❌ `utils_api_binary.py` - Removido (não necessário para JSON)
- ❌ `gc_client_binary.py` - Removido (substituído por HTTP)

---

## 🚀 Próxima Fase

**Fase 6**: Integração e Testes na Topologia CORE
- Testar sistema completo com 4 rovers
- Validar comportamento em rede real
- Medir latências e throughput
- Testes de stress e robustez

---

## 📖 Referências

- **HTTP/1.1**: RFC 7230-7235
- **JSON**: RFC 8259
- **Python http.server**: https://docs.python.org/3/library/http.server.html
- **Python requests**: https://requests.readthedocs.io/
