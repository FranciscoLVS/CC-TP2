# Fase 2 - API de Observação

**Trabalho Prático 2 - Comunicações por Computador**  
**Data:** 29 de Outubro de 2025  
**Fase:** 2 - Design da API de Observação

---

## � Resumo do Documento

Este documento especifica a **API REST HTTP** exposta pela Nave-Mãe na porta 8000 para observação em tempo real. Define **6 endpoints** principais: `GET /rovers` (lista todos rovers), `GET /rovers/{id}` (detalhes de rover), `GET /missions` (lista missões com filtros), `GET /missions/{id}` (detalhes de missão), `GET /telemetry` (últimos dados), `GET /status` (dashboard geral). Todas as respostas em JSON com códigos HTTP standard (200, 404, 400, 500). Inclui implementação Flask completa e cliente Ground Control de exemplo.

**Comandos principais (exemplos curl):**
```bash
curl http://10.0.0.1:8000/api/v1/status          # Dashboard geral
curl http://10.0.0.1:8000/api/v1/rovers          # Listar rovers
curl http://10.0.0.1:8000/api/v1/rovers/R-001    # Rover específico
curl http://10.0.0.1:8000/api/v1/missions?status=ACTIVE   # Missões ativas
curl http://10.0.0.1:8000/api/v1/telemetry?limit=10       # Telemetria
```

---

## �📋 Visão Geral

A **API de Observação** é uma interface HTTP REST exposta pela **Nave-Mãe** que permite ao **Ground Control** (e outros sistemas) consultar o estado da missão em tempo real.

**Conforme enunciado (Secção 6.1):**
> "A Nave-Mãe deve expor uma API de Observação, acessível por outros nós da rede, permitindo consultar o estado atual do sistema em tempo real."

---

## 🌐 Tecnologia Escolhida

### HTTP REST (Opção Simples)
- ✅ **Fácil de implementar:** Flask/FastAPI em Python
- ✅ **Universalmente compatível:** Qualquer cliente HTTP
- ✅ **Stateless:** Não requer gestão de conexões
- ✅ **Debugável:** curl, Postman, browser

### WebSockets (Opcional - Fase 5/6)
- Real-time push de dados
- Reduz polling constante
- Mais complexo de implementar

**Decisão:** Começar com **HTTP REST** (Fase 2-4), adicionar WebSockets depois (Fase 5-6).

---

## 🔌 Endpoints da API

### Base URL
```
http://10.0.0.1:8000/api/v1
```

### 1. **GET /rovers**
**Descrição:** Lista todos os rovers conhecidos e seu estado atual

**Resposta:**
```json
{
  "rovers": [
    {
      "rover_id": "R-001",
      "status": "IN_MISSION",
      "battery": 85,
      "position": {"x": 120.5, "y": 230.7, "z": 10.2},
      "velocity": 1.2,
      "current_mission": "M-001",
      "last_update": 1729533720,
      "connection": "ACTIVE"
    },
    {
      "rover_id": "R-002",
      "status": "IDLE",
      "battery": 92,
      "position": {"x": 50.0, "y": 100.0, "z": 5.0},
      "velocity": 0.0,
      "current_mission": null,
      "last_update": 1729533680,
      "connection": "ACTIVE"
    },
    {
      "rover_id": "R-003",
      "status": "CHARGING",
      "battery": 45,
      "position": {"x": 0.0, "y": 0.0, "z": 0.0},
      "velocity": 0.0,
      "current_mission": null,
      "last_update": 1729533700,
      "connection": "LOST"
    }
  ],
  "total": 3,
  "active": 2,
  "timestamp": 1729533740
}
```

**Códigos de Estado:**
- `200 OK` - Sucesso
- `500 Internal Server Error` - Erro no servidor

---

### 2. **GET /rovers/{rover_id}**
**Descrição:** Detalhes de um rover específico

**Exemplo:** `GET /api/v1/rovers/R-001`

**Resposta:**
```json
{
  "rover_id": "R-001",
  "status": "IN_MISSION",
  "battery": 85,
  "position": {"x": 120.5, "y": 230.7, "z": 10.2},
  "velocity": 1.2,
  "current_mission": {
    "mission_id": "M-001",
    "type": "CAPTURE_IMAGE",
    "progress": 65,
    "start_time": 1729532000,
    "estimated_completion": 1729533800
  },
  "telemetry_history": [
    {
      "timestamp": 1729533720,
      "battery": 85,
      "position": {"x": 120.5, "y": 230.7, "z": 10.2},
      "velocity": 1.2
    },
    {
      "timestamp": 1729533600,
      "battery": 87,
      "position": {"x": 115.0, "y": 225.0, "z": 10.0},
      "velocity": 1.3
    }
  ],
  "connection": "ACTIVE",
  "last_update": 1729533720
}
```

**Códigos de Estado:**
- `200 OK` - Rover encontrado
- `404 Not Found` - Rover não existe
- `500 Internal Server Error` - Erro no servidor

---

### 3. **GET /missions**
**Descrição:** Lista todas as missões (ativas, concluídas, pendentes)

**Parâmetros de Query (opcionais):**
- `status` - Filtrar por estado: `PENDING`, `ACTIVE`, `COMPLETED`, `FAILED`
- `rover_id` - Filtrar por rover específico

**Exemplo:** `GET /api/v1/missions?status=ACTIVE`

**Resposta:**
```json
{
  "missions": [
    {
      "mission_id": "M-001",
      "type": "CAPTURE_IMAGE",
      "assigned_to": "R-001",
      "status": "ACTIVE",
      "progress": 65,
      "area": {"x1": 100.0, "y1": 200.0, "x2": 150.0, "y2": 250.0},
      "task": {"resolution": "HIGH", "num_photos": 3},
      "duration": 1800,
      "start_time": 1729532000,
      "estimated_completion": 1729533800,
      "updates_count": 4
    },
    {
      "mission_id": "M-002",
      "type": "COLLECT_SAMPLE",
      "assigned_to": null,
      "status": "PENDING",
      "progress": 0,
      "area": {"x1": 200.0, "y1": 300.0, "x2": 250.0, "y2": 350.0},
      "task": {"sample_type": "ROCK", "quantity": 2},
      "duration": 2400,
      "start_time": null,
      "estimated_completion": null,
      "updates_count": 0
    }
  ],
  "total": 2,
  "active": 1,
  "completed": 0,
  "pending": 1,
  "failed": 0,
  "timestamp": 1729533740
}
```

**Códigos de Estado:**
- `200 OK` - Sucesso
- `400 Bad Request` - Parâmetro inválido
- `500 Internal Server Error` - Erro no servidor

---

### 4. **GET /missions/{mission_id}**
**Descrição:** Detalhes de uma missão específica

**Exemplo:** `GET /api/v1/missions/M-001`

**Resposta:**
```json
{
  "mission_id": "M-001",
  "type": "CAPTURE_IMAGE",
  "assigned_to": "R-001",
  "status": "ACTIVE",
  "progress": 65,
  "area": {"x1": 100.0, "y1": 200.0, "x2": 150.0, "y2": 250.0},
  "task": {"resolution": "HIGH", "num_photos": 3},
  "duration": 1800,
  "update_interval": 120,
  "start_time": 1729532000,
  "estimated_completion": 1729533800,
  "updates": [
    {
      "timestamp": 1729533720,
      "progress": 65,
      "rover_status": "IN_MISSION",
      "rover_battery": 85
    },
    {
      "timestamp": 1729533600,
      "progress": 50,
      "rover_status": "IN_MISSION",
      "rover_battery": 87
    },
    {
      "timestamp": 1729533480,
      "progress": 35,
      "rover_status": "IN_MISSION",
      "rover_battery": 89
    }
  ],
  "updates_count": 4
}
```

**Códigos de Estado:**
- `200 OK` - Missão encontrada
- `404 Not Found` - Missão não existe
- `500 Internal Server Error` - Erro no servidor

---

### 5. **GET /telemetry**
**Descrição:** Últimos dados de telemetria de todos os rovers

**Parâmetros de Query (opcionais):**
- `rover_id` - Filtrar por rover específico
- `limit` - Número máximo de entradas (padrão: 10)

**Exemplo:** `GET /api/v1/telemetry?limit=5`

**Resposta:**
```json
{
  "telemetry": [
    {
      "rover_id": "R-001",
      "timestamp": 1729533720,
      "battery": 85,
      "position": {"x": 120.5, "y": 230.7, "z": 10.2},
      "velocity": 1.2,
      "status": "IN_MISSION"
    },
    {
      "rover_id": "R-002",
      "timestamp": 1729533680,
      "battery": 92,
      "position": {"x": 50.0, "y": 100.0, "z": 5.0},
      "velocity": 0.0,
      "status": "IDLE"
    },
    {
      "rover_id": "R-001",
      "timestamp": 1729533600,
      "battery": 87,
      "position": {"x": 115.0, "y": 225.0, "z": 10.0},
      "velocity": 1.3,
      "status": "IN_MISSION"
    }
  ],
  "total": 3,
  "timestamp": 1729533740
}
```

**Códigos de Estado:**
- `200 OK` - Sucesso
- `400 Bad Request` - Parâmetro inválido
- `500 Internal Server Error` - Erro no servidor

---

### 6. **GET /status**
**Descrição:** Visão geral do sistema (dashboard)

**Resposta:**
```json
{
  "system": {
    "status": "OPERATIONAL",
    "uptime": 3600,
    "start_time": 1729530140
  },
  "rovers": {
    "total": 4,
    "active": 3,
    "idle": 1,
    "in_mission": 2,
    "charging": 0,
    "error": 0,
    "lost_connection": 1
  },
  "missions": {
    "total": 5,
    "pending": 2,
    "active": 2,
    "completed": 1,
    "failed": 0
  },
  "protocols": {
    "ml_server": {
      "status": "RUNNING",
      "port": 5000,
      "messages_sent": 145,
      "messages_received": 132
    },
    "ts_server": {
      "status": "RUNNING",
      "port": 6000,
      "connections": 3,
      "telemetry_received": 287
    }
  },
  "timestamp": 1729533740
}
```

**Códigos de Estado:**
- `200 OK` - Sucesso
- `500 Internal Server Error` - Erro no servidor

---

## 🔒 Segurança (Opcional - Fase 5/6)

Para simplificar, **Fase 2-4 não usa autenticação**.

**Melhorias futuras:**
- API Key em header (`X-API-Key`)
- Basic Authentication
- Rate limiting
- HTTPS (TLS)

---

## 📊 Formato de Resposta Padrão

### Sucesso
```json
{
  "data": { ... },
  "timestamp": 1729533740
}
```

### Erro
```json
{
  "error": {
    "code": 404,
    "message": "Rover R-999 not found",
    "timestamp": 1729533740
  }
}
```

---

## 💻 Exemplo de Implementação (Flask)

### Servidor API (nave-mae/api_server.py)

```python
from flask import Flask, jsonify, request
from flask_cors import CORS
import threading

app = Flask(__name__)
CORS(app)  # Permitir acesso do Ground Control

# Estado partilhado com ML e TS servers
class SystemState:
    def __init__(self):
        self.rovers = {}       # {rover_id: rover_data}
        self.missions = {}     # {mission_id: mission_data}
        self.telemetry = []    # Lista de telemetria
        self.lock = threading.Lock()

state = SystemState()

@app.route('/api/v1/rovers', methods=['GET'])
def get_rovers():
    """Lista todos os rovers"""
    with state.lock:
        rovers_list = list(state.rovers.values())
    
    return jsonify({
        "rovers": rovers_list,
        "total": len(rovers_list),
        "active": sum(1 for r in rovers_list if r.get("connection") == "ACTIVE"),
        "timestamp": int(time.time())
    })

@app.route('/api/v1/rovers/<rover_id>', methods=['GET'])
def get_rover(rover_id):
    """Detalhes de um rover"""
    with state.lock:
        rover = state.rovers.get(rover_id)
    
    if not rover:
        return jsonify({
            "error": {
                "code": 404,
                "message": f"Rover {rover_id} not found",
                "timestamp": int(time.time())
            }
        }), 404
    
    return jsonify(rover)

@app.route('/api/v1/missions', methods=['GET'])
def get_missions():
    """Lista todas as missões"""
    status_filter = request.args.get('status')
    rover_filter = request.args.get('rover_id')
    
    with state.lock:
        missions_list = list(state.missions.values())
    
    # Aplicar filtros
    if status_filter:
        missions_list = [m for m in missions_list if m.get("status") == status_filter]
    
    if rover_filter:
        missions_list = [m for m in missions_list if m.get("assigned_to") == rover_filter]
    
    return jsonify({
        "missions": missions_list,
        "total": len(missions_list),
        "active": sum(1 for m in missions_list if m.get("status") == "ACTIVE"),
        "completed": sum(1 for m in missions_list if m.get("status") == "COMPLETED"),
        "pending": sum(1 for m in missions_list if m.get("status") == "PENDING"),
        "failed": sum(1 for m in missions_list if m.get("status") == "FAILED"),
        "timestamp": int(time.time())
    })

@app.route('/api/v1/missions/<mission_id>', methods=['GET'])
def get_mission(mission_id):
    """Detalhes de uma missão"""
    with state.lock:
        mission = state.missions.get(mission_id)
    
    if not mission:
        return jsonify({
            "error": {
                "code": 404,
                "message": f"Mission {mission_id} not found",
                "timestamp": int(time.time())
            }
        }), 404
    
    return jsonify(mission)

@app.route('/api/v1/telemetry', methods=['GET'])
def get_telemetry():
    """Últimos dados de telemetria"""
    rover_filter = request.args.get('rover_id')
    limit = int(request.args.get('limit', 10))
    
    with state.lock:
        telemetry_list = list(state.telemetry)
    
    # Aplicar filtro de rover
    if rover_filter:
        telemetry_list = [t for t in telemetry_list if t.get("rover_id") == rover_filter]
    
    # Ordenar por timestamp (mais recente primeiro)
    telemetry_list.sort(key=lambda x: x.get("timestamp", 0), reverse=True)
    
    # Limitar resultados
    telemetry_list = telemetry_list[:limit]
    
    return jsonify({
        "telemetry": telemetry_list,
        "total": len(telemetry_list),
        "timestamp": int(time.time())
    })

@app.route('/api/v1/status', methods=['GET'])
def get_status():
    """Visão geral do sistema"""
    with state.lock:
        rovers_list = list(state.rovers.values())
        missions_list = list(state.missions.values())
    
    return jsonify({
        "system": {
            "status": "OPERATIONAL",
            "uptime": int(time.time() - state.start_time),
            "start_time": state.start_time
        },
        "rovers": {
            "total": len(rovers_list),
            "active": sum(1 for r in rovers_list if r.get("connection") == "ACTIVE"),
            "idle": sum(1 for r in rovers_list if r.get("status") == "IDLE"),
            "in_mission": sum(1 for r in rovers_list if r.get("status") == "IN_MISSION"),
            "charging": sum(1 for r in rovers_list if r.get("status") == "CHARGING"),
            "error": sum(1 for r in rovers_list if r.get("status") == "ERROR"),
            "lost_connection": sum(1 for r in rovers_list if r.get("connection") == "LOST")
        },
        "missions": {
            "total": len(missions_list),
            "pending": sum(1 for m in missions_list if m.get("status") == "PENDING"),
            "active": sum(1 for m in missions_list if m.get("status") == "ACTIVE"),
            "completed": sum(1 for m in missions_list if m.get("status") == "COMPLETED"),
            "failed": sum(1 for m in missions_list if m.get("status") == "FAILED")
        },
        "protocols": {
            "ml_server": state.ml_status,
            "ts_server": state.ts_status
        },
        "timestamp": int(time.time())
    })

def run_api_server(shared_state, port=8000):
    """Executar servidor API em thread separada"""
    global state
    state = shared_state
    app.run(host='0.0.0.0', port=port, debug=False)
```

---

## 🖥️ Cliente Ground Control

### Exemplo Simples (Python)

```python
import requests
import time
import os

API_BASE = "http://10.0.0.1:8000/api/v1"

def clear_screen():
    os.system('clear' if os.name != 'nt' else 'cls')

def display_status():
    """Dashboard simples no terminal"""
    while True:
        clear_screen()
        
        # Buscar status geral
        resp = requests.get(f"{API_BASE}/status")
        data = resp.json()
        
        print("=" * 60)
        print(" GROUND CONTROL - MISSION OVERVIEW ".center(60))
        print("=" * 60)
        print()
        
        # Sistema
        print("SYSTEM STATUS:")
        print(f"  Uptime: {data['system']['uptime']}s")
        print(f"  Status: {data['system']['status']}")
        print()
        
        # Rovers
        print("ROVERS:")
        print(f"  Total: {data['rovers']['total']}")
        print(f"  Active: {data['rovers']['active']}")
        print(f"  In Mission: {data['rovers']['in_mission']}")
        print(f"  Idle: {data['rovers']['idle']}")
        print()
        
        # Missões
        print("MISSIONS:")
        print(f"  Total: {data['missions']['total']}")
        print(f"  Active: {data['missions']['active']}")
        print(f"  Pending: {data['missions']['pending']}")
        print(f"  Completed: {data['missions']['completed']}")
        print()
        
        # Rovers individuais
        resp = requests.get(f"{API_BASE}/rovers")
        rovers = resp.json()['rovers']
        
        print("ROVER DETAILS:")
        for rover in rovers:
            print(f"  {rover['rover_id']}:")
            print(f"    Status: {rover['status']}")
            print(f"    Battery: {rover['battery']}%")
            print(f"    Position: ({rover['position']['x']:.1f}, {rover['position']['y']:.1f})")
            print(f"    Mission: {rover['current_mission'] or 'None'}")
            print()
        
        print("=" * 60)
        print(f"Last update: {time.strftime('%H:%M:%S')}")
        print("Press Ctrl+C to exit")
        
        time.sleep(2)  # Atualizar a cada 2 segundos

if __name__ == "__main__":
    try:
        display_status()
    except KeyboardInterrupt:
        print("\nShutting down Ground Control...")
```

---

## 🧪 Testar a API

### Com curl

```bash
# Status geral
curl http://10.0.0.1:8000/api/v1/status

# Listar rovers
curl http://10.0.0.1:8000/api/v1/rovers

# Detalhes de rover específico
curl http://10.0.0.1:8000/api/v1/rovers/R-001

# Listar missões ativas
curl http://10.0.0.1:8000/api/v1/missions?status=ACTIVE

# Última telemetria
curl http://10.0.0.1:8000/api/v1/telemetry?limit=5
```

### Com Python requests

```python
import requests

# Status geral
resp = requests.get("http://10.0.0.1:8000/api/v1/status")
print(resp.json())

# Rover específico
resp = requests.get("http://10.0.0.1:8000/api/v1/rovers/R-001")
rover = resp.json()
print(f"Rover {rover['rover_id']} - Battery: {rover['battery']}%")
```

---

## 📦 Dependências

```bash
pip install flask flask-cors requests
```

---

## 🔄 Integração com ML e TS

A API deve aceder ao **estado partilhado** mantido pelos servidores ML e TS:

```python
# Estrutura de dados partilhada
class SharedState:
    def __init__(self):
        self.rovers = {}
        self.missions = {}
        self.telemetry = []
        self.lock = threading.Lock()
        self.start_time = time.time()
        self.ml_status = {"status": "RUNNING", "port": 5000, ...}
        self.ts_status = {"status": "RUNNING", "port": 6000, ...}

# Criar estado partilhado
state = SharedState()

# Iniciar servidores em threads separadas
ml_thread = threading.Thread(target=run_ml_server, args=(state,))
ts_thread = threading.Thread(target=run_ts_server, args=(state,))
api_thread = threading.Thread(target=run_api_server, args=(state,))

ml_thread.start()
ts_thread.start()
api_thread.start()
```

---

## 🛠️ Próximos Passos

**Fase 2 (Design) - COMPLETO:**
- ✅ 6 endpoints REST definidos
- ✅ Formato JSON de todas as respostas
- ✅ Códigos de estado HTTP
- ✅ Exemplo de implementação Flask
- ✅ Exemplo de cliente Ground Control

**Fase 5 (Implementação):**
- Implementar `api_server.py` completo
- Criar `ground_control.py` com interface de terminal
- Testar com topologia CORE
- (Opcional) Adicionar WebSockets para real-time

---

**Última Atualização:** 29 de Outubro de 2025
