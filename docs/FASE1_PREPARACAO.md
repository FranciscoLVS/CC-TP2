# Fase 1 - Definições de Missões e Ambiente

**Trabalho Prático 2 - Comunicações por Computador**  
**Data Atualização:** 18 de Novembro de 2025  
**Fase:** 1 - Preparação e Ambiente

---

## 📖 Resumo do Documento

Este documento define as **4 missões** implementadas no sistema (CAPTURE_IMAGE, COLLECT_SAMPLE, MEASURE_RADIATION, PATROL_AREA) e os conceitos de telemetria. Cada missão especifica campos obrigatórios (área, tarefa, duração) e configurações otimizadas para testes. O documento inclui configurações de bateria, durações reduzidas para testes rápidos e validação preventiva.

**Funcionalidades:** Definição completa de dados trocados entre Rover ↔ Nave-Mãe.

**Nota:** Valores de duração foram reduzidos 60x para facilitar testes (30-60s vs 1800-3600s produção).

---

## 🎯 Tipos de Missões Implementadas

### 1. Captura de Imagens (CAPTURE_IMAGE) 📸

**Descrição:** Rover fotografa uma área específica do planeta

**Campos obrigatórios:**
- `mission_id`: identificador único (ex: "M-001")
- `type`: "CAPTURE_IMAGE" (código binário: 0x01)
- `area`: coordenadas da zona objetivo {x1, y1, x2, y2}
- `duration`: **30 segundos (modo teste)** | 1800s (produção)
- `update_interval`: **10 segundos (modo teste)** | 120s (produção)

**Configurações de bateria:**
- Taxa de drenagem: **1.0%/segundo**
- Bateria necessária: ~35% (30s × 1.0% + 5% margem)
- Bateria mínima recomendada: 40%

**Exemplo (formato conceptual):**
```
Mission ID: M-001
Type: CAPTURE_IMAGE
Area: (100.0, 200.0) to (150.0, 250.0)
Duration: 30s
Update Interval: 10s
```

---

### 2. Recolha de Amostras (COLLECT_SAMPLE) 🪨

**Descrição:** Rover recolhe amostras geológicas de uma área

**Campos obrigatórios:**
- `mission_id`: identificador único
- `type`: "COLLECT_SAMPLE" (código binário: 0x02)
- `area`: coordenadas da zona objetivo
- `duration`: **40 segundos (modo teste)** | 2400s (produção)
- `update_interval`: **10 segundos (modo teste)** | 180s (produção)

**Configurações de bateria:**
- Taxa de drenagem: **1.2%/segundo**
- Bateria necessária: ~53% (40s × 1.2% + 5% margem)
- Bateria mínima recomendada: 55%

**Exemplo (formato conceptual):**
```
Mission ID: M-002
Type: COLLECT_SAMPLE
Area: (300.0, 400.0) to (310.0, 410.0)
Duration: 40s
Update Interval: 10s
```

---

### 3. Medição de Radiação (MEASURE_RADIATION) ☢️

**Descrição:** Rover mede níveis de radiação numa área

**Campos obrigatórios:**
- `mission_id`: identificador único
- `type`: "MEASURE_RADIATION" (código binário: 0x03)
- `area`: coordenadas da zona objetivo
- `duration`: **50 segundos (modo teste)** | 3000s (produção)
- `update_interval`: **10 segundos (modo teste)** | 300s (produção)

**Configurações de bateria:**
- Taxa de drenagem: **0.8%/segundo**
- Bateria necessária: ~45% (50s × 0.8% + 5% margem)
- Bateria mínima recomendada: 50%

**Exemplo (formato conceptual):**
```
Mission ID: M-003
Type: MEASURE_RADIATION
Area: (500.0, 600.0) to (520.0, 620.0)
Duration: 50s
Update Interval: 10s
```

**Nota:** Substitui SCIENTIFIC_ANALYSIS da definição inicial.

---

### 4. Patrulha de Área (PATROL_AREA) 🗺️

**Descrição:** Rover patrulha área seguindo perímetro definido

**Campos obrigatórios:**
- `mission_id`: identificador único
- `type`: "PATROL_AREA" (código binário: 0x04)
- `area`: zona a patrulhar
- `duration`: **60 segundos (modo teste)** | 3600s (produção)
- `update_interval`: **10 segundos (modo teste)** | 240s (produção)

**Configurações de bateria:**
- Taxa de drenagem: **1.5%/segundo** (mais exigente!)
- Bateria necessária: ~95% (60s × 1.5% + 5% margem)
- Bateria mínima recomendada: 100%

**Exemplo (formato conceptual):**
```
Mission ID: M-004
Type: PATROL_AREA
Area: (0.0, 0.0) to (1000.0, 1000.0)
Duration: 60s
Update Interval: 10s
```

**Nota:** Substitui PATROL da definição inicial. É a missão mais exigente em termos de bateria!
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
---

## 🔋 Sistema de Validação Preventiva de Bateria

**Implementado na Fase 3 - Novidade:**

O sistema calcula se o rover tem bateria suficiente **ANTES** de aceitar a missão, evitando abortar missões a meio (desperdício de progresso).

### Fórmula de Cálculo

```python
bateria_necessaria = (taxa_drenagem × duração) + 5% margem_segurança

# Exemplo: PATROL_AREA
bateria_necessaria = (1.5%/s × 60s) + 5% = 90% + 5% = 95%
```

### Decisão de Aceitação

```python
if bateria_atual >= bateria_necessaria:
    aceitar_missao()
    resultado = "100% sucesso garantido"
else:
    rejeitar_imediatamente()
    resultado = "Evita abortar a 50-70% progresso"
```

### Tabela de Requisitos Mínimos

| Tipo de Missão | Taxa Drain | Duração | Bateria Necessária | Recomendado |
|----------------|------------|---------|-------------------|-------------|
| CAPTURE_IMAGE | 1.0%/s | 30s | 35% | 40% |
| COLLECT_SAMPLE | 1.2%/s | 40s | 53% | 55% |
| MEASURE_RADIATION | 0.8%/s | 50s | 45% | 50% |
| PATROL_AREA | 1.5%/s | 60s | 95% | 100% |

### Benefícios Implementados

- ✅ **100% taxa de sucesso** em missões aceites
- ✅ **Zero abortos** durante execução
- ✅ **Eficiência máxima** (sem desperdício de progresso)
- ✅ **Previsível** (rover sabe se pode completar antes de começar)

**Ver:** `VALIDACAO_BATERIA.md` para detalhes técnicos completos.

---

## � Telemetria Básica (Conceptual)

**Nota:** Telemetria não foi totalmente implementada, apenas conceitos definidos.

### Estrutura Básica

**Campos principais:**
- `rover_id`: Identificador do rover
- `timestamp`: Timestamp UNIX
- `position`: Coordenadas GPS simuladas (x, y)
- `status`: Estado operacional
- `battery`: Nível de bateria (0-100%)
- `velocity`: Velocidade atual (m/s)
- `temperature`: Temperatura interna (°C)

### Estados Implementados

**Estados Possíveis:**
- `IDLE`: Rover parado, sem missão
- `WAITING_MISSION`: Aguardando atribuição
- `IN_MISSION`: A executar missão
- `CHARGING`: A carregar bateria
- `ERROR`: Erro detectado

### Gestão de Bateria

**Níveis de bateria:**
```python
if battery >= 50.0:
    state = "OPERATIONAL"    # Normal - pode aceitar qualquer missão
elif battery >= 20.0:
    state = "LOW_BATTERY"    # Aviso - só missões leves
else:
    state = "CRITICAL"       # Crítico - carregar obrigatório
```

**Carregamento:**
- Taxa de carregamento: **5.0%/segundo**
- Tempo 0% → 100%: 20 segundos
- Carregamento automático quando bateria < 20%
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

---

## ✅ Implementação Final vs Definição Inicial

### Mudanças Confirmadas

| Aspecto | Fase 1 (Inicial) | Fase 3 (Final) |
|---------|------------------|----------------|
| **Missão 3** | SCIENTIFIC_ANALYSIS | **MEASURE_RADIATION** ☢️ |
| **Missão 4** | PATROL | **PATROL_AREA** 🗺️ |
| **Formato** | JSON (conceptual) | **Binário (struct)** |
| **Checksum** | SHA256 (string) | **CRC32 (uint32)** |
| **Duração** | 1800-3600s | **30-60s (teste)** |
| **Update Interval** | 120-300s | **10s (teste)** |
| **Bateria** | Definição básica | **Validação preventiva** |

### Valores de Produção (Comentados no Código)

Os valores reais de produção estão documentados no código:

```python
# MODO TESTE (atual): 30-60 segundos
# MODO PRODUÇÃO: 1800-3600 segundos (comentado)

MISSION_CONFIG = {
    "CAPTURE_IMAGE": {
        "duration": 30,  # TESTE - produção: 1800
        "update_interval": 10,  # TESTE - produção: 120
    }
}
```

---

## 📋 Checklist de Implementação

**O que foi implementado:**
- ✅ 4 tipos de missão (CAPTURE_IMAGE, COLLECT_SAMPLE, MEASURE_RADIATION, PATROL_AREA)
- ✅ Protocolo binário completo (Header 16 bytes + Payload variável)
- ✅ 6 tipos de mensagens (REQUEST, ASSIGNMENT, UPDATE, COMPLETE, ACK, NACK)
- ✅ Sistema de validação preventiva de bateria
- ✅ Mecanismos de fiabilidade UDP (seq_num, ACK/NACK, CRC32, timeouts, duplicados)
- ✅ Simulador de rover com estados (IDLE, IN_MISSION, CHARGING)
- ✅ Gestão de bateria realista (drenagem por tipo + carregamento)
- ✅ Testes multi-rover (4 rovers concorrentes)

**O que NÃO foi implementado:**
- ❌ TelemetryStream (TCP) - Não era obrigatório
- ❌ API de Observação (HTTP) - Não era obrigatório
- ❌ Ground Control interface - Não era obrigatório

---

## 📚 Documentos Relacionados

**Para detalhes técnicos:**
- `PROTOCOLO_BINARIO_COMPLETO.md` - Especificação técnica completa do protocolo binário
- `DESIGN_PROTOCOLOS.md` - Diagramas de sequência e fluxos de comunicação
- `TOPOLOGIA_REDE.md` - Topologia CORE com 4 rovers + 3 satélites

**Para testes:**
- `COMO_TESTAR.md` - Guia de testes básicos
- `TESTE_MULTI_ROVER.md` - Testes com 4 rovers concorrentes
- `VALIDACAO_BATERIA.md` - Sistema de validação preventiva

**Para estrutura:**
- `ESTRUTURA_PROJETO.md` - Organização de ficheiros do projeto

---

## 🎯 Conclusão

Este documento define as bases do sistema implementado na Fase 3. As missões foram simplificadas (4 tipos básicos) e otimizadas para testes rápidos (30-60s vs produção 1800-3600s). O sistema de validação preventiva de bateria garante 100% de sucesso em missões aceites, eliminando abortos durante execução.

**Sistema pronto para:** Testes de carga, demonstrações, relatório técnico.
**Próximos passos (opcional):** Restaurar durações de produção, implementar TelemetryStream TCP.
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
