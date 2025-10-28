# Definição de Missões e Telemetria

**Trabalho Prático 2 - Comunicações por Computador**  
**Data:** 28 de Outubro de 2025

---

## 🎯 Tipos de Missões

### 1. Captura de Imagens (CAPTURE_IMAGE) 📸

**Descrição:** Rover fotografa uma área específica do planeta

**Campos obrigatórios:**
- `mission_id`: identificador único (ex: "M-001")
- `mission_type`: "CAPTURE_IMAGE"
- `area`: coordenadas {"x1", "y1", "x2", "y2"}
- `task_details`:
  - `resolution`: "HIGH" | "MEDIUM" | "LOW"
  - `num_photos`: número inteiro
- `duration`: tempo máximo em segundos
- `update_interval`: frequência de updates em segundos

**Exemplo JSON:**
```json
{
  "mission_id": "M-001",
  "type": "CAPTURE_IMAGE",
  "area": {
    "x1": 100.0,
    "y1": 200.0,
    "x2": 150.0,
    "y2": 250.0
  },
  "task": {
    "resolution": "HIGH",
    "num_photos": 3
  },
  "duration": 1800,
  "update_interval": 120
}
```

---

### 2. Recolha de Amostras (COLLECT_SAMPLE) 🪨

**Descrição:** Rover recolhe amostras geológicas de uma área

**Campos obrigatórios:**
- `mission_id`: identificador único
- `mission_type`: "COLLECT_SAMPLE"
- `area`: coordenadas da zona
- `task_details`:
  - `sample_type`: "ROCK" | "SOIL" | "ICE"
  - `quantity`: número de amostras
- `duration`: tempo máximo
- `update_interval`: frequência de updates

**Exemplo JSON:**
```json
{
  "mission_id": "M-002",
  "type": "COLLECT_SAMPLE",
  "area": {
    "x1": 300.0,
    "y1": 400.0,
    "x2": 310.0,
    "y2": 410.0
  },
  "task": {
    "sample_type": "ROCK",
    "quantity": 2
  },
  "duration": 2400,
  "update_interval": 180
}
```

---

### 3. Análise Científica (SCIENTIFIC_ANALYSIS) 🔬

**Descrição:** Rover analisa composição do solo/atmosfera

**Campos obrigatórios:**
- `mission_id`: identificador único
- `mission_type`: "SCIENTIFIC_ANALYSIS"
- `area`: coordenadas
- `task_details`:
  - `analysis_type`: "SOIL" | "ATMOSPHERE" | "RADIATION"
  - `measurements`: número de medições
- `duration`: tempo máximo
- `update_interval`: frequência

**Exemplo JSON:**
```json
{
  "mission_id": "M-003",
  "type": "SCIENTIFIC_ANALYSIS",
  "area": {
    "x1": 500.0,
    "y1": 600.0,
    "x2": 520.0,
    "y2": 620.0
  },
  "task": {
    "analysis_type": "SOIL",
    "measurements": 5
  },
  "duration": 3600,
  "update_interval": 300
}
```

---

### 4. Patrulha/Exploração (PATROL) 🗺️

**Descrição:** Rover explora área desconhecida seguindo waypoints

**Campos obrigatórios:**
- `mission_id`: identificador único
- `mission_type`: "PATROL"
- `area`: zona a patrulhar
- `task_details`:
  - `waypoints`: lista de coordenadas [[x1,y1], [x2,y2], ...]
  - `speed`: velocidade em m/s
- `duration`: tempo máximo
- `update_interval`: frequência

**Exemplo JSON:**
```json
{
  "mission_id": "M-004",
  "type": "PATROL",
  "area": {
    "x1": 0.0,
    "y1": 0.0,
    "x2": 1000.0,
    "y2": 1000.0
  },
  "task": {
    "waypoints": [[100,100], [200,200], [300,150]],
    "speed": 1.5
  },
  "duration": 5400,
  "update_interval": 240
}
```

---

## 📡 Telemetria do Rover

### Telemetria Mínima (Obrigatória - Fase 4)

**Campos conforme enunciado (Secção 4):**

```json
{
  "rover_id": "R-001",
  "timestamp": 1729533600,
  "position": {
    "x": 125.5,
    "y": 230.8,
    "z": 45.2
  },
  "status": "IN_MISSION"
}
```

**Estados possíveis:**
- `IDLE`: Rover parado, sem missão
- `IN_MISSION`: A executar missão
- `CHARGING`: A carregar bateria
- `ERROR`: Erro detectado
- `RETURNING`: A regressar à base

---

### Telemetria Recomendada (Fase 5)

**Adicionar campos úteis:**

```json
{
  "rover_id": "R-001",
  "timestamp": 1729533600,
  
  "position": {"x": 125.5, "y": 230.8, "z": 45.2},
  "status": "IN_MISSION",
  
  "battery": 75.5,
  "velocity": 1.5,
  "heading": 45,
  "temperature": -20,
  "mission_progress": 35,
  "current_mission": "M-001"
}
```

---

### Telemetria Completa (Opcional - Fase 6)

**Todos os dados disponíveis:**

```json
{
  "rover_id": "R-002",
  "timestamp": 1729533600,
  
  "position": {"x": 300.2, "y": 450.1, "z": 52.0},
  "velocity": 2.1,
  "heading": 180,
  
  "status": "IN_MISSION",
  "battery": 68.3,
  "temperature_internal": 25,
  "temperature_external": -35,
  
  "current_mission": "M-002",
  "mission_progress": 50,
  "mission_eta": 900,
  
  "sensors": {
    "camera_status": "ACTIVE",
    "drill_status": "IDLE",
    "spectrometer_status": "ACTIVE"
  },
  
  "signal_strength": -45,
  "last_contact": 1729533580,
  
  "warnings": ["LOW_BATTERY"],
  "errors": []
}
```

---

## 🔄 Fluxo de Comunicação

### MissionLink (ML) - UDP

#### 1. Rover solicita missão
```
Rover → Nave-Mãe: REQUEST_MISSION
```

#### 2. Nave-Mãe atribui missão
```
Nave-Mãe → Rover: MISSION_ASSIGNMENT
Rover → Nave-Mãe: ACK
```

#### 3. Rover envia updates periódicos
```
Rover → Nave-Mãe: MISSION_UPDATE (a cada update_interval)
Nave-Mãe → Rover: ACK
```

#### 4. Rover conclui missão
```
Rover → Nave-Mãe: MISSION_COMPLETE
Nave-Mãe → Rover: ACK
```

---

### TelemetryStream (TS) - TCP

```
Rover → Nave-Mãe: Estabelecer conexão TCP
Loop {
  Rover → Nave-Mãe: Telemetria (a cada X segundos)
}
```

**Frequência sugerida:** 5-10 segundos

---

## 📋 Estrutura de Mensagens ML (UDP)

### REQUEST_MISSION
```json
{
  "type": "REQUEST_MISSION",
  "rover_id": "R-001",
  "seq_num": 1,
  "timestamp": 1729533600
}
```

### MISSION_ASSIGNMENT
```json
{
  "type": "MISSION_ASSIGNMENT",
  "seq_num": 1,
  "mission": { /* Missão completa */ },
  "checksum": "abc123"
}
```

### MISSION_UPDATE
```json
{
  "type": "MISSION_UPDATE",
  "rover_id": "R-001",
  "mission_id": "M-001",
  "progress": 25,
  "seq_num": 2,
  "timestamp": 1729533720,
  "checksum": "def456"
}
```

### MISSION_COMPLETE
```json
{
  "type": "MISSION_COMPLETE",
  "rover_id": "R-001",
  "mission_id": "M-001",
  "seq_num": 15,
  "timestamp": 1729535400,
  "result": "SUCCESS",
  "checksum": "ghi789"
}
```

### ACK
```json
{
  "type": "ACK",
  "seq_num": 1,
  "checksum": "abc123"
}
```

---

## 🎯 Mecanismos de Fiabilidade UDP

**Conforme enunciado (Secção 5.1):**

1. **Números de Sequência:** Cada mensagem tem `seq_num`
2. **ACKs:** Confirmação de receção
3. **Checksum:** Verificação de integridade
4. **Timeouts:** Retransmissão se não receber ACK
5. **Duplicados:** Detetar e descartar mensagens duplicadas

---

## 📊 Simulação do Movimento

**Nota do enunciado (Secção 7):**
> "A topologia configurada no ambiente CORE é totalmente estática. O movimento dos rovers será simulado apenas a nível da aplicação."

**Como simular:**
- Atualizar coordenadas (x, y, z) gradualmente
- Calcular deslocamento com base em `velocity` e `heading`
- Exemplo: `new_x = old_x + velocity * cos(heading) * time_delta`

---

**Última Atualização:** 28 de Outubro de 2025
