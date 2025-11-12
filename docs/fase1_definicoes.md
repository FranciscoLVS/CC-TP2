# Fase 1 - Definições de Missões e Telemetria

**Trabalho Prático 2 - Comunicações por Computador**  
**Data:** 29 de Outubro de 2025  
**Fase:** 1 - Preparação e Ambiente

---

## 📖 Resumo do Documento

Este documento define as **4 missões básicas** que os rovers podem executar (CAPTURE_IMAGE, COLLECT_SAMPLE, MEASURE_RADIATION, NAVIGATE_TO_POINT) e a **estrutura de telemetria** enviada continuamente. Cada missão especifica campos obrigatórios (área, tarefa, duração), exemplos JSON completos e validações. A telemetria inclui ID do rover, posição 3D, estado operacional, bateria (0-100%), velocidade e temperatura interna, formando a base dos protocolos ML e TS.

**Funcionalidades:** Definição completa de dados trocados entre Rover ↔ Nave-Mãe via JSON estruturado.

---

## 🎯 Tipos de Missões (Definição Inicial)

### 1. Captura de Imagens (CAPTURE_IMAGE) 📸

**Descrição:** Rover fotografa uma área específica do planeta

**Campos obrigatórios:**
- `mission_id`: identificador único (ex: "M-001")
- `type`: "CAPTURE_IMAGE"
- `area`: coordenadas da zona objetivo {"x1", "y1", "x2", "y2"}
- `task`: 
  - `resolution`: "HIGH" | "MEDIUM" | "LOW"
  - `num_photos`: número inteiro
- `duration`: tempo máximo em segundos
- `update_interval`: frequência de updates em segundos

**Exemplo:**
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
- `type`: "COLLECT_SAMPLE"
- `area`: coordenadas da zona objetivo
- `task`:
  - `sample_type`: "ROCK" | "SOIL" | "ICE"
  - `quantity`: número de amostras
- `duration`: tempo máximo
- `update_interval`: frequência de updates

**Exemplo:**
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
- `type`: "SCIENTIFIC_ANALYSIS"
- `area`: coordenadas da zona objetivo
- `task`:
  - `analysis_type`: "SOIL" | "ATMOSPHERE" | "RADIATION"
  - `measurements`: número de medições
- `duration`: tempo máximo
- `update_interval`: frequência

**Exemplo:**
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

**Descrição:** Rover explora área seguindo waypoints

**Campos obrigatórios:**
- `mission_id`: identificador único
- `type`: "PATROL"
- `area`: zona a patrulhar
- `task`:
  - `waypoints`: lista de coordenadas [[x1,y1], [x2,y2], ...]
  - `speed`: velocidade em m/s
- `duration`: tempo máximo
- `update_interval`: frequência

**Exemplo:**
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

## 📡 Telemetria Mínima (Obrigatória)

**Conforme enunciado (Secção 4):**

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

### **Estados Possíveis:**
- `IDLE`: Rover parado, sem missão
- `IN_MISSION`: A executar missão
- `CHARGING`: A carregar bateria
- `ERROR`: Erro detectado
- `RETURNING`: A regressar à base

---

## 🔋 Telemetria Completa (Recomendado - Com Extras)

**Adicionar campos `battery`, `velocity` e `temperature` para gestão de energia e monitorização:**

```json
{
  "rover_id": "R-001",
  "timestamp": 1729533600,
  "position": {
    "x": 125.5,
    "y": 230.8,
    "z": 45.2
  },
  "status": "IN_MISSION",
  "battery": 75.5,
  "velocity": 0.5,
  "temperature": 35.2
}
```

### **Campo `battery`:**
- Tipo: `float`
- Range: 0.0 - 100.0 (percentagem)
- Exemplo: `75.5` significa 75.5% de carga

### **Campo `velocity` (EXTRA):**
- Tipo: `float`
- Range: 0.0 - 5.0 (metros por segundo)
- Exemplo: `0.5` significa 0.5 m/s
- `0.0` quando parado (IDLE, CHARGING, ERROR)
- Velocidade atual durante missão ou movimento

### **Campo `temperature` (EXTRA):**
- Tipo: `float`
- Range: 20.0 - 50.0 (graus Celsius)
- Exemplo: `35.2` significa 35.2°C
- Aumenta durante atividade (máx 50°C)
- Arrefece quando IDLE ou CHARGING (mín 20°C)
- Taxa de aquecimento: +0.5°C/s durante missão
- Taxa de arrefecimento: -0.2°C/s (IDLE), -0.3°C/s (CHARGING)

### **Lógica de Bateria Básica:**

```python
# Estados baseados no nível de bateria
if battery >= 50.0:
    battery_state = "OPERATIONAL"    # Normal
elif battery >= 20.0:
    battery_state = "LOW_BATTERY"    # Aviso
elif battery >= 5.0:
    battery_state = "CRITICAL"       # Crítico - regressar para carregar
else:
    battery_state = "EMERGENCY"      # Emergência - desligar sistemas

# Quando carregar?
if battery < 20.0 and status != "IN_MISSION":
    status = "CHARGING"
```

### **Consumo de Bateria:**
- `IN_MISSION`: -5% por hora
- `IDLE`: -1% por hora
- `CHARGING`: +10% por hora (simulação simples)

**Nota:** Sistema avançado de painéis solares e ciclo dia/noite será implementado em fases posteriores (opcional)

---

## 📝 Notas Importantes

### **Campos Extras Implementados:**

| Campo | Tipo | Descrição | Valores |
|-------|------|-----------|---------|
| **`battery`** | `float` | Percentagem de carga da bateria | 0.0 - 100.0 |
| **`velocity`** | `float` | Velocidade atual do rover (m/s) | 0.0 - 5.0 |
| **`temperature`** | `float` | Temperatura interna do rover (°C) | 20.0 - 50.0 |
| **`mission`** | `object` | Info da missão ativa (opcional) | Ver estrutura abaixo |

**Comportamento `velocity`:**
- `0.0`: Rover parado (estados: IDLE, CHARGING, ERROR, ou chegou ao destino)
- `0.5`: Velocidade normal durante movimento/missão (valor do `movement_speed`)
- Atualizada automaticamente durante execução da missão

**Comportamento `temperature`:**
- `20.0°C`: Temperatura base/ambiente (rover em repouso)
- Aumenta durante atividade: +0.5°C/s durante missões (máximo 50°C)
- Arrefece quando inativo: -0.2°C/s (IDLE), -0.3°C/s (CHARGING)
- Simula aquecimento dos sistemas eletrónicos durante operação

**Estrutura de `mission` (quando em missão):**
```json
"mission": {
  "mission_id": "M-001",
  "type": "CAPTURE_IMAGE",
  "progress": 45.5
}
```

### **Diferença entre `area` e `position`:**

| Campo | O que é | Onde está |
|-------|---------|-----------|
| **`area`** | Zona OBJETIVO da missão (onde ir) | Definição da missão |
| **`position`** | Posição ATUAL do rover | Telemetria |

**Exemplo:**
- Missão define: `area: (100,200) → (150,250)` ← **Objetivo**
- Rover está em: `position: (50,50)` ← **Posição atual**
- Rover move-se até entrar na área objetivo

### **`update_interval`:**
- Significa: **a cada quantos SEGUNDOS** o rover envia update
- Exemplo: `update_interval: 120` = enviar update a cada 2 minutos

### **`progress`:**
- Percentagem de conclusão da missão (0-100)
- Calculado com base no tempo decorrido ou itens completados

---

## 🔄 Fluxo de Comunicação Básico

### **MissionLink (ML) - UDP:**
```
1. Rover → Nave-Mãe: REQUEST_MISSION
2. Nave-Mãe → Rover: MISSION_ASSIGNMENT
3. Rover → Nave-Mãe: ACK
4. [Loop] Rover → Nave-Mãe: MISSION_UPDATE (a cada update_interval)
5. [Loop] Nave-Mãe → Rover: ACK
6. Rover → Nave-Mãe: MISSION_COMPLETE
7. Nave-Mãe → Rover: ACK
```

### **TelemetryStream (TS) - TCP:**
```
1. Rover → Nave-Mãe: Estabelecer conexão TCP
2. [Loop infinito] Rover → Nave-Mãe: Telemetria (a cada 5-10 segundos)
```

---

## 📊 Resumo Fase 1

**O que está definido:**
- ✅ 4 tipos de missões (CAPTURE_IMAGE, COLLECT_SAMPLE, SCIENTIFIC_ANALYSIS, PATROL)
- ✅ Estrutura de cada tipo de missão
- ✅ Telemetria mínima obrigatória
- ✅ Estados possíveis do rover
- ✅ Fluxo básico de comunicação ML e TS

**Próxima fase:**
- Fase 2: Design detalhado dos protocolos ML e TS
- Definir formato exato das mensagens
- Mecanismos de fiabilidade UDP
- Diagramas de sequência

---

**Última Atualização:** 29 de Outubro de 2025

Ao implementar agora a topologia, os ips são os seguintes, de seguida quero que os verifique para o resto do trabalho para ver se é consistente:
Ground control - 10.0.5.20 (na ligação com o groundcontrol)
Mother ship    - 10.0.5.21 (na ligação ao ground control)
Mother ship    - 10.0.10.20 (não ligação ao switch)
Satélite1      - 10.0.10.1 na ligação ao switch
Satélite1      - 10.0.6.2  na ligação ao satélite 2
Satélite1      - 10.0.2.1 na ligação ao rover1
Satélite2      - 10.0.6.1  na ligação ao satélite 1
Satélite2      - 10.0.10.2  na ligação ao switch
Satélite2      - 10.0.8.2  na ligação ao Satélite 3
Satélite2      - 10.0.3.1 na ligação ao rover2 
Satélite2      - 10.0.4.1 na ligação ao rover3 
Satélite3      - 10.0.8.1  na ligação ao Satélite 2
Satélite3      - 10.0.10.3 na ligação ao ao Switch
Satélite3      - 10.0.9.1 na ligaçãp ao rover 4
Rover1         - 10.0.2.20 na ligação ao satélite 1
Rover2         - 10.0.3.20 na ligação ao satélite2 
Rover3         - 10.0.4.20 na ligação ao satélite2 
Rover4         - 10.0.9.20 na ligação ao satélite3 










