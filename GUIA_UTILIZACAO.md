#  Guia de Utilização - Sistema Rover-Nave

**CC TP2 - Comunicações por Computador**

##  Índice

1. [Instalação](#1-instalação)
2. [Como Executar](#2-como-executar)
3. [Como Testar](#3-como-testar)
4. [Troubleshooting](#4-troubleshooting)

---

## 1. Instalação

### Requisitos
- Python 3.8+
- `pip3 install requests`
- CORE 8.2.0+ (opcional, para testes com topologia)

### Setup

### Setup

```bash
git clone https://github.com/FranciscoLVS/CC-TP2.git
cd CC-TP2
```

---

## 2. Como Executar

### Modo Local (Teste Rápido)

**1. Iniciar Nave-Mãe:**

**1. Iniciar Nave-Mãe:**

```bash
cd nave-mae
python3 start_all_servers.py
```

**2. Iniciar Rover (novo terminal):**

```bash
cd rover
python3 ml_Client_binary.py R-001 127.0.0.1 5000 6000
```

**3. Monitorizar com Ground Control:**

```bash
cd ground-control
python3 gc_client_http.py --host 127.0.0.1 --status     # Estado geral
python3 gc_client_http.py --host 127.0.0.1 --rovers     # Lista rovers
python3 gc_client_http.py --host 127.0.0.1 --telemetry R-001  # Telemetria
python3 gc_client_http.py --host 127.0.0.1 --missions   # Missões
```

### Modo CORE (Topologia de Rede)

**1. Abrir topologia:**

```bash
core-gui
# File -> Open -> core-config/CC_TP2.imn
# Clicar "Start"
```

**2. Deploy automático:**

```bash
cd core-config
bash deploy_to_core.sh
```

**3. Executar comandos no nó:**

**IMPORTANTE:** Após o deploy, todos os comandos devem ser executados dentro da pasta `/root/CC-TP2` dos nós CORE para que os imports dos módulos funcionem corretamente.

```bash
# Exemplo no nó Ground-Control:
cd /root/CC-TP2
python3 gc_client_http.py --host 10.0.5.21 --status
```

---

## 3. Como Testar

### MissionLink (UDP)

### MissionLink (UDP)

**O que observar:**
- OK Pedido e atribuição de missões
- OK Updates de progresso (33%, 66%, 100%)
- OK Retransmissões em caso de timeout
- OK ACK/NACK e números de sequência
- OK Detecção de duplicados

### TelemetryStream (TCP)

**O que observar:**
- OK Telemetria periódica (a cada 2s)
- OK Campos: bateria, posição, velocidade, temperatura
- OK Auto-reconnect se conexão cair

### API de Observação (HTTP)

**Endpoints disponíveis:**
- `/status` - Estado geral (uptime, rovers, missões)
- `/rovers` - Lista rovers ativos (últimos 30s)
- `/telemetry/<id>` - Telemetria de rover específico
- `/missions` - Todas as missões (fila, ativas, completas)

### Fiabilidade UDP no CORE

**Topologia CORE tem:**
- Latência: 100-150ms
- Perda: 3-5%
- Jitter: 15-20ms

**Verificar:**
- OK Retransmissões automáticas
- OK Taxa de sucesso 100% (mesmo com perda)
- OK Duplicados detectados e ignorados

### Gestão de Bateria

**Testar bateria baixa:**

**Testar bateria baixa:**

```bash
# Editar rover_sim.py: initial_battery=35.0
cd rover
python3 ml_Client_binary.py R-LOW 127.0.0.1 5000 6000
# Observar missão ABORTED quando bateria < 30%
```

---

## 4. Troubleshooting

### "Address already in use"
### "Address already in use"

```bash
sudo lsof -i :5000  # Encontrar processo
kill -9 <PID>       # Matar processo
```

### Rover não conecta

```bash
# Verificar se Nave-Mãe está rodando
ps aux | grep start_all_servers

# Verificar IP (localhost: 127.0.0.1, CORE: 10.0.10.20)

# Firewall
sudo ufw allow 5000/udp
sudo ufw allow 6000/tcp
sudo ufw allow 8080/tcp
```

### Ground Control "Connection refused"

```bash
# Verificar API (modo local)
curl http://127.0.0.1:8080/status

# No CORE, usar IP da nave-mãe (10.0.5.21)
# IMPORTANTE: Executar dentro de /root/CC-TP2 no nó Ground-Control
cd /root/CC-TP2
python3 gc_client_http.py --host 10.0.5.21 --status
python3 gc_client_http.py --host 10.0.5.21 --rovers
python3 gc_client_http.py --host 10.0.5.21 --missions
```

### CORE não inicia nós

```bash
sudo systemctl restart core-daemon
core-cleanup
sudo sysctl -w net.ipv4.ip_forward=1
```

---

##  Referências

- **RELATORIO_FINAL.md** - Relatório técnico completo
- **README.md** - Visão geral e estrutura
- **Enunciado.md** - Requisitos originais

---

**Universidade do Minho - CC 2024/2025**
