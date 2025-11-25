# Trabalho Prático 2 - Comunicações por Computador

## Sistema de Comunicação Rover-Nave para Missões Marcianas

**Universidade do Minho - Engenharia Informática**  
**Grupo:** PL309  
**Ano Letivo:** 2025/2026

---

## 📊 Estado Atual do Projeto

**Fases Concluídas:**

- ✅ **Fase 1:** Preparação e Ambiente (100%) - Topologia CORE com 4 rovers
- ✅ **Fase 2:** Design dos Protocolos (100%) - MissionLink UDP + TelemetryStream TCP
- ✅ **Fase 3:** Implementação MissionLink (UDP) - **COMPLETO E VALIDADO**
- ✅ **Fase 4:** Implementação TelemetryStream (TCP) - **COMPLETO E VALIDADO**
- ✅ **Fase 5:** API de Observação + Ground Control (HTTP/JSON) - **COMPLETO E VALIDADO**

**Próxima Fase:**

- 🔜 **Fase 6:** Integração e Testes na Topologia CORE

---

## 📋 Descrição do Projeto

Sistema completo de comunicação entre rovers marcianos e uma nave-mãe orbital, implementando:

- **MissionLink (ML):** Protocolo binário sobre UDP para comunicação crítica de missões (porta 5000)
- **TelemetryStream (TS):** Protocolo binário sobre TCP para telemetria contínua (porta 5001)
- **API de Observação:** Interface HTTP REST/JSON para monitorização (porta 8080) ✅
- **Ground Control:** Cliente CLI para visualização dos dados da missão ✅

**Características dos Protocolos:**

- 🔒 **CRC32** para validação de integridade
- 📦 **Formato binário** eficiente (64-67% menor que JSON)
- 🔄 **Reconexão automática** para robustez
- 🧵 **Multi-threading** para operação paralela
- 📊 **Telemetria em tempo real** a cada 2 segundos
- 🌐 **API HTTP/JSON** para observação e monitorização

---

## 🗂️ Estrutura do Projeto

```
CC/Trabalho/
├── README.md                     # Este ficheiro
├── Enunciado.md                  # Enunciado do trabalho
│
├── nave-mae/                     # Servidor (Nave-Mãe)
│   ├── ml_Server_binary.py       # Servidor MissionLink (UDP - porta 5000)
│   ├── telemetry_server_binary.py # Servidor TelemetryStream (TCP - porta 5001)
│   ├── api_server_http.py        # API REST (HTTP - porta 8080) ✅
│   ├── mission_manager.py        # Gestor de missões
│   ├── start_all_servers.py      # Launcher unificado dos 3 servidores
│   └── utils_binary.py           # Funções auxiliares protocolos binários
│
├── rover/                        # Cliente (Rover)
│   ├── ml_Client_binary.py       # Cliente MissionLink + TelemetryStream
│   ├── rover_sim.py              # Simulador de rover
│   └── utils_binary.py           # Funções auxiliares protocolos binários
│
├── ground-control/               # Ground Control (Observação)
│   └── gc_client_http.py         # Cliente CLI HTTP/JSON ✅
│
├── tests/                        # Scripts de teste
│   ├── test_phase3_complete.sh   # Testes MissionLink
│   ├── test_phase4_complete.sh   # Testes TelemetryStream
│   └── test_phase5_complete.sh   # Testes API HTTP ✅
│
├── docs/                         # Documentação
│   ├── PROTOCOLO_BINARIO_COMPLETO.md  # Especificação MissionLink
│   ├── TELEMETRY_BINARY.md            # Especificação TelemetryStream
│   ├── FASE3_COMPLETA.md              # Documentação Fase 3
│   ├── FASE4_COMPLETA.md              # Documentação Fase 4
│   ├── FASE5_API_OBSERVACAO.md        # Documentação Fase 5 ✅
│   └── ...
│
└── core-config/                  # Configurações CORE
    └── topologia.imn             # Topologia de rede
```

---

## 🚀 Início Rápido

### Pré-requisitos

- Python 3.8+
- Biblioteca `requests` (para Ground Control): `pip3 install requests`
- Rede local ou topologia CORE (para testes completos)

---

### Executar Sistema Completo

**Terminal 1 - Nave-Mãe (3 servidores):**
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/nave-mae
python3 start_all_servers.py
```

Isto inicia:
- MissionLink Server (UDP porta 5000)
- TelemetryStream Server (TCP porta 5001)
- API Server (HTTP porta 8080) ✅

**Terminal 2 - Rover:**
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/rover
python3 ml_Client_binary.py R-001 127.0.0.1 5000 5001
```

**Terminal 3 - Ground Control (Observação):** ✅
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/ground-control

# Configurar IP da nave-mãe (opcional, default: 127.0.0.1)
export API_HOST="10.0.5.21"  # Para ambiente CORE

# Ver estado geral
python3 gc_client_http.py --status

# Listar rovers
python3 gc_client_http.py --rovers

# Ver telemetria
python3 gc_client_http.py --telemetry R-001

# Listar missões
python3 gc_client_http.py --missions

# Ou especificar host diretamente
python3 gc_client_http.py --host 10.0.5.21 --status
```

---

## 🌐 API REST de Observação (Fase 5) ✅

### Endpoints Disponíveis

Base URL: `http://127.0.0.1:8080`

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `/status` | GET | Estado geral do sistema (servidores, rovers conectados, missões) |
| `/rovers` | GET | Lista de rovers ativos com telemetria |
| `/telemetry/<id>` | GET | Telemetria atual de um rover específico |
| `/history/<id>?limit=N` | GET | Histórico de telemetria (501 - feature opcional) |
| `/missions` | GET | Missões na fila, ativas e completas |

### Exemplo de Uso

```bash
# Via curl
curl http://127.0.0.1:8080/status | python3 -m json.tool

# Via cliente CLI (recomendado)
python3 gc_client_http.py --status
```

**Documentação completa**: [`docs/FASE5_API_OBSERVACAO.md`](docs/FASE5_API_OBSERVACAO.md)

---

## 🧪 Testes

### Testes Automatizados

```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/tests

# Testar MissionLink (Fase 3)
./test_phase3_complete.sh

# Testar TelemetryStream (Fase 4)
./test_phase4_complete.sh

# Testar API HTTP (Fase 5) ✅
./test_phase5_complete.sh
```

### Testes Manuais

Ver instruções em cada ficheiro de documentação:
- **Fase 3**: [`docs/FASE3_COMPLETA.md`](docs/FASE3_COMPLETA.md)
- **Fase 4**: [`docs/FASE4_COMPLETA.md`](docs/FASE4_COMPLETA.md)
- **Fase 5**: [`docs/FASE5_API_OBSERVACAO.md`](docs/FASE5_API_OBSERVACAO.md) ✅

---

## 📚 Documentação Completa

### Protocolos

- **[Protocolo MissionLink Binário](docs/PROTOCOLO_BINARIO_COMPLETO.md)** - UDP com CRC32
- **[Protocolo TelemetryStream Binário](docs/TELEMETRY_BINARY.md)** - TCP com CRC32
- **[API REST HTTP/JSON](docs/FASE5_API_OBSERVACAO.md)** - Observação Ground Control ✅

### Fases do Projeto

- **[Fase 3 - MissionLink](docs/FASE3_COMPLETA.md)** - Implementação UDP
- **[Fase 4 - TelemetryStream](docs/FASE4_COMPLETA.md)** - Implementação TCP
- **[Fase 5 - API + Ground Control](docs/FASE5_API_OBSERVACAO.md)** - HTTP REST ✅

### Topologia

- **[Topologia CORE](docs/topologia.md)** - Diagrama de rede
- **[Endereços IP](docs/ips.txt)** - Tabela de IPs dos nós

---

## 📊 Comparação de Protocolos

| Aspecto | MissionLink (UDP) | TelemetryStream (TCP) | API Observation (HTTP) |
|---------|-------------------|-----------------------|------------------------|
| **Porta** | 5000 | 5001 | 8080 ✅ |
| **Protocolo** | UDP | TCP | HTTP/JSON ✅ |
| **Formato** | Binário (CRC32) | Binário (CRC32) | JSON ✅ |
| **Uso** | Comandos críticos | Telemetria contínua | Observação/Admin ✅ |
| **Frequência** | Sob demanda | 2 segundos | Sob demanda ✅ |
| **Clientes** | Rovers | Rovers | Ground Control ✅ |

---

## 🎯 Funcionalidades Implementadas

### Fase 3 - MissionLink (UDP)
- ✅ Protocolo binário com CRC32
- ✅ 5 tipos de mensagens (REGISTER, REQUEST, ASSIGN, UPDATE, COMPLETE)
- ✅ Validação preventiva de bateria
- ✅ Gestão automática de fila de missões
- ✅ Retransmissão e timeout

### Fase 4 - TelemetryStream (TCP)
- ✅ Protocolo binário com CRC32
- ✅ Telemetria contínua (2 segundos)
- ✅ Múltiplos rovers em paralelo
- ✅ Reconexão automática
- ✅ Thread-safe com locks

### Fase 5 - API + Ground Control ✅
- ✅ API REST (HTTP/JSON)
- ✅ 5 endpoints funcionais
- ✅ Cliente CLI com 5 comandos
- ✅ Acesso direto aos dados ML/TS
- ✅ Múltiplos clientes simultâneos

---

## 🛠️ Próximos Passos (Fase 6)

1. **Integração CORE**
   - Deploy na topologia com 4 rovers
   - Testar com IPs reais (10.0.x.x)
   - Validar com latência e perda de pacotes

2. **Testes de Stress**
   - 4 rovers simultâneos
   - Múltiplas missões em paralelo
   - Reconexões durante operação

3. **Validação Final**
   - Medição de throughput
   - Análise de logs
   - Documentação final

---

## 🧪 Testar Mecanismos de Retransmissão

Para observar claramente as **retransmissões UDP** do MissionLink em ação:

### Opção 1: Aumentar Loss na Topologia CORE
```
# Na GUI do CORE, editar links:
# - Right-click no link → Configure
# - BER (Bit Error Rate): 15.0 (15% de perda)
# - Delay: Manter 100-150ms
# - Aplicar e observar logs
```

### Opção 2: Usar tc (Traffic Control) num Rover
```bash
# Dentro de um nó rover no CORE:
sudo tc qdisc add dev eth0 root netem loss 20% delay 100ms

# Remover após testes:
sudo tc qdisc del dev eth0 root
```

### O que observar:
- **Nave-Mãe**: Pacotes duplicados detectados ("[ML Server] ⚠️ Mensagem duplicada")
- **Rover**: Retransmissões ("[R-001] ⚠️ Sem resposta, retransmitindo...")
- **Timeout**: 3s por tentativa, máximo 5 tentativas
- **Com 5% loss**: ~26% probabilidade de ver retransmissão em 1 minuto
- **Com 20% loss**: ~67% probabilidade de retransmissão imediata

### Configurações Atuais:
```python
ML_TIMEOUT = 3.0       # Timeout por tentativa
ML_MAX_RETRIES = 5     # Máximo de retransmissões
UPDATE_INTERVAL = 10   # Segundos entre mission updates
```

---

## 👥 Grupo PL309

**Universidade do Minho - Engenharia Informática**  
**Disciplina:** Comunicações por Computador  
**Ano Letivo:** 2025/2026

---

## 📝 Notas

- Todos os protocolos rover↔nave usam **formato binário** para eficiência
- API de observação usa **HTTP/JSON** para facilidade de integração ✅
- Sistema **thread-safe** para operação paralela
- **Reconexão automática** implementada em todos os protocolos
- Código **limpo e documentado** para manutenção

---

**Estado:** ✅ **FASE 5 COMPLETA**  
**Última Atualização:** 25 de Novembro de 2025
