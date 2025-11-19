# Trabalho Prático 2 - Comunicações por Computador# Trabalho Prático 2 - Comunicações por Computador# README - Trabalho Prático 2 - Comunicações por Computador



## Sistema de Comunicação Rover-Nave para Missões Marcianas## Sistema de Comunicação Rover-Nave para Missões Marcianas



**Universidade do Minho - Licenciatura em Engenharia Informática**  **Universidade do Minho - Licenciatura em Engenharia Informática**  

**Grupo:** PL309  

**Ano Letivo:** 2025/2026**Universidade do Minho - 2025/2026**  **Grupo:** PL309  



---**Curso**: Engenharia Informática  **Ano Letivo:** 2025/2026



## 📊 Estado Atual do Projeto**Disciplina**: Comunicações por Computador



**Fases Concluídas:**---

- ✅ **Fase 1:** Preparação e Ambiente (100%) - Topologia CORE com 4 rovers

- ✅ **Fase 2:** Design dos Protocolos (100%) - MissionLink UDP + TelemetryStream TCP---

- ✅ **Fase 3:** Implementação MissionLink (UDP) - **COMPLETO E VALIDADO** com protocolo binário

- ✅ **Fase 4:** Implementação TelemetryStream (TCP) - **COMPLETO E VALIDADO** com protocolo binário## 📊 Estado Atual



**Próxima Fase:**## 📋 Descrição do Projeto

- ⏳ **Fase 5:** API de Observação + Ground Control

- ⏳ **Fase 6:** Testes completos na topologia CORE👉 **[VER ESTADO COMPLETO](ESTADO_ATUAL.md)** - Resumo detalhado do progresso



---Sistema completo de comunicação entre rovers marcianos e uma nave-mãe orbital, implementando protocolos UDP e TCP para controlo de missões e telemetria em tempo real.



## 📋 Descrição do Projeto**Fases Concluídas:**



Desenvolvimento de protocolos de comunicação para uma missão espacial simulada, envolvendo:### Fases do Projeto- ✅ **Fase 1:** Preparação e Ambiente (100%)



- **MissionLink (ML):** Protocolo binário sobre UDP para comunicação crítica de missões (porta 5000)- ✅ **Fase 2:** Design dos Protocolos (100%)

- **TelemetryStream (TS):** Protocolo binário sobre TCP para telemetria contínua (porta 5001)

- **API de Observação:** Interface HTTP/WebSocket para monitorização em tempo real (Fase 5)- ✅ **Fase 1**: Topologia de rede (CORE) com 4 rovers

- **Ground Control:** Aplicação de visualização dos dados da missão (Fase 5)

- ✅ **Fase 2**: Design de protocolos (MissionLink UDP + TelemetryStream TCP)**Próxima Fase:**

**Características dos Protocolos:**

- 🔒 **CRC32** para validação de integridade- ✅ **Fase 3**: Implementação MissionLink (UDP) - **COMPLETO E VALIDADO**- 🔜 **Fase 3:** Implementação MissionLink (UDP)

- 📦 **Formato binário** eficiente (64-67% menor que JSON)

- 🔄 **Reconexão automática** para robustez- ⏳ **Fase 4**: Implementação TelemetryStream (TCP)

- 🧵 **Multi-threading** para operação paralela

- 📊 **Telemetria em tempo real** a cada 2 segundos- ⏳ **Fase 5**: API de Observação + Ground Control---



---- ⏳ **Fase 6**: Testes na topologia CORE



## 🗂️ Estrutura do Projeto## 📋 Descrição do Projeto



```---

CC/Trabalho/

├── core-config/          # Configuração da topologia COREDesenvolvimento de protocolos de comunicação para uma missão espacial simulada, envolvendo:

│   └── topologia.imn

├── docs/                 # Documentação## 🚀 Início Rápido- **MissionLink (ML):** Protocolo sobre UDP para comunicação crítica de missões

│   ├── PROTOCOLO_BINARIO_COMPLETO.md  # Especificação MissionLink binário

│   ├── TELEMETRY_BINARY.md             # Especificação TelemetryStream binário- **TelemetryStream (TS):** Protocolo sobre TCP para telemetria contínua

│   ├── FASE4_COMPLETA.md               # Documentação Fase 4

│   └── ...### Pré-requisitos- **API de Observação:** Interface HTTP/WebSocket para monitorização em tempo real

├── tests/                # Scripts de teste

│   ├── test_server_binary.py- Python 3.8+- **Ground Control:** Aplicação de visualização dos dados da missão

│   ├── test_client_binary.py

│   └── ...- Rede local ou topologia CORE

├── nave-mae/             # Código servidor Nave-Mãe

│   ├── ml_Server_binary.py---

│   ├── telemetry_server_binary.py

│   ├── mission_manager.py### Executar Servidor (Nave-Mãe)

│   └── utils_binary.py

├── rover/                # Código cliente Rover```bash## 🗂️ Estrutura do Projeto

│   ├── ml_Client_binary.py

│   ├── telemetry_client_binary.pycd nave-mae

│   ├── rover_sim.py

│   └── utils_binary.pypython3 ml_Server.py```

└── ground-control/       # Ground Control (Fase 5)

``````CC/Trabalho/



---├── core-config/          # Configuração da topologia CORE



## 🚀 Início Rápido### Executar Rover│   └── topologia.imn



### Pré-requisitos```bash├── docs/                 # Documentação

- Python 3.8+

- Rede local ou topologia COREcd rover│   ├── fase1_definicoes.md



### Executar Sistema Completo (MissionLink + TelemetryStream)python3 ml_Client.py <rover_id> <nave_ip> <nave_port>│   ├── fase2_protocolos.md



**Terminal 1 - Servidor Nave-Mãe:**│   ├── fase2_exemplos_codigo.md

```bash

cd nave-mae# Exemplo:│   ├── topologia.md

python3 ml_Server_binary.py

```python3 ml_Client.py R-001 127.0.0.1 5000│   └── ips.txt



**Terminal 2 - Rover:**```├── tests/                # Scripts de teste

```bash

cd rover│   └── test_connectivity.sh

python3 ml_Client_binary.py <rover_id> <nave_ip> <ml_port> <ts_port>

### Testes Rápidos├── nave-mae/             # Código servidor Nave-Mãe (Fase 3+)

# Exemplo:

python3 ml_Client_binary.py R-001 127.0.0.1 5000 5001```bash│   └── utils.py

```

# Teste completo do ciclo (60 segundos)├── rover/                # Código cliente Rover (Fase 3+)

### Testes Standalone

./tests/run_full_test.sh│   └── utils.py

**Testar apenas TelemetryStream:**

```bash├── ground-control/       # Código Ground Control (Fase 5+)

# Terminal 1 - Servidor TS

cd tests# Teste de conectividade├── Enunciado.md          # Enunciado do trabalho

python3 test_server_binary.py

./tests/test_connectivity.sh├── FASE1_CHECKLIST.md    # Checklist Fase 1

# Terminal 2 - Cliente TS

python3 test_client_binary.py```└── README.md             # Este ficheiro

```

```

---

---

## 📚 Documentação

---

### Protocolos

- **[Protocolo MissionLink Binário](docs/PROTOCOLO_BINARIO_COMPLETO.md)** - Especificação completa do ML## 📁 Estrutura do Projeto

- **[Protocolo TelemetryStream Binário](docs/TELEMETRY_BINARY.md)** - Especificação completa do TS

## 📅 Plano de Trabalho (8 Semanas)

### Fases Implementadas

- **[Fase 1 - Preparação](docs/FASE1_PREPARACAO.md)** - Topologia CORE```

- **[Fase 2 - Design](docs/DESIGN_PROTOCOLOS.md)** - Design dos protocolos

- **[Fase 3 - MissionLink](docs/PROTOCOLO_BINARIO_COMPLETO.md)** - Implementação MLCC/Trabalho/| Fase | Descrição | Duração | Estado |

- **[Fase 4 - TelemetryStream](docs/FASE4_COMPLETA.md)** - Implementação TS

├── README.md                    # Este ficheiro|------|-----------|---------|--------|

### Testes e Validação

- **[Como Testar](docs/COMO_TESTAR.md)** - Guia de testes├── Enunciado.md                 # Enunciado do trabalho| **1** | Preparação e Ambiente | 1 semana | ✅ Concluída |

- **[Validação Bateria](docs/VALIDACAO_BATERIA.md)** - Validação preventiva de bateria

│| **2** | Design dos Protocolos | 1 semana | 🔜 Próxima |

---

├── nave-mae/                    # Servidor (Nave-Mãe)| **3** | Implementação MissionLink (UDP) | 2 semanas | ⏳ Pendente |

## 🎯 Funcionalidades Implementadas

│   ├── ml_Server.py            # Servidor MissionLink (UDP)| **4** | Implementação TelemetryStream (TCP) | 1 semana | ⏳ Pendente |

### MissionLink (UDP - Porta 5000)

- ✅ Protocolo binário com CRC32│   ├── mission_manager.py      # Gestor de missões| **5** | API Observação e Ground Control | 1 semana | ⏳ Pendente |

- ✅ Mensagens: REGISTER, MISSION_REQUEST, MISSION_DATA, MISSION_COMPLETE, ERROR

- ✅ Validação preventiva de bateria│   └── utils.py                # Funções auxiliares| **6** | Integração e Testes | 1 semana | ⏳ Pendente |

- ✅ Gestão automática de missões

- ✅ Controlo de timeout e retransmissão│| **7** | Documentação Final | 1 semana | ⏳ Pendente |

- ✅ Simulador de rover completo

├── rover/                       # Cliente (Rover)

### TelemetryStream (TCP - Porta 5001)

- ✅ Protocolo binário com CRC32│   ├── ml_Client.py            # Cliente MissionLink (UDP)---

- ✅ Telemetria contínua (2 segundos)

- ✅ Múltiplos rovers em paralelo│   ├── rover_sim.py            # Simulador de rover

- ✅ Reconexão automática

- ✅ Thread-safe com locks│   └── utils.py                # Funções auxiliares## 🛰️ Topologia da Rede

- ✅ Integração com RoverSimulator

│

### Simulação de Rover

- ✅ Estados: IDLE, WAITING, IN_MISSION, CHARGING, ERROR├── tests/                       # Scripts de teste```

- ✅ Consumo realista de bateria (3%/s em missão)

- ✅ Movimento e velocidade simulados│   ├── run_full_test.sh        # Teste completo do protocolo                        [Satélite-1]

- ✅ Temperatura variável (40-50°C)

- ✅ Progresso de missão detalhado│   ├── test_connectivity.sh    # Teste de conectividade                       /      ║      \



---│   └── ml_Client_quicktest.py  # Cliente para testes rápidos    [Ground-Control] - [Nave-Mãe] - [Satélite-2] - [Rover-2]



## 📊 Comparação Protocolos│                                  \              \



| Aspecto | MissionLink (UDP) | TelemetryStream (TCP) |├── docs/                        # Documentação                                   [Rover-1]      [Rover-3]

|---------|-------------------|------------------------|

| **Porta** | 5000 | 5001 |│   ├── fase1/                  # Documentação Fase 1```

| **Protocolo** | UDP | TCP |

| **Formato** | Binário (CRC32) | Binário (CRC32) |│   ├── fase2/                  # Documentação Fase 2

| **Tamanho** | 16+N bytes | 54-75 bytes |

| **Uso** | Comandos críticos | Monitorização contínua |│   ├── fase3/                  # Documentação Fase 3**Elementos:**

| **Frequência** | Sob demanda | A cada 2 segundos |

| **Fiabilidade** | Timeout + retries | TCP garantido |│   ├── topologia.md            # Diagrama de rede- 1 Nave-Mãe (servidor)

| **Prioridade** | Alta | Média |

│   ├── fase2_protocolos.md     # Especificação dos protocolos- 1 Ground Control (cliente API)

---

│   └── ...- 3 Satélites (routers em malha)

## 🛠️ Desenvolvimento

│- 4 Rovers (clientes)

### Próximos Passos (Fase 5)

1. **API de Observação HTTP/REST**├── core-config/                 # Configurações CORE

   - Endpoint `/rovers` - Lista de rovers conectados

   - Endpoint `/missions` - Missões ativas/completas└── ground-control/              # (Futuro) Interface de controlo---

   - Endpoint `/telemetry` - Última telemetria de cada rover

   - WebSocket para updates em tempo real```



2. **Ground Control**## 🚀 Como Executar (Fase 1)

   - Aplicação CLI ou Web para visualização

   - Mapa de posições dos rovers---

   - Gráficos de bateria e temperatura

   - Log de eventos e missões### 1. Abrir o CORE



3. **Testes em CORE**## 🔌 Protocolo MissionLink (UDP)```bash

   - Deploy completo na topologia

   - Testes com IPs reais (10.0.10.20)sudo core-gui

   - Validação de latência e throughput

   - Teste com 4 rovers simultâneos### Porta```



---- **5000** (UDP)



## 👥 Grupo PL309### 2. Carregar a topologia



**Alunos:**### Tipos de Mensagens```

- [Seus nomes aqui]

File → Open → core-config/topologia.imn

**Universidade do Minho - Engenharia Informática**  

**Disciplina:** Comunicações por Computador  | Tipo | Direção | Descrição |```

**Ano Letivo:** 2025/2026

|------|---------|-----------|

---

| `REQUEST_MISSION` | Rover → Nave | Pedir nova missão (apenas em IDLE) |### 3. Iniciar a sessão

## 📝 Notas

| `MISSION_ASSIGNMENT` | Nave → Rover | Atribuir missão |```

- Todos os protocolos usam **formato binário** para eficiência

- Implementação completa de **CRC32** para validação| `MISSION_UPDATE` | Rover → Nave | Update de progresso (periódico) |Clicar no botão "Start" (▶️)

- Sistema **thread-safe** para operação paralela

- **Reconexão automática** para robustez| `MISSION_COMPLETE` | Rover → Nave | Missão concluída |```

- Código **limpo e documentado** para manutenção

| `ACK` | Bidirecionado | Confirmação |

**Estado:** ✅ **FASE 4 COMPLETA**  

**Última Atualização:** 19 de Novembro de 2025| `NACK` | Nave → Rover | Rejeição (com código de erro) |### 4. Testar conectividade


Em cada terminal de nó no CORE:

### Formato da Mensagem (JSON)```bash

```json# Verificar IP

{ip addr

  "type": "REQUEST_MISSION",

  "rover_id": "R-001",# Testar ping

  "seq_num": 1,ping -c 5 <IP_destino>

  "timestamp": 1699123456.789,

  "data": {},# Verificar rota

  "checksum": "a3f5b2c1"traceroute <IP_destino>

}```

```

---

### Mecanismos de Fiabilidade (UDP)

1. ✅ **Números de sequência** (`seq_num`)## 🔧 Tecnologias e Ferramentas

2. ✅ **ACK/NACK** automáticos

3. ✅ **Checksum** SHA256 (8 caracteres)- **Emulação de Rede:** CORE (Common Open Research Emulator)

4. ✅ **Timeout + Retransmissão** (3s, máx 5 tentativas)- **Linguagem:** Python 3.x

5. ✅ **Deteção de duplicados** (últimos 100 seq_num)- **Protocolos:** UDP, TCP, HTTP/WebSocket

- **Bibliotecas:** socket, flask/fastapi, requests

---

---

## 🤖 Rover Simulator

## 📚 Documentação

### Estados

- `IDLE`: Disponível para missão### Documentação por Fases

- `IN_MISSION`: Executando missão- **[Fase 1 - Definições](docs/fase1_definicoes.md)** - Missões, telemetria e bateria básica

- `CHARGING`: Recarregando bateria- **[Fase 2 - Protocolos](docs/fase2_protocolos.md)** - Design ML (UDP) e TS (TCP)

- `ERROR`: Erro crítico- **[Fase 2 - Exemplos de Código](docs/fase2_exemplos_codigo.md)** - Código base para implementação



### Comportamento### Funcionalidades Opcionais (Fases 5-6)

- **REQUEST_MISSION**: Apenas quando `status = IDLE`- **[Funcionalidades Avançadas](docs/funcionalidades_avancadas.md)** - Painéis solares, ciclo dia/noite (opcional)

- **MISSION_UPDATE**: A cada 120 segundos durante missão

- **MISSION_COMPLETE**: Ao atingir 100% de progresso### Referência

- **Recarga automática**: Se bateria < 20%- **[Enunciado Completo](Enunciado.md)** - Especificação oficial do trabalho

- **[Topologia da Rede](docs/topologia.md)** - Diagrama e configuração da rede

### Simulação- **[Tabela de IPs](docs/ips.txt)** - Endereços IP de todos os nós

- **Bateria**: Drain de 0.03%-0.10%/s (depende do tipo de missão)

- **GPS**: Movimento simulado a 0.5 m/s### Estado do Projeto

- **Progresso**: Linear baseado em tempo decorrido- **[Checklist Fase 1](FASE1_CHECKLIST.md)** - ✅ Concluída

- **[Checklist Fase 2](FASE2_CHECKLIST.md)** - ✅ Concluída

---

---

## 🧪 Testes

## ✅ Fase 1 - Concluída

### Teste Completo (Recomendado)

```bash**Realizações:**

./tests/run_full_test.sh- ✅ Topologia criada e configurada no CORE

```- ✅ Links configurados com delay, loss, jitter

- ✅ Estrutura de diretórios criada

**O que testa:**- ✅ Documentação inicial preparada

- ✅ REQUEST → ASSIGNMENT → ACK- ✅ Scripts de teste desenvolvidos

- ✅ 4 updates periódicos (15s, 30s, 45s, 60s)

- ✅ MISSION_COMPLETE**Próximos Passos:**

- ✅ Rover volta a IDLE e pede nova missão- Fase 2: Design dos protocolos ML e TS

- Definir formato das mensagens

**Duração**: 90 segundos (missão de teste com 60s)- Criar diagramas de sequência



### Teste Manual (Produção)---

```bash

# Terminal 1: Servidor## 👥 Equipa

cd nave-mae

python3 ml_Server.py- **Elemento 1:** Carlos Miguel Lopes Silva - A106792

- **Elemento 2:** Francisco Luís Veloso Soares - A106882

# Terminal 2: Rover- **Elemento 3:** Nuno Francisco Rocha Soares - A107366

cd rover

python3 ml_Client.py R-001 127.0.0.1 5000---

```

## 📝 Notas

**Nota**: Missões em produção têm 1800-3600 segundos. Use o teste rápido para validação.

- Duração total: 8 semanas

---- Entrega: 13/12/2025

- Plataforma: e-learning UC Comunicações por Computador

## 📊 Estatísticas

---

### Implementação Atual (Fase 3)

- **Linhas de código**: ~1,800 linhas Python**Última Atualização:** 29 de Outubro de 2025

- **Ficheiros principais**: 5 módulos
- **Testes**: 3 scripts automatizados
- **Documentação**: 15+ documentos

### Funcionalidades Implementadas
- ✅ Servidor UDP (Nave-Mãe)
- ✅ Cliente UDP (Rover)
- ✅ Mission Manager com auto-geração
- ✅ Simulador de rover (bateria, GPS, progresso)
- ✅ 5 mecanismos de fiabilidade UDP
- ✅ Comportamento IDLE-only REQUEST
- ✅ Ciclo completo testado e validado

---

## 📖 Documentação Detalhada

### Fase 3 (MissionLink)
- [`docs/fase3/TESTE_COMPLETO_VALIDADO.md`](docs/fase3/TESTE_COMPLETO_VALIDADO.md) - Resultados dos testes
- [`docs/fase3/FASE3_COMPLETA.md`](docs/fase3/FASE3_COMPLETA.md) - Resumo da implementação
- [`docs/fase3/VALIDACAO_FASE3.md`](docs/fase3/VALIDACAO_FASE3.md) - Validação técnica

### Protocolos
- [`docs/fase2_protocolos.md`](docs/fase2_protocolos.md) - Especificação completa
- [`docs/CONTROLO_ERROS_UDP.md`](docs/CONTROLO_ERROS_UDP.md) - Mecanismos de fiabilidade

### Topologia
- [`docs/topologia.md`](docs/topologia.md) - Diagrama de rede CORE

---

## 🐛 Resolução de Problemas

### Porta 5000 já em uso
```bash
# Ver processo usando a porta
lsof -i :5000

# Parar processo
pkill -f "ml_Server.py"
```

### Rover não conecta
```bash
# Testar conectividade
./tests/test_connectivity.sh
```

### Missões muito longas nos testes
```bash
# Use o cliente de teste rápido (60s em vez de 1800s)
./tests/run_full_test.sh
```

---

## 🔜 Próximas Fases

### Fase 4: TelemetryStream (TCP)
- [ ] Servidor TCP (porta 6000)
- [ ] Cliente TCP no rover
- [ ] Streaming contínuo de telemetria (5-10s)
- [ ] Reconnect automático

### Fase 5: API + Ground Control
- [ ] API REST (Flask, porta 8000)
- [ ] 6 endpoints de observação
- [ ] Interface web ou CLI

### Fase 6: Deploy CORE
- [ ] Configurar IPs (10.0.x.x)
- [ ] Testar 4 rovers simultâneos
- [ ] Validação final

---

**Última atualização**: 4 de Novembro de 2025  
**Status**: ✅ Fase 3 completa e validada
