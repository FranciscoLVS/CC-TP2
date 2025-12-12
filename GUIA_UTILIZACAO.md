# Guia de Utilizacao - CC TP2

## Indice

1. [Setup Inicial](#setup-inicial)
2. [Execucao](#execucao)
3. [Testes](#testes)
   - [Opcao A: Testes Compartimentalizados (RECOMENDADO)](#opcao-a-testes-compartimentalizados-recomendado)
   - [Opcao B: Teste Manual Completo](#opcao-b-teste-manual-completo)
4. [Exemplos Praticos](#exemplos-praticos)
5. [Troubleshooting](#troubleshooting)

**Atalho Rápido**: Para testes, executar `cd /tmp/cc-trabalho && ./tests/menu.sh`

---

## Setup Inicial

### 1. Extrair o Projeto

Depois de fazer download do arquivo zip:

```bash
unzip CC-TP2.zip
cd CC-TP2/Trabalho
```

### 2. Deploy para CORE

Executar o script de deploy (copia o codigo para /tmp/cc-trabalho):

```bash
cd core-config
./deploy_to_core.sh
```

**Nota**: Depois de fazer deploy, seguir os passos na secao [Execucao](#execucao) para iniciar o CORE e os servidores.

---

## Execucao

### Passo 1: Iniciar CORE

```bash
# Terminal 1: Na maquina host
# Abrir CORE GUI
core-gui

# Carregar topologia: File -> Open -> CC_TP2.imn
# Clicar "Start" (F4)
```

Esperar ate todos os nodes estarem ligados.

**Nota**: A topologia tem 5% packet loss por defeito. Para testar com mais perda, editar as ligacoes antes de dar Start.

### Passo 2: Iniciar Servers (Nave-Mae)

Em um terminal do node "mothership" em CORE:

```bash
cd /tmp/cc-trabalho

# Iniciar todos os servidores (ML, TS, API)
python3 nave-mae/start_all_servers.py
```

Output esperado:
```
[Ground Control] Cliente HTTP REST - CC TP2
[ML Server] UDP ativo em 0.0.0.0:5000
[TS Server] TCP ativo em 0.0.0.0:6000
[API] HTTP Server em http://0.0.0.0:8080
Servidores prontos
```

### Passo 3: Iniciar Rovers (Simuladores)

Um terminal para cada rover em CORE:

```bash
# Terminal rover 1 (R-001)
cd /tmp/cc-trabalho
python3 rover/ml_Client_binary.py R-001 10.0.10.20 5000 6000

# Terminal rover 2 (R-002)
python3 rover/ml_Client_binary.py R-002 10.0.10.20 5000 6000

# E assim para R-003, R-004...
```

Output esperado:
```
[ROVER R-001] Cliente ativo | Nave-Mãe 10.0.10.20:5000
```

### Passo 4: Ground Control (Observacao)

No terminal do node ground-control em CORE:

```bash
cd /tmp/cc-trabalho

# Observar estado do sistema
python3 ground-control/gc_client_http.py --host 10.0.10.20 --status

# Listar rovers ativos
python3 ground-control/gc_client_http.py --host 10.0.10.20 --rovers

# Ver telemetria de um rover
python3 ground-control/gc_client_http.py --host 10.0.10.20 --telemetry R-001

# Listar missoes
python3 ground-control/gc_client_http.py --host 10.0.10.20 --missions
```

### Passo 5: Criar Missoes (opcional, manual)

Para testar, pode enviar HTTP POST diretamente:

```bash
curl -X POST http://10.0.10.20:8080/missions \
  -H "Content-Type: application/json" \
  -d '{
    "type": "CAPTURE_IMAGE",
    "duration": 30,
    "area": {
      "x1": -100, "y1": -100,
      "x2": 100, "y2": 100
    }
  }'
```

---

## Testes

### Opcao A: Testes Compartimentalizados (RECOMENDADO)

Para verificar features especificas rapidamente, usar os scripts de teste:

#### 1. Bateria Baixa (CHARGING)

```bash
cd /tmp/cc-trabalho
./tests/test_low_battery.sh
```

**Verifica**: Rover com bateria a 30% entra em CHARGING, recarrega a 5%/s até 50%, depois volta a IDLE.

**Tempo**: ~10 segundos

#### 2. Retransmissões UDP

```bash
cd /tmp/cc-trabalho
./tests/test_retransmission.sh
```

**Verifica**: Fiabilidade do protocolo MissionLink com packet loss (configurar 50% loss no CORE).

**Tempo**: ~30 segundos + observação

#### 3. Telemetria Dinâmica (Temperatura e Velocidade)

```bash
cd /tmp/cc-trabalho
./tests/test_telemetry.sh
```

**Verifica**: Temperatura aumenta durante missão (20°C→50°C), velocidade varia com terreno (±15%).

**Tempo**: Durante missões (~1-2 minutos)

**Nota**: Usar Ground Control em loop para monitorizar:
```bash
while true; do
  python3 ground-control/gc_client_http.py --host 10.0.10.20 --telemetry R-TEST
  sleep 2
done
```

#### 4. Tipos de Missão (Drenagem Diferenciada)

```bash
cd /tmp/cc-trabalho
./tests/test_mission_types.sh
```

**Verifica**: Diferentes missões drenam bateria a taxas diferentes (1.0% a 1.5%/s).

**Tempo**: Variável conforme missões atribuídas

#### 5. Sem TelemetryStream (Só MissionLink)

```bash
cd /tmp/cc-trabalho
./tests/test_no_telemetry.sh
```

**Verifica**: Rover funciona apenas com UDP (sem TCP), provando independência dos protocolos.

**Tempo**: ~30 segundos

---

### Opcao B: Teste Manual Completo

Execução normal com todas as features ativas (demora mais a verificar tudo):

Os comandos devem ser executados num terminal do mothership ou ground-control:

1. **Ver status do sistema**:
   ```bash
   cd /tmp/cc-trabalho
   python3 ground-control/gc_client_http.py --host 10.0.10.20 --status
   ```
   Esperado: 4 rovers conectados, missoes ativas/completas

2. **Listar rovers ativos**:
   ```bash
   python3 ground-control/gc_client_http.py --host 10.0.10.20 --rovers
   ```
   Esperado: R-001 a R-004 listados com status (IDLE ou IN_MISSION)

3. **Ver telemetria de um rover**:
   ```bash
   python3 ground-control/gc_client_http.py --host 10.0.10.20 --telemetry R-001
   ```
   Esperado: battery, posicao (x,y), velocidade, temperatura

4. **Listar missoes**:
   ```bash
   python3 ground-control/gc_client_http.py --host 10.0.10.20 --missions
   ```
   Esperado: missoes na fila, ativas e completas

---

## Exemplos Praticos

### Exemplo 1: Verificação Rápida (usa scripts de teste)

```bash
# Terminal 1: Servidores
cd /tmp/cc-trabalho
python3 nave-mae/start_all_servers.py

# Terminal 2: Testar bateria baixa
cd /tmp/cc-trabalho
./tests/test_low_battery.sh

# Terminal 3: Testar telemetria
cd /tmp/cc-trabalho
./tests/test_telemetry.sh
```

### Exemplo 2: Monitorização Completa (4 rovers)

```bash
# Terminal 1: Servidores
cd /tmp/cc-trabalho
python3 nave-mae/start_all_servers.py

# Terminais 2-5: Rovers
cd /tmp/cc-trabalho
python3 rover/ml_Client_binary.py R-001 10.0.10.20 5000 6000
python3 rover/ml_Client_binary.py R-002 10.0.10.20 5000 6000
python3 rover/ml_Client_binary.py R-003 10.0.10.20 5000 6000
python3 rover/ml_Client_binary.py R-004 10.0.10.20 5000 6000

# Terminal 6: Ground Control (monitorização)
cd /tmp/cc-trabalho
while true; do
  python3 ground-control/gc_client_http.py --host 10.0.10.20 --status
  sleep 5
done
```

### Exemplo 3: Testar Retransmissões com Packet Loss

```bash
# Terminal 1: Servidores
cd /tmp/cc-trabalho
python3 nave-mae/start_all_servers.py

# Terminal 2: Rover (via script de teste)
cd /tmp/cc-trabalho
./tests/test_retransmission.sh

# No CORE GUI:
# 1. Right-click no link entre rover e switch
# 2. Configure -> Loss = 50%
# 3. Observar logs do rover (retransmissões)
```

---

## Troubleshooting

### Servidores nao iniciam

**Causa**: Porta ja ocupada ou codigo nao copiado

**Solucao**:
```bash
# Verificar se /tmp/cc-trabalho existe
ls /tmp/cc-trabalho

# Se nao existir, executar deploy novamente
cd core-config
./deploy_to_core.sh
```

### Rover nao conecta ao servidor

**Causa**: IP incorreto ou servidores nao ligados

**Solucao**:
```bash
# No mothership, verificar processos
ps aux | grep python3

# Verificar IP do mothership (deve ser 10.0.10.20)
ip addr show
```

### Ground Control retorna "Connection refused"

**Causa**: API server nao esta a correr ou IP errado

**Solucao**:
```bash
# Testar conectividade
curl http://10.0.10.20:8080/status

# Verificar se API esta a correr no mothership
ps aux | grep api_server
```

### Rover fica em CHARGING constantemente

**Causa**: Bateria muito baixa para aceitar missoes

**Solucao**: Esperar ate bateria >= 50% (rovers recarregam a 5%/s)

---
