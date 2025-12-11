# Guia de Utilizacao - CC TP2

## Indice

1. [Setup Inicial](#setup-inicial)
2. [Execucao](#execucao)
3. [Testes](#testes)
4. [Troubleshooting](#troubleshooting)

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

### 3. Abrir Topologia em CORE

1. Abrir CORE
2. File -> Open -> selecionar `core-config/CC_TP2.imn`
3. Clicar "Start" (ou F4)
4. Aguardar ate todos os nodes estarem ligados

**Nota**: A topologia tem 5% packet loss por defeito. Para testar com mais perda, editar as ligacoes antes de dar Start



## Execucao

### Passo 1: Iniciar CORE

```bash
# Terminal 1: Na maquina host
# Abrir CORE GUI (em graphical mode)
core-gui

# Carregar topologia: File -> Open -> CC_TP2.imn
# Clicar "Start" (F4)
```

Esperar ate todos os nodes estarem ligados.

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

Em um terminal do node ground-control em CORE:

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

### Teste Manual - Fluxo Completo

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

### Exemplo 1: Monitorizar 1 rover durante missao

```bash
# Terminal 1: Servidores
cd /tmp/cc-trabalho
python3 nave-mae/start_all_servers.py

# Terminal 2: Rover
cd /tmp/cc-trabalho
python3 rover/ml_Client_binary.py R-001 10.0.10.20 5000 6000

# Terminal 3: Ground Control (loop)
cd /tmp/cc-trabalho
while true; do
  python3 ground-control/gc_client_http.py --host 10.0.10.20 --rovers
  sleep 5
done
```

### Exemplo 2: Testar retransmissao com packet loss

1. Iniciar servidores e rovers (passos 2 e 3)
2. Em CORE: right-click num link Rover->Satelite -> Configure -> Loss = 50%
3. Observar logs do rover no terminal
4. Verificar que o rover continua a funcionar (retransmissoes automaticas)
5. Confirmar com Ground Control que telemetria chega:
   ```bash
   cd /tmp/cc-trabalho
   python3 ground-control/gc_client_http.py --host 10.0.10.20 --rovers
   ```

### Exemplo 3: Testar bateria baixa

```bash
# Terminal: Rover com bateria baixa (mode debug)
# Editar rover_sim.py: initial_battery=30.0 ao inves de 100.0
cd /tmp/cc-trabalho
python3 rover/ml_Client_binary.py R-001 10.0.10.20 5000 6000

# Ground Control
cd /tmp/cc-trabalho
python3 ground-control/gc_client_http.py --host 10.0.10.20 --rovers

# Esperado: R-001 entra em CHARGING
# Depois de 6 segundos (30% / 5% por seg), volta a IDLE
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
