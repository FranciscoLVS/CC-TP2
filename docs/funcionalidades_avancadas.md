# Funcionalidades Avançadas (Opcional - Fases 5-6)

**Trabalho Prático 2 - Comunicações por Computador**  
**Data:** 29 de Outubro de 2025  
**Fase:** 5-6 - Melhorias Opcionais

---

## ⚠️ IMPORTANTE

Este ficheiro contém funcionalidades **OPCIONAIS** para implementar **depois** de completar as fases obrigatórias (1-4).

**Implementar apenas se:**
- ✅ Fase 1 concluída (topologia + definições)
- ✅ Fase 2 concluída (design protocolos)
- ✅ Fase 3 concluída (MissionLink UDP funcional)
- ✅ Fase 4 concluída (TelemetryStream TCP funcional)
- ✅ Tens tempo extra

---

## 🔋 Sistema Avançado de Bateria com Painéis Solares

### Conceito

Rovers carregam bateria com painéis solares durante o "dia marciano". A taxa de carregamento varia com a intensidade solar ao longo do dia.

### Parâmetros do Dia Marciano

```python
# Configuração do ciclo dia/noite
MARS_DAY_DURATION = 24.65  # horas (1 sol)
SUNRISE_HOUR = 6.0         # 06:00
SUNSET_HOUR = 18.0         # 18:00
```

### Taxas de Carregamento/Descarga

```python
# Taxas em %/hora
CHARGE_RATE_FULL_SUN = 15.0      # Meio-dia (máxima)
DISCHARGE_RATE_ACTIVE = 5.0      # Em missão
DISCHARGE_RATE_IDLE = 1.0        # Parado
DISCHARGE_RATE_CHARGING = 0.5    # A carregar (consumo mínimo)
```

### Curva de Intensidade Solar

```python
import math

def get_solar_intensity(current_hour):
    """
    Retorna intensidade solar (0.0 - 1.0) baseada na hora
    
    Curva sinusoidal:
    - 06:00: 0.0 (nascer do sol)
    - 12:00: 1.0 (meio-dia, máxima)
    - 18:00: 0.0 (pôr do sol)
    - Noite: 0.0
    """
    if current_hour < SUNRISE_HOUR or current_hour > SUNSET_HOUR:
        return 0.0
    
    # Normalizar para [0, π]
    day_progress = (current_hour - SUNRISE_HOUR) / (SUNSET_HOUR - SUNRISE_HOUR)
    intensity = math.sin(day_progress * math.pi)
    
    return intensity


def calculate_charge_rate(current_hour):
    """Taxa de carregamento baseada na intensidade solar"""
    intensity = get_solar_intensity(current_hour)
    return CHARGE_RATE_FULL_SUN * intensity
```

### Lógica de Bateria Avançada

```python
def update_battery(rover, time_delta):
    """
    Atualizar bateria do rover (versão avançada)
    
    Args:
        rover: Objeto rover
        time_delta: Tempo decorrido em segundos
    """
    current_hour = get_mars_time()  # Função para obter hora marciana
    
    if rover.status == "CHARGING":
        # Carregar com base na luz solar
        charge_rate = calculate_charge_rate(current_hour)
        rover.battery += (charge_rate / 3600) * time_delta
        rover.battery = min(100.0, rover.battery)
        
    elif rover.status == "IN_MISSION":
        # Descarregar durante missão
        rover.battery -= (DISCHARGE_RATE_ACTIVE / 3600) * time_delta
        
    elif rover.status == "IDLE":
        # Descarregar lentamente parado
        rover.battery -= (DISCHARGE_RATE_IDLE / 3600) * time_delta
    
    # Bateria não pode ser negativa
    rover.battery = max(0.0, rover.battery)
    
    # Mudar para CHARGING se bateria baixa e há sol
    if rover.battery < 20.0 and get_solar_intensity(current_hour) > 0.1:
        if rover.status == "IN_MISSION":
            rover.abort_mission()
        rover.status = "CHARGING"
```

### Estados de Bateria Avançados

| Nível de Bateria | Estado | Ação |
|------------------|--------|------|
| 100% - 50% | `OPERATIONAL` | Normal, pode executar missões |
| 50% - 20% | `LOW_BATTERY` | Aviso, completar missão e carregar |
| 20% - 5% | `CRITICAL` | Abortar missão, modo CHARGING obrigatório |
| < 5% | `EMERGENCY` | Desligar sistemas não-essenciais |

---

## 🌅 Simulação do Ciclo Dia/Noite Marciano

### Tempo Marciano (Sol)

```python
import time

# Início da simulação (timestamp Unix)
SIMULATION_START = time.time()

# Aceleração temporal (1 hora marciana = X segundos reais)
TIME_ACCELERATION = 60  # 1 hora marciana = 1 minuto real


def get_mars_time():
    """
    Retorna hora marciana atual (0.0 - 24.65)
    Baseado no tempo decorrido desde o início da simulação
    """
    elapsed_real_seconds = time.time() - SIMULATION_START
    elapsed_mars_hours = (elapsed_real_seconds / TIME_ACCELERATION)
    
    # Módulo para ciclo de 24.65 horas
    current_mars_hour = elapsed_mars_hours % 24.65
    
    return current_mars_hour


def get_mars_time_string():
    """Formato legível HH:MM"""
    mars_hour = get_mars_time()
    hours = int(mars_hour)
    minutes = int((mars_hour - hours) * 60)
    return f"{hours:02d}:{minutes:02d}"


def is_daytime():
    """Verifica se é dia (sol visível)"""
    current_hour = get_mars_time()
    return SUNRISE_HOUR <= current_hour <= SUNSET_HOUR
```

### Exemplo de Uso

```python
# No loop principal do rover
while True:
    mars_time = get_mars_time()
    solar_intensity = get_solar_intensity(mars_time)
    
    print(f"🌅 Hora Marciana: {get_mars_time_string()}")
    print(f"☀️ Intensidade Solar: {solar_intensity:.2f}")
    print(f"🔋 Bateria: {rover.battery:.1f}%")
    
    if rover.battery < 20 and solar_intensity > 0:
        print("⚡ Bateria baixa! Entrando em modo CHARGING")
        rover.status = "CHARGING"
    
    update_battery(rover, 10)  # Atualizar a cada 10 segundos
    
    time.sleep(10)
```

---

## 📡 Telemetria Completa (com Sistema Solar)

```json
{
  "rover_id": "R-001",
  "timestamp": 1729533600,
  
  "position": {"x": 125.5, "y": 230.8, "z": 45.2},
  "velocity": 1.5,
  "heading": 45,
  
  "status": "CHARGING",
  "battery": 68.3,
  "battery_state": "LOW_BATTERY",
  "solar_intensity": 0.85,
  "charge_rate": 12.75,
  "mars_time": "14:30",
  
  "current_mission": "M-001",
  "mission_progress": 50,
  
  "temperature_internal": 25,
  "temperature_external": -35,
  
  "warnings": ["LOW_BATTERY"],
  "errors": []
}
```

**Campos adicionais:**
- `battery_state`: Estado da bateria (OPERATIONAL/LOW_BATTERY/CRITICAL/EMERGENCY)
- `solar_intensity`: Intensidade solar atual (0.0-1.0)
- `charge_rate`: Taxa de carregamento atual (%/hora)
- `mars_time`: Hora marciana atual (HH:MM)

---

## 📊 Simulação do Movimento

```python
import math

def update_position(rover, time_delta):
    """
    Atualizar posição do rover baseado em velocidade e direção
    
    Args:
        rover: Objeto rover
        time_delta: Tempo decorrido em segundos
    """
    # Converter heading de graus para radianos
    heading_rad = math.radians(rover.heading)
    
    # Calcular deslocamento
    distance = rover.velocity * time_delta
    
    # Atualizar coordenadas
    rover.position['x'] += distance * math.cos(heading_rad)
    rover.position['y'] += distance * math.sin(heading_rad)
    
    # Z (altitude) - variação pequena baseada em terreno
    import random
    rover.position['z'] += random.uniform(-0.1, 0.1)
```

---

## 🎯 Quando Implementar

### **Fase 5: API e Ground Control**
- Mostrar bateria na interface
- Gráfico de bateria ao longo do tempo
- Avisos de bateria baixa

### **Fase 6: Testes e Melhorias**
- Implementar sistema de painéis solares
- Adicionar ciclo dia/noite
- Testar cenários:
  - Rover fica sem bateria durante missão
  - Rover carrega durante o dia
  - Missões programadas para períodos com sol

---

## ✅ Checklist de Implementação

- [ ] Implementar `get_solar_intensity()`
- [ ] Implementar `get_mars_time()`
- [ ] Atualizar `update_battery()` com lógica solar
- [ ] Adicionar campos de telemetria (`solar_intensity`, `charge_rate`, etc.)
- [ ] Testar carregamento durante o dia
- [ ] Testar abortar missão por bateria baixa
- [ ] Testar ciclo completo dia/noite
- [ ] Adicionar visualização no Ground Control

---

## 📝 Notas Finais

- **Não implementar antes de concluir Fases 1-4**
- Sistema básico de bateria (carga/descarga simples) é suficiente para aprovação
- Painéis solares são um **extra** para valorizar o trabalho
- Ciclo dia/noite é **totalmente opcional**

---

**Última Atualização:** 29 de Outubro de 2025
