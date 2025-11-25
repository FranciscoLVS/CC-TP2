# 📘 Guia de Comandos - Sistema Mars Rover (Fases 1-5)

**Data:** 25 Novembro 2025  
**Sistema:** MissionLink + TelemetryStream + API Observation (HTTP/JSON) + Ground Control

---

## 🎯 Resumo do Sistema

O sistema é composto por **3 componentes principais**:

1. **Nave-Mãe (Servidores)**
   - MissionLink Server (UDP binário, porta 5000)
   - TelemetryStream Server (TCP binário, porta 5001)
   - API Observation Server (**HTTP REST/JSON**, porta 8080)

2. **Rover (Cliente)**
   - Conecta-se simultaneamente aos 2 servidores (ML + TS)
   - Recebe missões via MissionLink
   - Envia telemetria via TelemetryStream

3. **Ground Control (Observador)**
   - Consulta dados via **API HTTP REST**
   - Não interfere com operações do rover
   - 5 comandos disponíveis

---

## 🚀 Comandos Básicos

### **1. Iniciar Sistema Completo (Recomendado)**

#### Terminal 1 - Todos os Servidores:
```bash
cd nave-mae
python3 start_all_servers.py
```

**O que faz:**
- Inicia MissionLink (UDP, porta 5000)
- Inicia TelemetryStream (TCP, porta 5001)
- Inicia API Observation (**HTTP REST**, porta 8080)
- Logs coloridos para cada servidor
- Ctrl+C para parar tudo

---

### **2. Iniciar Servidores Individualmente (Alternativa)**

#### Terminal 1 - MissionLink Server:
```bash
cd nave-mae
python3 ml_Server_binary.py 0.0.0.0 5000
```

#### Terminal 2 - TelemetryStream Server:
```bash
cd nave-mae
python3 telemetry_server_binary.py 0.0.0.0 5001
```

#### Terminal 3 - API Observation Server:
```bash
cd nave-mae
python3 api_server_http.py
```

---

### **3. Conectar Rover**

#### Terminal 4 - Rover:
```bash
cd rover
python3 ml_Client_binary.py <ROVER_ID> <ML_HOST> <ML_PORT> <TS_PORT>
```

**Exemplos:**
```bash
# Rover R-001 (local)
python3 ml_Client_binary.py R-001 127.0.0.1 5000 5001

# Rover R-002 (local)
python3 ml_Client_binary.py R-002 127.0.0.1 5000 5001

# Rover remoto
python3 ml_Client_binary.py R-REMOTE-01 192.168.1.100 5000 5001
```

**Parâmetros:**
- `ROVER_ID`: Identificador único do rover (ex: R-001)
- `ML_HOST`: IP do MissionLink Server
- `ML_PORT`: Porta do MissionLink (padrão: 5000)
- `TS_PORT`: Porta do TelemetryStream (padrão: 5001)

---

### **4. Ground Control - Consultar Dados (HTTP REST)**

#### Terminal 5 - Ground Control:

**Dependência necessária:**
```bash
pip3 install requests
```

**a) Listar rovers online:**
```bash
cd ground-control
python3 gc_client_http.py --rovers
```

**Saída esperada:**
```
======================================================================
🤖 ROVERS ATIVOS (1)
======================================================================

R-001:
  └─ Status: IN_MISSION
  └─ IP: 127.0.0.1
  └─ Última vez visto: 2025-11-25 15:30:45
  └─ Missão: M-001
  └─ Bateria: 85.3%
  └─ Posição: (12.5, 8.3)
  └─ Velocidade: 2.10 m/s
======================================================================
```

---

**b) Ver telemetria de um rover:**
```bash
python3 gc_client_http.py --telemetry <ROVER_ID>
```

**Exemplo:**
```bash
python3 gc_client_http.py --telemetry R-001
```

**Saída esperada:**
```
======================================================================
📊 TELEMETRIA - R-001
======================================================================
Timestamp: 2025-11-25 15:30:45
Status: IN_MISSION
Bateria: 85.3%
Posição: (12.50, 8.30)
Velocidade: 2.10 m/s
Missão: M-001
======================================================================
```

---

**c) Histórico de telemetria:**
```bash
python3 gc_client_http.py --history <ROVER_ID> --limit <N>
```

**Exemplo:**
```bash
python3 gc_client_http.py --history R-001 --limit 10
```

**Saída esperada:**
```
======================================================================
📜 HISTÓRICO - R-001 (últimas 10 entradas)
======================================================================

[1] 2025-11-25 15:30:45
    Status: IN_MISSION | Bateria: 85.3%
    Posição: (12.50, 8.30)
    Velocidade: 2.10 m/s
    Missão: M-001

[2] 2025-11-25 15:30:43
    Status: IN_MISSION | Bateria: 85.4%
    Posição: (12.30, 8.10)
    Velocidade: 2.05 m/s
    Missão: M-001

  ...
```

---

**d) Listar missões:**
```bash
python3 gc_client_http.py --missions
```

**Saída esperada:**
```
======================================================================
📋 MISSÕES
======================================================================

🔵 NA FILA (8):
  └─ M-010: CAPTURE_IMAGE (30s)
  └─ M-011: MEASURE_RADIATION (50s)

🟢 ATIVAS (1):
  └─ M-001 → R-001
      COLLECT_SAMPLE | Progresso: 45.5% | Tempo: 5.0m

✅ COMPLETAS (2 últimas):
  └─ M-005 → R-002
      COLLECT_SAMPLE | Resultado: SUCCESS | Duração: 40.0s
======================================================================
```

---

**e) Estado do sistema:**
```bash
python3 gc_client_http.py --status
```

**Saída esperada:**
```
🔧 ESTADO DO SISTEMA:
======================================================================

  🖥️  SERVIDORES:
      MissionLink (UDP):    ✓ ATIVO (porta 5000)
      TelemetryStream (TCP): ✓ ATIVO (porta 5001)
      API Observation (TCP): ✓ ATIVO (porta 8080)

  📊 ESTATÍSTICAS:
      Rovers online: 1
      Missões ativas: 1
      Missões completas: 0
      Telemetrias recebidas: 142

  🕐 Timestamp: Sun Nov 24 15:30:50 2025

======================================================================
```

---

## 🧪 Teste Automatizado

### Executar teste completo (valida Fases 3-5):

```bash
cd tests
bash test_phase5_complete.sh
```

**O que o teste faz:**
1. ✅ Verifica todos os ficheiros necessários
2. ✅ Inicia todos os servidores (ML + TS + API)
3. ✅ Conecta um rover de teste
4. ✅ Valida comunicação MissionLink (Fase 3)
5. ✅ Valida TelemetryStream (Fase 4)
6. ✅ Testa todos os comandos do Ground Control (Fase 5)
7. ✅ Monitora sistema por 35 segundos
8. ✅ Gera relatório com estatísticas

**Tempo estimado:** ~45 segundos

**Logs salvos em:** `/tmp/cc_phase5_test/`
- `servers.log` - Logs dos 3 servidores
- `rover.log` - Logs do rover
- `gc_*.log` - Resultados dos comandos Ground Control

---

## 🔍 Verificação Manual

### Verificar portas abertas:
```bash
# Linux
netstat -tuln | grep -E "5000|5001|8080"

# OU
ss -tuln | grep -E "5000|5001|8080"
```

**Saída esperada:**
```
tcp   LISTEN  0.0.0.0:5001
tcp   LISTEN  0.0.0.0:8080
udp            0.0.0.0:5000
```

---

### Verificar processos rodando:
```bash
ps aux | grep -E "(ml_Server|telemetry_server|api_server|ml_Client)" | grep -v grep
```

**Saída esperada:**
```
user  12345  python3 start_all_servers.py
user  12346  python3 ml_Client_binary.py R-001 ...
```

---

### Testar API com netcat (avançado):
```bash
# Enviar comando LIST_ROVERS (0x10) em binário
echo -ne '\x43\x43\x43\x4D\x10\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00' | nc 127.0.0.1 8080 | hexdump -C
```

**Explicação:**
- `0x43434C4D` - Magic number "CCCM"
- `0x10` - Comando LIST_ROVERS
- `0x0000` - Payload size = 0
- `0x00000000` - Checksum (simplificado)
- `0x0000000000` - Padding (5 bytes)

---

## 📊 Protocolo Binário - Referência Rápida

### Comandos API (Ground Control → API Server):

| Comando | Hex | Descrição | Payload Request |
|---------|-----|-----------|-----------------|
| `LIST_ROVERS` | 0x10 | Lista rovers | Vazio |
| `GET_TELEMETRY` | 0x11 | Telemetria rover | rover_id (string) |
| `GET_TELEMETRY_HISTORY` | 0x12 | Histórico | rover_id + limit (uint16) |
| `LIST_MISSIONS` | 0x13 | Lista missões | Vazio |
| `GET_STATUS` | 0x14 | Estado sistema | Vazio |

### Header (16 bytes):
```
[4 bytes: magic] [1 byte: type] [2 bytes: size] [4 bytes: CRC] [5 bytes: padding]
   0x4343434D       0x10-0x14         uint16         uint32          0x00...
```

---

## 🛑 Parar Sistema

### Parar tudo (recomendado):
```bash
pkill -9 -f "python3.*start_all_servers"
pkill -9 -f "python3.*ml_Client"
```

### Parar individualmente:
```bash
# Ctrl+C em cada terminal
# OU
pkill -9 -f "python3.*ml_Server_binary"
pkill -9 -f "python3.*telemetry_server_binary"
pkill -9 -f "python3.*api_server_binary"
pkill -9 -f "python3.*ml_Client_binary"
```

---

## 🎓 Exemplos de Uso

### Cenário 1: Sistema Local Completo

```bash
# Terminal 1
cd nave-mae && python3 start_all_servers.py

# Terminal 2
cd rover && python3 ml_Client_binary.py R-001 127.0.0.1 5000 5001

# Terminal 3 - Consultas
cd ground-control
python3 gc_client_binary.py --status
python3 gc_client_binary.py --rovers
python3 gc_client_binary.py --telemetry R-001
```

---

### Cenário 2: Múltiplos Rovers

```bash
# Terminal 1 - Servidores
cd nave-mae && python3 start_all_servers.py

# Terminal 2 - Rover 1
cd rover && python3 ml_Client_binary.py R-001 127.0.0.1 5000 5001

# Terminal 3 - Rover 2
cd rover && python3 ml_Client_binary.py R-002 127.0.0.1 5000 5001

# Terminal 4 - Rover 3
cd rover && python3 ml_Client_binary.py R-003 127.0.0.1 5000 5001

# Terminal 5 - Ground Control
cd ground-control
python3 gc_client_binary.py --rovers  # Mostra todos os 3 rovers
```

---

### Cenário 3: Monitoramento Contínuo

```bash
# Terminal Ground Control - Loop de monitoramento
cd ground-control

while true; do
    clear
    echo "=== $(date) ==="
    python3 gc_client_binary.py --status
    echo ""
    python3 gc_client_binary.py --rovers
    sleep 5
done
```

---

## 🐛 Troubleshooting

### Problema: "Conexão recusada"
**Solução:**
```bash
# Verificar se servidores estão rodando
ps aux | grep python3 | grep -E "(Server|start_all)"

# Verificar portas
netstat -tuln | grep -E "5000|5001|8080"

# Reiniciar servidores
pkill -9 -f python3
cd nave-mae && python3 start_all_servers.py
```

---

### Problema: "Timeout"
**Solução:**
```bash
# Verificar firewall
sudo ufw status

# Testar conectividade
telnet 127.0.0.1 5000
telnet 127.0.0.1 5001
telnet 127.0.0.1 8080
```

---

### Problema: Rover não aparece em --rovers
**Solução:**
```bash
# Aguardar alguns segundos (rover precisa conectar)
sleep 5

# Verificar logs do rover
tail -f /tmp/cc_phase5_test/rover.log

# Verificar se rover está rodando
ps aux | grep ml_Client_binary
```

---

## 📚 Ficheiros Importantes

### Servidores (nave-mae/):
- `start_all_servers.py` - Launcher unificado ⭐
- `ml_Server_binary.py` - MissionLink (UDP)
- `telemetry_server_binary.py` - TelemetryStream (TCP)
- `api_server_binary.py` - API Observation (TCP)
- `utils_api_binary.py` - Protocolo binário API
- `utils_binary.py` - Protocolo binário ML/TS

### Cliente (rover/):
- `ml_Client_binary.py` - Cliente principal ⭐
- `telemetry_client_binary.py` - Cliente telemetria
- `utils_binary.py` - Protocolo binário

### Ground Control (ground-control/):
- `gc_client_binary.py` - Cliente API ⭐

### Testes (tests/):
- `test_phase5_complete.sh` - Teste completo ⭐
- `demo_ml_ts.sh` - Teste Fases 3+4

---

## ✅ Checklist Rápido

Antes de reportar problemas, verificar:

- [ ] Python 3.8+ instalado
- [ ] Todos os ficheiros .py existem
- [ ] Servidores iniciados (`start_all_servers.py`)
- [ ] Portas 5000, 5001, 8080 abertas
- [ ] Rover conectado com parâmetros corretos
- [ ] Aguardado 5-10 segundos após iniciar rover
- [ ] Teste automatizado executado com sucesso

---

**🎉 Sistema completo e funcional! Todas as fases implementadas!**
