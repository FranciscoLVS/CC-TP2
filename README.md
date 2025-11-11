# Trabalho Prático 2 - Comunicações por Computador# README - Trabalho Prático 2 - Comunicações por Computador

## Sistema de Comunicação Rover-Nave para Missões Marcianas

**Universidade do Minho - Licenciatura em Engenharia Informática**  

**Universidade do Minho - 2025/2026**  **Grupo:** PL309  

**Curso**: Engenharia Informática  **Ano Letivo:** 2025/2026

**Disciplina**: Comunicações por Computador

---

---

## 📊 Estado Atual

## 📋 Descrição do Projeto

👉 **[VER ESTADO COMPLETO](ESTADO_ATUAL.md)** - Resumo detalhado do progresso

Sistema completo de comunicação entre rovers marcianos e uma nave-mãe orbital, implementando protocolos UDP e TCP para controlo de missões e telemetria em tempo real.

**Fases Concluídas:**

### Fases do Projeto- ✅ **Fase 1:** Preparação e Ambiente (100%)

- ✅ **Fase 2:** Design dos Protocolos (100%)

- ✅ **Fase 1**: Topologia de rede (CORE) com 4 rovers

- ✅ **Fase 2**: Design de protocolos (MissionLink UDP + TelemetryStream TCP)**Próxima Fase:**

- ✅ **Fase 3**: Implementação MissionLink (UDP) - **COMPLETO E VALIDADO**- 🔜 **Fase 3:** Implementação MissionLink (UDP)

- ⏳ **Fase 4**: Implementação TelemetryStream (TCP)

- ⏳ **Fase 5**: API de Observação + Ground Control---

- ⏳ **Fase 6**: Testes na topologia CORE

## 📋 Descrição do Projeto

---

Desenvolvimento de protocolos de comunicação para uma missão espacial simulada, envolvendo:

## 🚀 Início Rápido- **MissionLink (ML):** Protocolo sobre UDP para comunicação crítica de missões

- **TelemetryStream (TS):** Protocolo sobre TCP para telemetria contínua

### Pré-requisitos- **API de Observação:** Interface HTTP/WebSocket para monitorização em tempo real

- Python 3.8+- **Ground Control:** Aplicação de visualização dos dados da missão

- Rede local ou topologia CORE

---

### Executar Servidor (Nave-Mãe)

```bash## 🗂️ Estrutura do Projeto

cd nave-mae

python3 ml_Server.py```

```CC/Trabalho/

├── core-config/          # Configuração da topologia CORE

### Executar Rover│   └── topologia.imn

```bash├── docs/                 # Documentação

cd rover│   ├── fase1_definicoes.md

python3 ml_Client.py <rover_id> <nave_ip> <nave_port>│   ├── fase2_protocolos.md

│   ├── fase2_exemplos_codigo.md

# Exemplo:│   ├── topologia.md

python3 ml_Client.py R-001 127.0.0.1 5000│   └── ips.txt

```├── tests/                # Scripts de teste

│   └── test_connectivity.sh

### Testes Rápidos├── nave-mae/             # Código servidor Nave-Mãe (Fase 3+)

```bash│   └── utils.py

# Teste completo do ciclo (60 segundos)├── rover/                # Código cliente Rover (Fase 3+)

./tests/run_full_test.sh│   └── utils.py

├── ground-control/       # Código Ground Control (Fase 5+)

# Teste de conectividade├── Enunciado.md          # Enunciado do trabalho

./tests/test_connectivity.sh├── FASE1_CHECKLIST.md    # Checklist Fase 1

```└── README.md             # Este ficheiro

```

---

---

## 📁 Estrutura do Projeto

## 📅 Plano de Trabalho (8 Semanas)

```

CC/Trabalho/| Fase | Descrição | Duração | Estado |

├── README.md                    # Este ficheiro|------|-----------|---------|--------|

├── Enunciado.md                 # Enunciado do trabalho| **1** | Preparação e Ambiente | 1 semana | ✅ Concluída |

│| **2** | Design dos Protocolos | 1 semana | 🔜 Próxima |

├── nave-mae/                    # Servidor (Nave-Mãe)| **3** | Implementação MissionLink (UDP) | 2 semanas | ⏳ Pendente |

│   ├── ml_Server.py            # Servidor MissionLink (UDP)| **4** | Implementação TelemetryStream (TCP) | 1 semana | ⏳ Pendente |

│   ├── mission_manager.py      # Gestor de missões| **5** | API Observação e Ground Control | 1 semana | ⏳ Pendente |

│   └── utils.py                # Funções auxiliares| **6** | Integração e Testes | 1 semana | ⏳ Pendente |

│| **7** | Documentação Final | 1 semana | ⏳ Pendente |

├── rover/                       # Cliente (Rover)

│   ├── ml_Client.py            # Cliente MissionLink (UDP)---

│   ├── rover_sim.py            # Simulador de rover

│   └── utils.py                # Funções auxiliares## 🛰️ Topologia da Rede

│

├── tests/                       # Scripts de teste```

│   ├── run_full_test.sh        # Teste completo do protocolo                        [Satélite-1]

│   ├── test_connectivity.sh    # Teste de conectividade                       /      ║      \

│   └── ml_Client_quicktest.py  # Cliente para testes rápidos    [Ground-Control] - [Nave-Mãe] - [Satélite-2] - [Rover-2]

│                                  \              \

├── docs/                        # Documentação                                   [Rover-1]      [Rover-3]

│   ├── fase1/                  # Documentação Fase 1```

│   ├── fase2/                  # Documentação Fase 2

│   ├── fase3/                  # Documentação Fase 3**Elementos:**

│   ├── topologia.md            # Diagrama de rede- 1 Nave-Mãe (servidor)

│   ├── fase2_protocolos.md     # Especificação dos protocolos- 1 Ground Control (cliente API)

│   └── ...- 3 Satélites (routers em malha)

│- 4 Rovers (clientes)

├── core-config/                 # Configurações CORE

└── ground-control/              # (Futuro) Interface de controlo---

```

## 🚀 Como Executar (Fase 1)

---

### 1. Abrir o CORE

## 🔌 Protocolo MissionLink (UDP)```bash

sudo core-gui

### Porta```

- **5000** (UDP)

### 2. Carregar a topologia

### Tipos de Mensagens```

File → Open → core-config/topologia.imn

| Tipo | Direção | Descrição |```

|------|---------|-----------|

| `REQUEST_MISSION` | Rover → Nave | Pedir nova missão (apenas em IDLE) |### 3. Iniciar a sessão

| `MISSION_ASSIGNMENT` | Nave → Rover | Atribuir missão |```

| `MISSION_UPDATE` | Rover → Nave | Update de progresso (periódico) |Clicar no botão "Start" (▶️)

| `MISSION_COMPLETE` | Rover → Nave | Missão concluída |```

| `ACK` | Bidirecionado | Confirmação |

| `NACK` | Nave → Rover | Rejeição (com código de erro) |### 4. Testar conectividade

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
