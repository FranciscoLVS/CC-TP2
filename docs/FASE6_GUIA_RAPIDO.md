# Guia Rápido - Fase 6 CORE

## 🚀 Setup Inicial (Uma vez)

### No Portátil (Ubuntu - Desenvolvimento)
```bash
# Commit e push do código
cd ~/uni/5semestre/CC/Trabalho
git add .
git commit -m "Preparação Fase 6"
git push origin main
```

### Na VM (xUbuntu - CORE)
```bash
# 1. Clonar/atualizar repositório
cd ~
git clone https://github.com/FranciscoLVS/CC-TP2.git
# OU se já existe:
cd ~/CC-TP2
git pull origin main

# 2. Instalar dependências
pip3 install requests

# 3. Testar localmente (antes do CORE)
cd CC/Trabalho/nave-mae
python3 start_all_servers.py
# (Ctrl+C para parar)
```

---

## 📋 Workflow Típico

### 1️⃣ Preparar Código
```bash
# Na VM
cd ~/CC-TP2/CC/Trabalho/core-config
./deploy_to_core.sh
```

### 2️⃣ Abrir CORE
```bash
sudo core-gui
# File → Open → ~/CC-TP2/CC/Trabalho/core-config/topologia.imn
# Clicar em "Start" (▶️)
```

### 3️⃣ Iniciar Nave-Mãe
```bash
# Duplo-clique no nó "Nave-Mãe" → Terminal
cd /tmp/cc-trabalho/nave-mae
python3 start_all_servers.py
```

### 4️⃣ Iniciar Rovers
```bash
# Duplo-clique em cada nó Rover → Terminal

# Rover 1 (rover1 - 10.0.2.20)
cd /tmp/cc-trabalho/rover
python3 ml_Client_binary.py R-001 10.0.10.20 5000 5001

# Rover 2 (rover2 - 10.0.3.20)
cd /tmp/cc-trabalho/rover
python3 ml_Client_binary.py R-002 10.0.10.20 5000 5001

# Rover 3 (rover3 - 10.0.4.20)
cd /tmp/cc-trabalho/rover
python3 ml_Client_binary.py R-003 10.0.10.20 5000 5001

# Rover 4 (rover4 - 10.0.9.20)
cd /tmp/cc-trabalho/rover
python3 ml_Client_binary.py R-004 10.0.10.20 5000 5001
```

### 5️⃣ Iniciar Ground Control
```bash
# Duplo-clique no nó "Ground-Control" → Terminal
cd /tmp/cc-trabalho/core-config
./monitor_ground_control.sh
```

---

## 🧪 Comandos de Teste

### Teste Rápido de Conectividade
```bash
# Em qualquer nó CORE
cd /tmp/cc-trabalho/core-config
./test_core_basic.sh
```

### Testes Manuais da API
```bash
# No nó Ground Control
cd /tmp/cc-trabalho/ground-control

# Ver status
python3 gc_client_http.py --status

# Ver rovers
python3 gc_client_http.py --rovers

# Ver telemetria de um rover
python3 gc_client_http.py --telemetry R-001

# Ver missões
python3 gc_client_http.py --missions
```

### Capturar Tráfego
```bash
# Na Nave-Mãe
tcpdump -i eth0 -w /tmp/capture.pcap

# Ver em tempo real
tcpdump -i eth0 port 5000 or port 5001 or port 8080
```

---

## 🔧 Configurar Cenários de Teste

### Cenário 1: Rede Ideal (Baseline)
```
No CORE: Duplo-clique em cada link
  Bandwidth: (deixar vazio = ilimitado)
  Delay: 0
  Jitter: 0
  Loss: 0%
```

### Cenário 2: Latência Espacial
```
Configurar links:
  Delay: 50ms
  Jitter: 10ms
  Loss: 0%
```

### Cenário 3: Rede Instável
```
Configurar links:
  Delay: 30ms
  Jitter: 20ms
  Loss: 5%
```

### Cenário 4: Alta Latência
```
Configurar links:
  Delay: 100ms
  Jitter: 25ms
  Loss: 2%
```

---

## 📊 Recolher Métricas

### Logs dos Componentes
```bash
# Na Nave-Mãe
cd /tmp/cc-trabalho/nave-mae
python3 start_all_servers.py > /tmp/nave-mae.log 2>&1 &

# Em cada Rover
cd /tmp/cc-trabalho/rover
python3 ml_Client_binary.py R-001 10.0.10.20 5000 5001 > /tmp/rover-001.log 2>&1 &
```

### Estatísticas de Rede
```bash
# Latência e perda (testar de um rover para a nave-mãe)
ping 10.0.10.20 -c 100

# Estatísticas TCP/UDP
netstat -s

# Conexões ativas
ss -tupn
```

### Wireshark
```
No CORE:
  Right-click em link → "Start Wireshark"
  
Filtros úteis:
  - udp.port == 5000  (MissionLink)
  - tcp.port == 5001  (TelemetryStream)
  - http              (API)
```

---

## 🐛 Troubleshooting

### Problema: Rovers não conectam
```bash
# 1. Verificar se Nave-Mãe está a correr
ps aux | grep start_all_servers

# 2. Verificar portas abertas
netstat -tuln | grep 5000
netstat -tuln | grep 5001

# 3. Testar conectividade (de um rover)
ping 10.0.10.20

# 4. Ver logs
tail -f /tmp/nave-mae.log
```

### Problema: API não responde
```bash
# Testar diretamente (do Ground Control)
curl http://10.0.5.21:8080/status

# Verificar porta
netstat -tuln | grep 8080

# Verificar firewall (se existir)
sudo iptables -L
```

### Problema: Código não aparece nos nós
```bash
# Re-executar deploy
cd ~/CC-TP2/CC/Trabalho/core-config
./deploy_to_core.sh

# Verificar em cada nó
ls -la /tmp/cc-trabalho
```

---

## 📸 Checklist de Screenshots

- [ ] Topologia CORE completa (Overview)
- [ ] Nave-Mãe com servidores a correr
- [ ] Rover conectado (logs de conexão)
- [ ] Ground Control mostrando dados
- [ ] Wireshark com pacotes UDP (MissionLink)
- [ ] Wireshark com pacotes TCP (TelemetryStream)
- [ ] Wireshark com HTTP requests (API)
- [ ] Output do comando --status
- [ ] Output do comando --rovers
- [ ] Output do comando --missions
- [ ] Teste com latência (ping output)
- [ ] Teste com perda (estatísticas)

---

## 🎯 Objetivos da Fase 6

- [x] Código testado localmente
- [ ] Código deployado no CORE
- [ ] Sistema funciona em rede ideal
- [ ] Sistema testado com latência
- [ ] Sistema testado com perda de pacotes
- [ ] Sistema testado com múltiplos rovers
- [ ] Capturas Wireshark realizadas
- [ ] Logs guardados
- [ ] Métricas documentadas
- [ ] Screenshots capturados
- [ ] Relatório atualizado

---

## 🔄 Ciclo de Desenvolvimento

```
┌──────────────────────────────────────────────────┐
│                                                  │
│  Portátil (Ubuntu)                               │
│  ├── Escrever código                             │
│  ├── git commit                                  │
│  └── git push                                    │
│                                                  │
└────────────────┬─────────────────────────────────┘
                 │
                 ▼
┌──────────────────────────────────────────────────┐
│                                                  │
│  VM (xUbuntu)                                    │
│  ├── git pull                                    │
│  ├── ./deploy_to_core.sh                        │
│  └── Testar no CORE                              │
│                                                  │
└──────────────────────────────────────────────────┘
```

---

## 📞 Comandos Rápidos

```bash
# Deploy
cd ~/CC-TP2/CC/Trabalho/core-config && ./deploy_to_core.sh

# Teste conectividade
./test_core_basic.sh

# Monitor Ground Control
./monitor_ground_control.sh

# Limpar processos
pkill -f "start_all_servers"; pkill -f "ml_Client_binary"

# Ver logs em tempo real
tail -f /tmp/nave-mae.log
tail -f /tmp/rover-001.log
```

---

**Última atualização**: 25 de Novembro de 2025
