# 🔋 Sistema de Bateria - O que implementar em cada fase

**Trabalho Prático 2 - Comunicações por Computador**

---

## ✅ Fase 1-4: Sistema Básico de Bateria (OBRIGATÓRIO)

### O que implementar:

#### 1. **Campo `battery` na telemetria**
```json
{
  "rover_id": "R-001",
  "timestamp": 1729533600,
  "position": {"x": 125.5, "y": 230.8, "z": 45.2},
  "status": "IN_MISSION",
  "battery": 75.5  ← Adicionar isto
}
```

#### 2. **Estados do rover relacionados com bateria**
- `IDLE` - Parado
- `IN_MISSION` - A executar missão
- `CHARGING` - A carregar bateria ← Importante!
- `ERROR` - Erro
- `RETURNING` - A regressar à base

#### 3. **Lógica simples de consumo/carga**

```python
# Consumo de bateria (simples)
def update_battery_simple(rover, time_delta_seconds):
    """Versão SIMPLES para Fases 1-4"""
    
    if rover.status == "IN_MISSION":
        # Descarregar 5% por hora
        rover.battery -= (5.0 / 3600) * time_delta_seconds
        
    elif rover.status == "IDLE":
        # Descarregar 1% por hora
        rover.battery -= (1.0 / 3600) * time_delta_seconds
        
    elif rover.status == "CHARGING":
        # Carregar 10% por hora
        rover.battery += (10.0 / 3600) * time_delta_seconds
    
    # Limitar entre 0-100%
    rover.battery = max(0.0, min(100.0, rover.battery))
    
    # Se bateria baixa, mudar para CHARGING
    if rover.battery < 20.0 and rover.status != "IN_MISSION":
        rover.status = "CHARGING"
```

#### 4. **Estados de bateria básicos**

```python
def get_battery_state(battery):
    """Estados simples de bateria"""
    if battery >= 50.0:
        return "OPERATIONAL"
    elif battery >= 20.0:
        return "LOW_BATTERY"
    elif battery >= 5.0:
        return "CRITICAL"
    else:
        return "EMERGENCY"
```

### Suficiente para:
- ✅ Cumprir requisitos do enunciado
- ✅ Passar nas fases obrigatórias
- ✅ Demonstrar gestão de recursos

---

## ⭐ Fases 5-6: Sistema Avançado (OPCIONAL)

### Funcionalidades extra (só se tiveres tempo):

#### 1. **Painéis Solares**
- Carregamento varia com hora do dia
- Intensidade solar sinusoidal
- 0% de noite, 100% ao meio-dia

#### 2. **Ciclo Dia/Noite Marciano**
- Dia marciano = 24.65 horas
- Nascer do sol: 06:00
- Pôr do sol: 18:00
- Aceleração temporal configurável

#### 3. **Telemetria Expandida**
```json
{
  "battery": 68.3,
  "battery_state": "LOW_BATTERY",
  "solar_intensity": 0.85,  ← Extra
  "charge_rate": 12.75,     ← Extra
  "mars_time": "14:30"      ← Extra
}
```

### Documentação:
📄 Ver `docs/funcionalidades_avancadas.md` (só implementar depois das Fases 1-4!)

---

## 🎯 Resumo

| Fase | Bateria | O quê implementar |
|------|---------|-------------------|
| **1-4** | **Básica** ✅ | Campo `battery`, estados, carga/descarga simples |
| **5-6** | **Avançada** ⭐ | Painéis solares, ciclo dia/noite (opcional) |

### Ordem de implementação:
1. ✅ **Agora:** Sistema básico de bateria (0-100%, carga/descarga simples)
2. ⏳ **Depois:** Protocolos ML e TS (Fases 2-4)
3. ⭐ **Se sobrar tempo:** Painéis solares (Fases 5-6)

---

**Última Atualização:** 29 de Outubro de 2025
