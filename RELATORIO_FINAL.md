# Relatório Técnico
## Sistema de Comunicação Rover-Nave para Missões Marcianas

---

**Trabalho Prático 2**  
**Comunicações por Computador**

**Universidade do Minho**  
**Escola de Engenharia**  
**Licenciatura em Engenharia Informática**

**Ano Letivo 2024/2025**

---

**Data de Entrega:** 1 de dezembro de 2025

---

<div style="page-break-after: always;"></div>

## Índice

1. [Introdução](#1-introdução)
2. [Fase 1: Preparação e Ambiente](#2-fase-1-preparação-e-ambiente)
3. [Fase 2: Design dos Protocolos](#3-fase-2-design-dos-protocolos)
4. [Fase 3: Implementação do MissionLink (UDP)](#4-fase-3-implementação-do-missionlink-udp)
5. [Fase 4: Implementação do TelemetryStream (TCP)](#5-fase-4-implementação-do-telemetrystream-tcp)
6. [Fase 5: API de Observação e Ground Control](#6-fase-5-api-de-observação-e-ground-control)
7. [Fase 6: Integração e Testes no CORE](#7-fase-6-integração-e-testes-no-core)
8. [Conclusões e Trabalho Futuro](#8-conclusões-e-trabalho-futuro)
9. [Referências](#9-referências)

---

<div style="page-break-after: always;"></div>

## 1. Introdução

### 1.1 Contexto e Motivação

No âmbito da unidade curricular de Comunicações por Computador, foi-nos proposto o desenvolvimento de um sistema de comunicação distribuído que simula o ambiente de uma missão espacial marciana. Este trabalho prático visa explorar e aprofundar os nossos conhecimentos sobre protocolos de comunicação robustos e eficientes, com foco específico na comunicação entre uma Nave-Mãe em órbita e múltiplos rovers na superfície de um planeta.

Como nos é apresentado no enunciado, devemos imaginar "uma missão espacial onde uma Nave-Mãe, localizada em órbita de um planeta, deve coordenar e monitorizar múltiplos rovers que operam na superfície do planeta". A comunicação entre estes componentes é vital para o sucesso da missão, sendo afetada por diversos fatores como latências elevadas, perda de pacotes, largura de banda limitada e interferências - desafios reais enfrentados em missões espaciais como as da NASA e ESA a Marte.

### 1.2 Objetivos do Trabalho

O enunciado estabelece claramente três componentes principais de comunicação que devemos implementar:

**1. MissionLink (ML) - Protocolo sobre UDP**  
Como nos é indicado, "o UDP será utilizado, exigindo que implementemos mecanismos adicionais para garantir a entrega e integridade dos pacotes a nível aplicacional". Esta escolha pedagógica força-nos a compreender profundamente os desafios da comunicação não confiável e a implementar, na camada aplicacional, mecanismos típicos da camada de transporte como retransmissões, acknowledgments e controlo de sequência.

**2. TelemetryStream (TS) - Protocolo sobre TCP**  
Para a telemetria contínua, o enunciado especifica o uso de TCP, permitindo-nos aproveitar as garantias de entrega ordenada e gestão automática de congestão. Os rovers devem reportar "dados de monitorização continuamente para garantir que estão a operar corretamente", incluindo identificação, posição, estado operacional, bateria e velocidade.

**3. API de Observação - Interface HTTP/REST**  
Por fim, devemos criar "uma API de Observação, acessível através de HTTP ou WebSockets/SSE", que permita ao Ground Control monitorizar o estado global do sistema em tempo real, integrando dados tanto do MissionLink como do TelemetryStream.

### 1.3 Desafios Identificados

Ao estudarmos o enunciado, identificámos vários desafios técnicos significativos que moldariam as nossas decisões de design:

**Confiabilidade sobre UDP:** O maior desafio pedagógico do trabalho. Precisamos de implementar, a nível aplicacional, todos os mecanismos que o TCP oferece nativamente: controlo de sequência, detecção de duplicados, retransmissões com timeout, e validação de integridade com checksums.

**Gestão de Estado Distribuído:** Com múltiplos rovers comunicando simultaneamente através de protocolos diferentes, precisamos de garantir consistência de estado entre componentes. Isto exige sincronização cuidadosa e estruturas de dados thread-safe.

**Integração Multi-Protocolo:** A API de Observação deve agregar dados vindos de dois canais distintos (UDP e TCP), mantendo uma visão coerente e atualizada do sistema.

**Simulação Realista:** Além da comunicação, precisamos de simular comportamento físico credível dos rovers (bateria, GPS, temperatura) para testes significativos.

### 1.4 Estrutura do Relatório

Este relatório documenta cronologicamente todo o processo de desenvolvimento, seguindo as sete fases propostas no enunciado. Em cada fase, explicamos as decisões de design tomadas, justificando-as face aos requisitos e às melhores práticas de engenharia de software. Incluímos diagramas detalhados de comunicação, análises de desempenho e reflexões críticas sobre as escolhas implementadas.

---

<div style="page-break-after: always;"></div>

## 2. Fase 1: Preparação e Ambiente

### 2.1 Estudo do Enunciado

A primeira fase do nosso trabalho consistiu numa análise detalhada do enunciado para compreendermos completamente os requisitos e restrições do sistema. Identificámos os seguintes pontos críticos:

**Requisitos Funcionais Principais:**
1. Sistema cliente-servidor com Nave-Mãe como servidor e rovers como clientes
2. Dois canais de comunicação distintos (ML sobre UDP, TS sobre TCP)
3. Mecanismos de confiabilidade implementados na camada aplicacional para UDP
4. API REST para observação centralizada
5. Suporte para múltiplos rovers operando em paralelo

**Requisitos Não-Funcionais:**
1. Robustez face a latências elevadas (~200-350ms RTT)
2. Tolerância a perda de pacotes (até 8%)
3. Eficiência na utilização de largura de banda limitada (5-10 Mbps)
4. Formato binário para otimização de banda
5. Escalabilidade para múltiplos rovers simultâneos

**Restrições Técnicas:**
- Topologia estática no CORE (movimento simulado apenas a nível aplicacional)
- Mínimo de 2 rovers e infraestrutura de satélites intermediários
- Uso obrigatório de UDP para ML e TCP para TS
- Python como linguagem de implementação (decisão nossa)

### 2.2 Instalação e Configuração das Ferramentas

#### 2.2.1 Ambiente de Desenvolvimento

Organizámos o nosso ambiente de desenvolvimento em dois contextos:

**Ambiente Principal (Portátil Ubuntu):**
- Sistema Operativo: Ubuntu 22.04 LTS
- Python: versão 3.10
- Editor: Visual Studio Code com extensões Python
- Controlo de versão: Git + GitHub (repositório CC-TP2)

```bash
# Verificação do ambiente Python
python3 --version
# Python 3.10.12

# Instalação de dependências
pip3 install --user requests  # Para Ground Control HTTP client
```

**Ambiente de Simulação (Desktop VM):**
- Sistema Operativo: xUbuntu 20.04 (VM)
- CORE: versão 8.2.0
- Python: versão 3.8 (compatível com CORE)

```bash
# Verificação do CORE
core-gui --version
# CORE 8.2.0

# Teste de funcionalidade básica
core-daemon &
```

#### 2.2.2 Estrutura Inicial do Projeto

Criámos uma estrutura de diretórios modular que reflete a arquitetura do sistema:

```
CC/Trabalho/
├── common/                   # (será criado na Fase 2)
│   └── (protocolo binário centralizado)
│
├── rover/                    # Cliente Rover
│   ├── ml_Client_binary.py          # Cliente MissionLink (UDP)
│   ├── telemetry_client_binary.py   # Cliente TelemetryStream (TCP)
│   └── rover_sim.py                 # Simulador de rover
│
├── nave-mae/                 # Servidor Nave-Mãe
│   ├── ml_Server_binary.py          # Servidor MissionLink (UDP)
│   ├── telemetry_server_binary.py   # Servidor TelemetryStream (TCP)
│   ├── api_server_http.py           # API HTTP REST
│   ├── mission_manager.py           # Gestor de missões
│   └── start_all_servers.py         # Launcher unificado
│
├── ground-control/           # Cliente Ground Control
│   └── gc_client_http.py            # Cliente CLI HTTP
│
├── docs/                     # Documentação técnica
│   ├── guides/
│   └── specs/
│
└── tests/                    # Testes (opcional)
```

**Justificação da Estrutura:**

Optámos por esta organização modular baseando-nos em princípios de engenharia de software:

- **Separação de Responsabilidades:** Cada diretório (`rover/`, `nave-mae/`, `ground-control/`) contém apenas o código relevante para aquele componente específico
- **Independência de Desenvolvimento:** Podemos trabalhar em componentes diferentes sem conflitos
- **Facilidade de Deployment:** Cada componente pode ser deployado independentemente nos nós CORE
- **Reutilização:** O módulo `common/` (a criar na Fase 2) será partilhado por todos os componentes

### 2.3 Configuração Inicial da Topologia CORE

#### 2.3.1 Design da Topologia

Seguindo as indicações do enunciado de incluir "pelo menos dois rovers" e "pelo menos uma rede de satélites/routers intermediários", desenhámos uma topologia hierárquica que reflete realisticamente a estrutura de comunicações numa missão marciana:

**Componentes da Topologia:**

```
                         Ground Control
                         (10.0.5.20)
                              |
                              | Link direto (low latency)
                              |
                    ┌─────────┴──────────┐
                    │    Nave-Mãe        │
                    │  (Mother-ship)     │
                    │  10.0.10.20        │
                    │  10.0.5.21         │
                    └─────────┬──────────┘
                              |
                        [Switch Central]
                              |
            ┌─────────────────┼─────────────────┐
            |                 |                 |
        Satellite1        Satellite2        Satelite3
         (Router)          (Router)          (Router)
            |                 |                 |
         Rover-1           Rover-2           Rover-3,4
       10.0.2.20         10.0.3.20      10.0.4.20, 10.0.9.20
```

**Decisões de Design da Topologia:**

1. **Nave-Mãe com Dois Interfaces:**
   - eth0 (`10.0.10.20`): Ligação ao switch para comunicação com rovers via satélites
   - eth2 (`10.0.5.21`): Ligação direta ao Ground Control
   
   Justificação: Esta separação permite-nos isolar o tráfego de observação (Ground Control) do tráfego operacional (rovers), garantindo que a monitorização não é afetada pela degradação das comunicações espaciais.

2. **Três Satélites como Routers:**
   - Simulam a rede de relay orbital típica de missões reais
   - Distribuição de rovers pelos satélites para balanceamento de carga
   - Cada satélite introduz latência e degradação independente
   
   Justificação: Em missões reais a Marte, a comunicação é feita através de satélites de relay como o Mars Reconnaissance Orbiter. Os três satélites fornecem redundância e permitem-nos testar cenários de routing diferente.

3. **Quatro Rovers:**
   - Rover-1 e Rover-2: Um rover por satélite (cenário balanceado)
   - Rover-3 e Rover-4: Dois rovers no mesmo satélite (teste de congestão)
   
   Justificação: Quatro rovers permitem-nos testar tanto cenários balanceados como situações de maior carga num único caminho, validando a escalabilidade do sistema.

#### 2.3.2 Configuração dos Links de Rede

Configurámos cuidadosamente os parâmetros de cada tipo de link para simular condições espaciais realistas. Como o enunciado menciona que a comunicação é "afetada por diversos fatores, como atrasos na rede, perda de pacotes e interferências", implementámos degradação em todos os links exceto o Ground Control.

**Tabela de Configuração de Links:**

| Link | Delay | Bandwidth | Loss | Jitter | Justificação |
|------|-------|-----------|------|--------|--------------|
| Satélite ↔ Switch | 150ms | 10 Mbps | 3% | 20ms | Comunicação órbita-órbita, distâncias grandes mas sem obstáculos |
| Rover ↔ Satélite | 200ms | 5 Mbps | 5% | 50ms | Comunicação superfície-órbita, terreno, atmosfera, ângulos variáveis |
| Ground Control ↔ Nave-Mãe | 10ms | 100 Mbps | 0% | 0ms | Link terrestre de alta qualidade para observação |

**Análise de Latência Total (Pior Caso):**

Para um pacote viajar de Rover até Nave-Mãe:
- Rover → Satélite: 200ms + jitter(0-50ms) = ~225ms
- Satélite → Switch: 150ms + jitter(0-20ms) = ~160ms
- Switch → Nave-Mãe: negligível (local)
- **Total One-Way:** ~385ms
- **Round-Trip Time (RTT):** ~770ms

Esta latência é significativa e força-nos a implementar timeouts inteligentes e mecanismos de retransmissão adequados.

**Análise de Perda de Pacotes:**

Probabilidade de perda num caminho completo:
- P(sucesso Rover→Satélite) = 0.95
- P(sucesso Satélite→Switch) = 0.97
- P(sucesso total) = 0.95 × 0.97 ≈ 0.92
- **Taxa de perda esperada:** ~8%

Com 8% de perda, aproximadamente 1 em cada 12 pacotes será perdido, tornando essenciais os mecanismos de retransmissão.

#### 2.3.3 Alocação de Portas e Serviços

Definimos a seguinte alocação de portas na Nave-Mãe, garantindo separação clara entre serviços:

| Serviço | Protocolo | Porta | Finalidade |
|---------|-----------|-------|------------|
| MissionLink (ML) | UDP | 12000 | Comunicação de missões críticas |
| TelemetryStream (TS) | TCP | 12001 | Stream de telemetria contínua |
| API HTTP REST | TCP | 8080 | Interface de observação |

**Justificação das Escolhas de Portas:**

- **12000/12001:** Portas user space (>1024) que não requerem privilégios root
- **Valores consecutivos:** Facilitam configuração e debugging
- **8080:** Porta padrão alternativa HTTP, familiar e bem documentada
- **Separação:** Cada serviço tem porta dedicada, permitindo isolamento e firewall rules específicas

### 2.4 Testes Iniciais de Conectividade

Antes de prosseguirmos para as fases de implementação, realizámos uma bateria de testes para validar a topologia CORE.

#### 2.4.1 Teste de Conectividade Básica

```bash
# No nó Rover-1 (10.0.2.20)
ping -c 10 10.0.10.20

# Resultados:
# 10 packets transmitted, 9 received, 10% packet loss
# rtt min/avg/max/mdev = 350.2/387.5/425.8/23.4 ms
```

**Análise:** A latência média de ~387ms está conforme esperado (200ms + 150ms + overhead). A perda de 10% é ligeiramente superior aos 8% teóricos mas aceitável dado o jitter.

#### 2.4.2 Teste de Portas UDP/TCP

```bash
# No nó Nave-Mãe: iniciar listeners temporários
nc -ul 12000 &  # UDP listener
nc -l 12001 &   # TCP listener
python3 -m http.server 8080 &

# No nó Rover-1: testar conectividade
nc -u -v 10.0.10.20 12000  # UDP
# Connection to 10.0.10.20 12000 port [udp/*] succeeded!

nc -v 10.0.10.20 12001  # TCP
# Connection to 10.0.10.20 12001 port [tcp/*] succeeded!

curl http://10.0.10.20:8080
# HTTP/1.0 200 OK (resposta recebida)
```

**Análise:** Todos os três serviços estão alcançáveis. UDP e TCP estabelecem conexões conforme esperado.

#### 2.4.3 Teste de Largura de Banda

```bash
# Teste de throughput com iperf3
# Nave-Mãe: iperf3 -s
# Rover-1: iperf3 -c 10.0.10.20 -t 30

# Resultados:
# Bitrate: 4.85 Mbits/sec (próximo do limite de 5 Mbps)
# Retransmissões: 15.2% (devido à perda de pacotes)
```

**Análise:** A largura de banda está conforme configurado. A taxa de retransmissão de ~15% no TCP é esperada dado a perda de pacotes de 8%.

### 2.5 Decisões Arquiteturais Iniciais

Com base no estudo do enunciado e nos testes de conectividade, tomámos várias decisões arquiteturais fundamentais:

#### 2.5.1 Modelo Cliente-Servidor

Decidimos implementar um modelo cliente-servidor clássico onde:
- **Nave-Mãe é o servidor:** Escuta em portas conhecidas, gere estado global
- **Rovers são clientes:** Iniciam conexões, pedem missões, enviam dados

**Justificação:** Como o enunciado indica que "a Nave-Mãe deve coordenar e monitorizar múltiplos rovers", é natural que ela seja a entidade central. Além disso, em redes com NAT/firewall, é mais fácil os clientes iniciarem conexões para um servidor em endereço conhecido.

#### 2.5.2 Protocolo Binário

Decidimos usar formato binário (via `struct.pack/unpack`) em vez de texto/JSON para ML e TS.

**Justificação:** O enunciado menciona "largura de banda limitada" e "otimizar a utilização" dos recursos. Um header binário de 16 bytes vs um header JSON equivalente de ~100+ bytes representa economia de ~84%. Multiplicado por milhares de mensagens, a poupança é significativa.

#### 2.5.3 Linguagem de Implementação: Python

Escolhemos Python 3 como linguagem de implementação.

**Justificação:**
- **Disponibilidade no CORE:** Python vem pré-instalado em todos os nós CORE
- **Bibliotecas Standard:** `socket`, `struct`, `json`, `http.server` cobrem todas as nossas necessidades
- **Produtividade:** Desenvolvimento rápido, ideal para prototipagem
- **Desvantagens Aceitáveis:** Performance inferior a C/C++ é aceitável dado que o bottleneck é a rede (latências de 300-700ms dominam qualquer overhead de Python)

#### 2.5.4 Arquitetura Multi-threaded na Nave-Mãe

Decidimos que a Nave-Mãe executaria três servidores concorrentes (ML UDP, TS TCP, API HTTP) em threads separadas.

**Justificação:** Cada protocolo tem requisitos e padrões de tráfego diferentes:
- **ML UDP:** Mensagens esporádicas, não-bloqueantes
- **TS TCP:** Streams contínuos, bloqueantes, múltiplas conexões
- **API HTTP:** Requests síncronos de leitura

Executá-los em threads separadas permite paralelismo real e evita que um serviço bloqueie os outros.

### 2.6 Resultados da Fase 1

Ao concluirmos a Fase 1, estabelecemos:

✅ **Ambiente de Desenvolvimento Completo:**
- Python 3.10 configurado
- Git + GitHub para controlo de versão
- VS Code com ferramentas de debug

✅ **Topologia CORE Validada:**
- 4 rovers, 3 satélites, 1 nave-mãe, 1 ground control
- Links configurados com latência, perda e jitter
- Conectividade UDP/TCP verificada

✅ **Estrutura de Projeto Definida:**
- Organização modular clara
- Separação de responsabilidades
- Preparado para desenvolvimento incremental

✅ **Decisões Arquiteturais Documentadas:**
- Modelo cliente-servidor
- Protocolo binário
- Multi-threading
- Alocação de portas

### 2.7 Próximos Passos

Com o ambiente preparado e a topologia validada, estamos prontos para a **Fase 2: Design dos Protocolos**. Nesta fase, vamos:

1. Definir o formato exato do protocolo binário
2. Especificar cada tipo de mensagem (REQUEST_MISSION, MISSION_ASSIGNMENT, etc.)
3. Desenhar os mecanismos de confiabilidade sobre UDP (ACK/NACK, retransmissões)
4. Criar diagramas de sequência detalhados
5. Especificar a API de Observação

---

*Fim da Fase 1*

<div style="page-break-after: always;"></div>

## 3. Fase 2: Design dos Protocolos

### 3.1 Visão Geral do Design

Nesta fase, dedicámo-nos ao design detalhado dos dois protocolos de comunicação principais - MissionLink (ML) e TelemetryStream (TS) - e da API de Observação. Como o enunciado enfatiza, devemos "definir os protocolos ML (UDP) e TS (TCP), formatos de mensagem, mecanismos de controlo, diagrama de sequência e troca de mensagens".

A nossa abordagem de design seguiu três princípios fundamentais:

1. **Simplicidade e Clareza:** Formatos de mensagem explícitos e fáceis de debug
2. **Eficiência:** Protocolo binário compacto para minimizar utilização de banda
3. **Robustez:** Mecanismos redundantes de validação e recuperação de erros

### 3.2 Protocolo MissionLink (ML) - UDP

#### 3.2.1 Desafio do UDP

O enunciado especifica claramente que devemos usar UDP para comunicação de missões críticas, "exigindo que implementemos mecanismos adicionais para garantir a entrega e integridade dos pacotes a nível aplicacional, dada a natureza não confiável do UDP".

Este é o desafio pedagógico central do trabalho: UDP não oferece garantias de:
- Entrega (pacotes podem perder-se)
- Ordem (pacotes podem chegar desordenados)
- Duplicação (pacotes podem duplicar-se)
- Integridade (sem validação de dados)

Precisamos de implementar todos estes mecanismos na nossa camada aplicacional.

#### 3.2.2 Formato do Protocolo Binário

Optámos por um formato binário composto por um **header fixo de 16 bytes** seguido de um **payload variável**:

```
┌─────────────────────────────────────────────────────────┐
│                    HEADER (16 bytes)                    │
├──────────┬──────────┬──────────┬──────────┬─────────────┤
│ msg_type │ sequence │ checksum │ reserved │   length    │
│ (1 byte) │ (4 bytes)│ (4 bytes)│ (3 bytes)│  (4 bytes)  │
└──────────┴──────────┴──────────┴──────────┴─────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────┐
│              PAYLOAD (variável, 0-N bytes)              │
│        (formato depende do msg_type do header)          │
└─────────────────────────────────────────────────────────┘
```

**Especificação do Header:**

| Campo | Tipo | Bytes | Formato | Descrição |
|-------|------|-------|---------|-----------|
| `msg_type` | uint8 | 1 | `B` | Tipo de mensagem (1-7) |
| `sequence` | uint32 | 4 | `I` | Número de sequência para deteção de duplicados e reordenação |
| `checksum` | uint32 | 4 | `I` | Checksum CRC32 do payload para validação de integridade |
| `reserved` | bytes | 3 | `3s` | Reservado para extensões futuras (preenchido com zeros) |
| `length` | uint32 | 4 | `I` | Tamanho do payload em bytes |

**Formato Python:**
```python
HEADER_FORMAT = '!BI I 3s I'  # Network byte order (big-endian)
HEADER_SIZE = 16
```

**Justificação das Escolhas:**

- **msg_type (1 byte):** Suporta até 256 tipos de mensagem, mais que suficiente
- **sequence (4 bytes):** ~4 mil milhões de mensagens antes de wraparound, praticamente infinito para a nossa aplicação
- **checksum (4 bytes):** CRC32 oferece excelente deteção de erros (99.999% dos erros de 1-4 bits)
- **reserved (3 bytes):** Alinhamento para 16 bytes (potência de 2) e flexibilidade futura
- **length (4 bytes):** Suporta payloads até 4GB (mais que suficiente)

#### 3.2.3 Tipos de Mensagens ML

Definimos sete tipos de mensagens para cobrir todos os cenários de comunicação:

| Código | Nome | Direção | Propósito |
|--------|------|---------|-----------|
| 1 | `REQUEST_MISSION` | Rover → Nave | Rover solicita nova missão |
| 2 | `MISSION_ASSIGNMENT` | Nave → Rover | Nave atribui missão ao rover |
| 3 | `MISSION_UPDATE` | Rover → Nave | Rover reporta progresso |
| 4 | `MISSION_COMPLETE` | Rover → Rover | Rover notifica conclusão |
| 5 | `ACK` | Bidirecional | Confirmação de receção bem-sucedida |
| 6 | `NACK` | Bidirecional | Confirmação negativa (erro ou rejeição) |
| 7 | `TELEMETRY` | Rover → Nave | Dados de telemetria (usado em TS, mas definido aqui) |

**Justificação:** Este conjunto cobre o ciclo de vida completo de uma missão (pedido → atribuição → execução com updates → conclusão) e inclui mecanismos de controlo (ACK/NACK) essenciais para confiabilidade sobre UDP.

#### 3.2.4 Formatos de Payload Detalhados

**Tipo 1: REQUEST_MISSION**

```python
# Payload: vazio (apenas header)
# Semântica: "Estou disponível, preciso de uma missão"
```

Este é o único tipo sem payload. O rover simplesmente anuncia disponibilidade.

**Tipo 2: MISSION_ASSIGNMENT**

```python
# Formato: '!I 4s 4s I I'
# Campos:
#   mission_id (uint32): ID único da missão (ex: 1001, 1002, ...)
#   area_start (4 floats): coordenadas (x1, y1) da área (2x float32)
#   area_end (4 floats): coordenadas (x2, y2) da área (2x float32)
#   task_type (uint32): código da tarefa (1=SURVEY, 2=SAMPLE, 3=DRILL, 4=IMAGE)
#   duration_sec (uint32): duração máxima em segundos

# Exemplo de codificação:
mission_id = 1001
area = (10.5, 20.3, 15.7, 25.9)  # (x1, y1, x2, y2)
task_type = 4  # IMAGE
duration = 1800  # 30 minutos

payload = struct.pack('!I 4f I I', 
    mission_id, 
    area[0], area[1], area[2], area[3],
    task_type, 
    duration
)
# Tamanho: 4 + 16 + 4 + 4 = 28 bytes
```

**Justificação do Formato:**
- **Coordenadas float:** Precisão suficiente para simulação (~7 dígitos)
- **Task type como enum:** Extensível e compacto
- **Duration em segundos:** Granularidade adequada para missões de 10-60 minutos

**Tipo 3: MISSION_UPDATE**

```python
# Formato: '!I B f f f f'
# Campos:
#   mission_id (uint32): ID da missão em execução
#   progress (uint8): percentagem de conclusão (0-100)
#   position_x (float32): posição atual X
#   position_y (float32): posição atual Y
#   battery (float32): nível de bateria (0.0-100.0)
#   temperature (float32): temperatura do rover (°C)

# Exemplo:
payload = struct.pack('!I B 4f',
    1001,      # mission_id
    45,        # 45% completo
    12.3,      # x=12.3
    22.8,      # y=22.8
    68.5,      # bateria=68.5%
    -15.2      # temp=-15.2°C
)
# Tamanho: 4 + 1 + 16 = 21 bytes
```

**Justificação:** O enunciado menciona que missões devem ter "atualizações" periódicas. Este formato permite ao rover reportar progresso, posição e estado operacional de forma compacta.

**Tipo 4: MISSION_COMPLETE**

```python
# Formato: '!I B'
# Campos:
#   mission_id (uint32): ID da missão concluída
#   status (uint8): resultado (0=FAIL, 1=SUCCESS, 2=PARTIAL)

# Exemplo:
payload = struct.pack('!I B', 1001, 1)  # Missão 1001 completada com sucesso
# Tamanho: 5 bytes
```

**Tipo 5: ACK (Acknowledgment)**

```python
# Formato: '!I'
# Campos:
#   ack_sequence (uint32): número de sequência da mensagem confirmada

# Exemplo:
payload = struct.pack('!I', 42)  # Confirmo receção da mensagem #42
# Tamanho: 4 bytes
```

**Justificação:** ACKs explícitos são fundamentais para confiabilidade sobre UDP. Incluímos o número de sequência para permitir matching inequívoco.

**Tipo 6: NACK (Negative Acknowledgment)**

```python
# Formato: '!I B'
# Campos:
#   nack_sequence (uint32): número de sequência da mensagem rejeitada
#   reason (uint8): código do erro (1=CHECKSUM_FAIL, 2=BUSY, 3=LOW_BATTERY, ...)

# Exemplo:
payload = struct.pack('!I B', 42, 3)  # Rejeito msg #42: bateria baixa
# Tamanho: 5 bytes
```

**Justificação:** NACKs permitem rejeição explícita vs perda silenciosa, acelerando retransmissões.

**Tipo 7: TELEMETRY**

```python
# Formato: '!16s 3f f f f B'
# Campos:
#   rover_id (16 bytes string): identificador do rover (ex: "ROVER-001")
#   position (3x float32): coordenadas (x, y, z)
#   battery (float32): percentagem de bateria
#   speed (float32): velocidade em m/s
#   temperature (float32): temperatura em °C
#   state (uint8): estado (0=IDLE, 1=MOVING, 2=MISSION, 3=ERROR)

# Exemplo:
payload = struct.pack('!16s 3f 3f B',
    b'ROVER-001\x00\x00\x00\x00\x00\x00\x00',  # ID padded
    12.5, 23.7, 0.0,  # posição (x, y, z)
    72.3,             # bateria
    1.5,              # velocidade
    -18.4,            # temperatura
    2                 # estado=MISSION
)
# Tamanho: 16 + 12 + 12 + 1 = 41 bytes
```

**Nota:** Embora TELEMETRY seja enviado via TCP (TelemetryStream), definimos o formato aqui para centralizar toda a especificação do protocolo.

#### 3.2.5 Mecanismos de Confiabilidade sobre UDP

Implementámos quatro mecanismos principais para garantir confiabilidade:

**1. Números de Sequência**

Cada mensagem enviada recebe um número de sequência único e crescente:

```python
class MLProtocol:
    def __init__(self):
        self.seq_counter = 0
        self.seq_lock = threading.Lock()
    
    def next_sequence(self):
        with self.seq_lock:
            seq = self.seq_counter
            self.seq_counter += 1
            return seq
```

**Propósito:**
- Detetar mensagens duplicadas (se receber seq=42 duas vezes, ignorar a segunda)
- Permitir reordenação (se receber seq=44 antes de seq=43, aguardar)
- Fazer matching de ACKs com mensagens enviadas

**2. Checksums CRC32**

Calculamos um checksum CRC32 de todo o payload:

```python
import zlib

def calculate_checksum(payload):
    return zlib.crc32(payload) & 0xFFFFFFFF  # Garantir uint32

def validate_checksum(payload, expected):
    actual = calculate_checksum(payload)
    return actual == expected
```

**Propósito:**
- Detetar corrupção de dados durante transmissão
- CRC32 deteta 99.999% dos erros de 1-4 bits
- Se checksum falhar, enviar NACK e pedir retransmissão

**3. ACK/NACK Explícitos**

Para mensagens críticas (MISSION_ASSIGNMENT, MISSION_COMPLETE), exigimos confirmação:

```python
def send_reliable(sock, addr, msg_type, payload, max_retries=5):
    """Envia mensagem e aguarda ACK, com retransmissões."""
    seq = next_sequence()
    attempts = 0
    
    while attempts < max_retries:
        # Enviar mensagem
        send_message(sock, addr, msg_type, seq, payload)
        
        # Aguardar ACK com timeout
        try:
            sock.settimeout(2.0)  # 2 segundos
            response, _ = sock.recvfrom(4096)
            header, ack_payload = parse_message(response)
            
            if header['msg_type'] == ACK and header['sequence'] == seq:
                return True  # Sucesso!
            elif header['msg_type'] == NACK:
                reason = struct.unpack('!I B', ack_payload)[1]
                print(f"NACK recebido: código {reason}")
                if reason == CHECKSUM_FAIL:
                    attempts += 1
                    continue
                else:
                    return False  # Erro não-recuperável
        
        except socket.timeout:
            print(f"Timeout aguardando ACK (tentativa {attempts+1}/{max_retries})")
            attempts += 1
    
    return False  # Falha após todas as tentativas
```

**Propósito:**
- Confirmação explícita de receção
- Retransmissão automática em caso de timeout
- Distinção entre perda (timeout) e rejeição (NACK)

**4. Timeouts Adaptativos**

Baseado nas medições da Fase 1 (RTT ~770ms), configurámos timeouts:

```python
# Timeouts baseados em análise de latência:
TIMEOUT_ACK = 2.0        # 2s para ACK (2.5x RTT médio de 770ms)
TIMEOUT_MISSION = 5.0    # 5s para assignment
MAX_RETRIES = 5          # Máximo 5 tentativas
BACKOFF_MULTIPLIER = 1.5 # Exponential backoff

def adaptive_timeout(attempt):
    """Timeout cresce exponencialmente: 2s, 3s, 4.5s, 6.75s, 10.1s"""
    return TIMEOUT_ACK * (BACKOFF_MULTIPLIER ** attempt)
```

**Justificação:** Com RTT variável de 600-900ms devido a jitter, um timeout fixo de 2s dá margem confortável. O backoff exponencial evita congestionar a rede em caso de perda prolongada.

### 3.3 Protocolo TelemetryStream (TS) - TCP

#### 3.3.1 Vantagens do TCP

Para telemetria, o enunciado especifica uso de TCP: "os dados de monitorização contínuos, como posições e estado dos rovers, serão enviados via TCP, que oferece garantias de entrega e ordem dos pacotes".

Aproveitamos as garantias nativas do TCP:
- **Confiabilidade:** Retransmissões automáticas
- **Ordem:** Pacotes chegam na ordem enviada
- **Controlo de Fluxo:** Evita sobrecarga do recetor
- **Controlo de Congestão:** Adapta-se às condições da rede

#### 3.3.2 Formato das Mensagens TS

Reutilizamos o mesmo formato binário do ML (header + payload) para consistência:

```
┌─────────────────────────────────────────────────────────┐
│                    HEADER (16 bytes)                    │
│              (formato idêntico ao ML)                   │
└─────────────────────────────────────────────────────────┘
│                                                           │
│              PAYLOAD - TELEMETRY (41 bytes)             │
│  ┌──────────┬────────────┬─────────┬───────┬──────┬────┐│
│  │ rover_id │  position  │ battery │ speed │ temp │stat││
│  │(16 bytes)│ (3x float) │(float)  │(float)│(float)│(1B)││
│  └──────────┴────────────┴─────────┴───────┴──────┴────┘│
└─────────────────────────────────────────────────────────┘
```

**Diferenças face ao ML:**

1. **Sem ACKs Explícitos:** TCP garante entrega, não precisamos de ACK aplicacional
2. **Stream Contínuo:** Rover envia telemetria periodicamente (cada 2 segundos)
3. **Conexão Persistente:** Uma conexão TCP por rover, mantida durante toda a missão

#### 3.3.3 Padrão de Comunicação TS

```python
# ROVER (Cliente TCP):
def telemetry_loop():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect(('10.0.10.20', 12001))  # Conectar à Nave-Mãe
    
    while True:
        # Obter dados dos sensores
        telemetry = {
            'rover_id': 'ROVER-001',
            'position': get_gps_position(),
            'battery': get_battery_level(),
            'speed': get_speed(),
            'temperature': get_temperature(),
            'state': get_state()
        }
        
        # Enviar via TCP
        payload = encode_telemetry(telemetry)
        send_tcp_message(sock, MSG_TYPE_TELEMETRY, payload)
        
        time.sleep(2)  # Enviar cada 2 segundos

# NAVE-MÃE (Servidor TCP):
def handle_rover_connection(client_sock, addr):
    """Handler para cada rover (thread separada)."""
    while True:
        try:
            # Ler mensagem (TCP garante receção completa)
            data = recv_full_message(client_sock)
            header, payload = parse_message(data)
            
            if header['msg_type'] == MSG_TYPE_TELEMETRY:
                telemetry = decode_telemetry(payload)
                update_rover_state(telemetry)
                log_telemetry(telemetry)
        
        except ConnectionClosed:
            break

def start_ts_server():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(('0.0.0.0', 12001))
    sock.listen(10)  # Suportar 10 rovers simultâneos
    
    while True:
        client, addr = sock.accept()
        thread = threading.Thread(target=handle_rover_connection, args=(client, addr))
        thread.daemon = True
        thread.start()
```

**Justificação da Arquitetura:**
- **Thread por Rover:** Cada rover tem thread dedicada, permitindo I/O bloqueante sem afetar outros rovers
- **Conexão Persistente:** Evita overhead de TCP handshake a cada mensagem
- **Frequência 2s:** Balanço entre atualização frequente e utilização de banda

### 3.4 API de Observação - HTTP REST

#### 3.4.1 Requisitos da API

O enunciado especifica que a Nave-Mãe deve "expor uma API de Observação, acessível através de HTTP ou WebSockets/SSE, que disponibiliza informação sobre missões e telemetria em tempo real".

Optámos por **HTTP REST** pela simplicidade:
- Stateless, fácil de implementar e consumir
- Compatível com qualquer cliente (curl, browsers, etc.)
- Não requer gestão de conexões persistentes

#### 3.4.2 Endpoints Definidos

Especificámos quatro endpoints principais:

| Método | Endpoint | Descrição | Resposta |
|--------|----------|-----------|----------|
| GET | `/rovers` | Lista todos os rovers ativos | JSON array de rovers |
| GET | `/rovers/{id}` | Detalhes de um rover específico | JSON objeto rover |
| GET | `/missions` | Lista todas as missões | JSON array de missões |
| GET | `/missions/{id}` | Detalhes de uma missão específica | JSON objeto missão |

**Especificação Detalhada dos Endpoints:**

**GET /rovers**

```json
// Request:
GET http://10.0.10.20:8080/rovers

// Response 200 OK:
{
  "rovers": [
    {
      "rover_id": "ROVER-001",
      "status": "active",
      "last_seen": "2025-12-01T14:32:15Z",
      "telemetry": {
        "position": {"x": 12.5, "y": 23.7, "z": 0.0},
        "battery": 72.3,
        "speed": 1.5,
        "temperature": -18.4,
        "state": "MISSION"
      },
      "current_mission": 1001
    },
    {
      "rover_id": "ROVER-002",
      "status": "active",
      "last_seen": "2025-12-01T14:32:18Z",
      "telemetry": {
        "position": {"x": 45.2, "y": 12.1, "z": 0.0},
        "battery": 89.1,
        "speed": 0.0,
        "temperature": -20.2,
        "state": "IDLE"
      },
      "current_mission": null
    }
  ],
  "total": 2,
  "timestamp": "2025-12-01T14:32:20Z"
}
```

**GET /missions**

```json
// Request:
GET http://10.0.10.20:8080/missions?status=active

// Response 200 OK:
{
  "missions": [
    {
      "mission_id": 1001,
      "rover_id": "ROVER-001",
      "status": "in_progress",
      "progress": 45,
      "task_type": "IMAGE",
      "area": {
        "start": {"x": 10.5, "y": 20.3},
        "end": {"x": 15.7, "y": 25.9}
      },
      "duration_sec": 1800,
      "started_at": "2025-12-01T14:15:00Z",
      "last_update": "2025-12-01T14:32:10Z"
    }
  ],
  "total": 1,
  "timestamp": "2025-12-01T14:32:20Z"
}
```

**Justificação do Design REST:**
- **Recursos como substantivos:** `/rovers`, `/missions` (não `/getRovers`)
- **Query parameters para filtros:** `?status=active`, `?rover_id=ROVER-001`
- **HTTP status codes semânticos:** 200 OK, 404 Not Found, 500 Internal Server Error
- **Timestamps ISO 8601:** Formato universal e fácil de parsear

#### 3.4.3 Implementação do Servidor HTTP

```python
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import threading

class ObservationAPIHandler(BaseHTTPRequestHandler):
    # Estado partilhado (protegido por lock)
    rovers_state = {}
    missions_state = {}
    state_lock = threading.Lock()
    
    def do_GET(self):
        """Handler para requests GET."""
        if self.path == '/rovers':
            self.handle_get_rovers()
        elif self.path.startswith('/rovers/'):
            rover_id = self.path.split('/')[-1]
            self.handle_get_rover(rover_id)
        elif self.path == '/missions':
            self.handle_get_missions()
        elif self.path.startswith('/missions/'):
            mission_id = int(self.path.split('/')[-1])
            self.handle_get_mission(mission_id)
        else:
            self.send_error(404, "Endpoint not found")
    
    def handle_get_rovers(self):
        with self.state_lock:
            rovers_list = list(self.rovers_state.values())
        
        response = {
            'rovers': rovers_list,
            'total': len(rovers_list),
            'timestamp': datetime.utcnow().isoformat() + 'Z'
        }
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(response, indent=2).encode())

def start_api_server():
    server = HTTPServer(('0.0.0.0', 8080), ObservationAPIHandler)
    thread = threading.Thread(target=server.serve_forever)
    thread.daemon = True
    thread.start()
```

### 3.5 Diagramas de Sequência Detalhados

Desenvolvemos diagramas de sequência completos para ilustrar todos os cenários de comunicação, tanto em condições normais como em situações de erro. Estes diagramas são fundamentais para compreender o comportamento do sistema e validar a robustez dos mecanismos implementados.

#### 3.5.1 MissionLink (UDP) - Atribuição de Missão (Caso Normal)

```
Rover-001                Nave-Mãe              Ground Control
   |                         |                         |
   |  [1] REQUEST_MISSION    |                         |
   |------------------------>|                         |
   |      seq=100            |                         |
   |                         |                         |
   |  [2] ACK (seq=100)      |                         |
   |<------------------------|                         |
   |                         |                         |
   |                         | [3] Seleciona missão    |
   |                         |     disponível          |
   |                         |                         |
   |  [4] MISSION_ASSIGNMENT |                         |
   |<------------------------|                         |
   |      seq=200            |                         |
   |      mission_id=1001    |                         |
   |      task=IMAGE         |                         |
   |      area=(10,20)-(15,25)|                        |
   |                         |                         |
   |  [5] ACK (seq=200)      |                         |
   |------------------------>|                         |
   |                         |                         |
   | [6] Inicia execução     |                         |
   |     da missão           |                         |
   |                         |                         |
   |--- Aguardar 120s -------|                         |
   |                         |                         |
   |  [7] MISSION_UPDATE     |                         |
   |------------------------>|                         |
   |      seq=101            |                         |
   |      progress=30%       |                         |
   |      battery=85%        |                         |
   |                         |                         |
   |  [8] ACK (seq=101)      |                         |
   |<------------------------|                         |
   |                         |                         |
   |                         |  [9] GET /missions      |
   |                         |<------------------------|
   |                         |                         |
   |                         |  [10] JSON: mission 1001|
   |                         |       30% completo      |
   |                         |------------------------>|
   |                         |                         |
   |--- Aguardar 120s -------|                         |
   |                         |                         |
   |  [11] MISSION_UPDATE    |                         |
   |------------------------>|                         |
   |      progress=65%       |                         |
   |                         |                         |
   |  [12] ACK               |                         |
   |<------------------------|                         |
   |                         |                         |
   |--- Continua até 100% ---|                         |
   |                         |                         |
   |  [13] MISSION_COMPLETE  |                         |
   |------------------------>|                         |
   |      seq=105            |                         |
   |      status=SUCCESS     |                         |
   |                         |                         |
   |  [14] ACK (seq=105)     |                         |
   |<------------------------|                         |
   |                         |                         |
   | [15] Estado: IDLE       |                         |
   |                         |                         |
```

**Análise do Fluxo:**

- **Passos 1-2:** Rover inicia pedido, Nave confirma receção
- **Passos 3-5:** Nave atribui missão, Rover confirma
- **Passos 6-12:** Execução com updates periódicos a cada 120s (conforme enunciado)
- **Passo 9-10:** Ground Control consulta API a qualquer momento
- **Passos 13-15:** Conclusão da missão com confirmação final

**Observações sobre Confiabilidade:**

- Cada mensagem crítica (REQUEST, ASSIGNMENT, COMPLETE) recebe ACK
- Se ACK não chegar em 2s, retransmissão automática
- MISSION_UPDATE pode ser enviado best-effort (menos crítico)
- Nave-Mãe consulta mission_manager para selecionar missão apropriada
- Ground Control pode consultar estado a qualquer momento via API REST

#### 3.5.2 MissionLink (UDP) - Atribuição com Perda de Pacote

```
Rover-001                Nave-Mãe
   |                         |
   |  [1] REQUEST_MISSION    |
   |----------X              |  (pacote perdido na rede)
   |      seq=100            |
   |                         |
   |--- Timeout 2s --------->|
   |                         |
   |  [2] REQUEST_MISSION    |  (retransmissão)
   |------------------------>|
   |      seq=100 (mesmo!)   |
   |                         |
   |                         | [3] Recebe seq=100
   |                         |     Processa normalmente
   |                         |
   |  [4] ACK (seq=100)      |
   |<------------------------|
   |                         |
   |  [5] MISSION_ASSIGNMENT |
   |<------------------------|
   |      seq=200            |
   |                         |
   |  [6] ACK (seq=200)      |
   |----------X              |  (ACK perdido)
   |                         |
   |                         |--- Timeout 2s ---------->
   |                         |
   |  [7] MISSION_ASSIGNMENT |  (retransmissão)
   |<------------------------|
   |      seq=200 (mesmo!)   |
   |                         |
   | [8] Deteta duplicado!   |
   |     seq=200 já processado|
   |     Ignora payload      |
   |     Reenvia ACK         |
   |                         |
   |  [9] ACK (seq=200)      |
   |------------------------>|
   |                         |
   | [10] Continua execução  |
   |      sem problemas      |
   |                         |
```

**Mecanismos Demonstrados:**

1. **Retransmissão após timeout:** Passos 1-2 mostram rover reenviando após 2s sem ACK
2. **Idempotência:** Passo 3 processa seq=100 normalmente (servidor não sabe se é retransmissão)
3. **Deteção de duplicados:** Passo 8 identifica seq=200 já processado via tabela de sequências
4. **Reenvio de ACK:** Passo 9 reenvia ACK mesmo para duplicado (crítico para desbloquear remetente!)

**Importância do Reenvio de ACK:**

Se não reenviarmos o ACK no passo 9, a Nave-Mãe continuará retransmitindo indefinidamente (até max_retries), desperdiçando banda e causando atrasos. O reenvio do ACK "tranquiliza" o remetente mesmo quando o payload é descartado.

#### 3.5.3 MissionLink (UDP) - Updates Periódicos Durante Missão

Este diagrama ilustra o padrão de comunicação durante a execução de uma missão, onde o rover envia atualizações regulares de progresso conforme especificado no enunciado ("atualizações: a cada 120 segundos").

```
Rover-001                Nave-Mãe              Mission Manager
   |                         |                         |
   | [Missão 1001 ativa]     |                         |
   | [Início: 14:00:00]      |                         |
   |                         |                         |
   |--- T=0s: Inicia --------|                         |
   |    execução             |                         |
   |                         |                         |
   |--- T=120s --------------|                         |
   |                         |                         |
   |  [1] MISSION_UPDATE     |                         |
   |------------------------>|                         |
   |      seq=150            |                         |
   |      mission_id=1001    |                         |
   |      progress=20%       |                         |
   |      battery=95%        |                         |
   |      pos=(11.2, 21.5)   |                         |
   |      temp=-16.2°C       |                         |
   |                         |                         |
   |                         | [2] Valida checksum OK  |
   |                         | [3] Atualiza estado     |
   |                         |------------------------>|
   |                         |                         |
   |  [4] ACK (seq=150)      |                         |
   |<------------------------|                         |
   |                         |                         |
   | [5] Update confirmado   |                         |
   |     Continua missão     |                         |
   |                         |                         |
   |--- T=240s --------------|                         |
   |                         |                         |
   |  [6] MISSION_UPDATE     |                         |
   |------------------------>|                         |
   |      seq=151            |                         |
   |      progress=45%       |                         |
   |      battery=88%        |                         |
   |      pos=(13.1, 23.2)   |                         |
   |      temp=-18.1°C       |                         |
   |                         |                         |
   |  [7] ACK (seq=151)      |                         |
   |<------------------------|                         |
   |                         |                         |
   |--- T=360s --------------|                         |
   |                         |                         |
   |  [8] MISSION_UPDATE     |                         |
   |------------------------>|                         |
   |      progress=70%       |                         |
   |      battery=80%        |                         |
   |                         |                         |
   |  [9] ACK (seq=152)      |                         |
   |<------------------------|                         |
   |                         |                         |
   |--- T=480s --------------|                         |
   |                         |                         |
   |  [10] MISSION_UPDATE    |                         |
   |------------------------>|                         |
   |      progress=95%       |                         |
   |      battery=73%        |                         |
   |                         |                         |
   |  [11] ACK (seq=153)     |                         |
   |<------------------------|                         |
   |                         |                         |
   |--- T=520s: Completa ----|                         |
   |                         |                         |
   |  [12] MISSION_COMPLETE  |                         |
   |------------------------>|                         |
   |      seq=154            |                         |
   |      mission_id=1001    |                         |
   |      status=SUCCESS     |                         |
   |                         |                         |
   |                         | [13] Marca missão       |
   |                         |      como concluída     |
   |                         |------------------------>|
   |                         |                         |
   |  [14] ACK (seq=154)     |                         |
   |<------------------------|                         |
   |                         |                         |
   | [15] Estado: IDLE       |                         |
   |     Pronto para nova    |                         |
   |     missão              |                         |
   |                         |                         |
```

**Análise do Padrão de Updates:**

- **Frequência 120s:** Conforme requisito do enunciado para atualizações regulares
- **Progresso crescente:** 20% → 45% → 70% → 95% mostrando evolução
- **Bateria decrescente:** 95% → 88% → 80% → 73% simulando consumo realista
- **Posição atualizada:** Coordenadas mudam a cada update, simulando movimento
- **Temperatura variável:** Oscila entre -15°C e -18°C (variação ambiente)

**Decisões de Design:**

Optámos por exigir ACK para MISSION_UPDATE porque, embora menos crítico que ASSIGNMENT, é importante para:
1. Nave-Mãe saber que rover está vivo e operacional
2. Detetar rovers que ficaram silenciosos (possível falha)
3. Manter sincronização do progresso para consultas via API

Se um update perder-se, o próximo (120s depois) compensará, mas confirmação imediata permite deteção rápida de problemas.

#### 3.5.4 MissionLink (UDP) - Checksum Inválido com NACK

Este cenário demonstra como detetamos e recuperamos de corrupção de dados durante transmissão.

```
Rover-001                Nave-Mãe
   |                         |
   |  [1] REQUEST_MISSION    |
   |------------------------>|
   |      seq=200            |
   |      checksum=0xABCD1234|
   |                         |
   |  [2] ACK (seq=200)      |
   |<------------------------|
   |                         |
   |                         | [3] Seleciona missão 1002
   |                         |     Cria payload
   |                         |     Calcula checksum correto
   |                         |
   |  [4] MISSION_ASSIGNMENT |
   |<----------X-------------|  (corrupção durante transmissão!)
   |      seq=500            |
   |      checksum=0x12345678|  (original)
   |                         |
   | [5] Recebe pacote       |
   |     Header: seq=500     |
   |     checksum=0x12345678 |
   |     Payload: CORROMPIDO |
   |     (bits trocados)     |
   |                         |
   | [6] Calcula checksum    |
   |     do payload recebido |
   |     Resultado: 0x87654321|
   |                         |
   | [7] Compara:            |
   |     esperado=0x12345678 |
   |     obtido=0x87654321   |
   |     MISMATCH! ❌        |
   |                         |
   |  [8] NACK (seq=500)     |
   |------------------------>|
   |      reason=CHECKSUM_FAIL (1)
   |                         |
   |                         | [9] Recebe NACK
   |                         |     Identifica problema
   |                         |     de integridade
   |                         |
   |                         | [10] Prepara retransmissão
   |                         |      MESMA mensagem
   |                         |      seq=500 (mantém!)
   |                         |
   |  [11] MISSION_ASSIGNMENT|  (retransmissão)
   |<------------------------|
   |      seq=500 (mesmo!)   |
   |      checksum=0x12345678|
   |      Payload: OK desta vez
   |                         |
   | [12] Recebe novamente   |
   |      Calcula checksum   |
   |      Resultado: 0x12345678
   |                         |
   | [13] Compara:           |
   |      esperado=0x12345678|
   |      obtido=0x12345678  |
   |      MATCH! ✅          |
   |                         |
   | [14] Valida seq=500     |
   |      Não é duplicado    |
   |      (não processámos   |
   |       anteriormente)    |
   |                         |
   | [15] Processa payload   |
   |      Inicia missão 1002 |
   |                         |
   |  [16] ACK (seq=500)     |
   |------------------------>|
   |                         |
   |                         | [17] Missão atribuída
   |                         |      com sucesso
   |                         |
```

**Importância do Checksum CRC32:**

O CRC32 deteta:
- **Bit flips:** Um único bit trocado altera drasticamente o checksum
- **Burst errors:** Múltiplos bits consecutivos corrompidos
- **Byte swaps:** Ordem incorreta de bytes

**Probabilidade de Deteção:** CRC32 deteta 99.9999% dos erros, falhando apenas em ~1 em 4.3 mil milhões de casos (colisões de hash).

**Alternativa ao NACK:**

Poderíamos simplesmente silenciar (não enviar nem ACK nem NACK) e aguardar timeout + retransmissão. Escolhemos NACK explícito porque:
1. **Mais rápido:** Retransmissão imediata vs aguardar 2s de timeout
2. **Diagnóstico:** Reason code permite debugging (ex: verificar interferência eletromagnética)
3. **Estatísticas:** Podemos contar NACKs para avaliar qualidade do link

#### 3.5.5 MissionLink (UDP) - Rover Ocupado com NACK

Este cenário mostra rejeição intencional (não-erro) quando o rover não pode aceitar nova missão.

```
Rover-001                Nave-Mãe
   |                         |
   | [Estado: MISSION]       |
   | [Missão 1001 ativa]     |
   | [Progress: 50%]         |
   | [Battery: 85%]          |
   |                         |
   |  [1] MISSION_ASSIGNMENT |  (Nave tenta atribuir missão 1002)
   |<------------------------|
   |      seq=600            |
   |      mission_id=1002    |
   |      task=DRILL         |
   |                         |
   | [2] Recebe mensagem     |
   |     Checksum: OK ✅     |
   |     Sequence: OK ✅     |
   |                         |
   | [3] Verifica estado:    |
   |     current_mission=1001|
   |     state=MISSION       |
   |     → JÁ OCUPADO!       |
   |                         |
   | [4] Decisão: REJEITAR   |
   |     Não pode executar   |
   |     duas missões        |
   |     simultaneamente     |
   |                         |
   |  [5] NACK (seq=600)     |
   |------------------------>|
   |      reason=BUSY (2)    |
   |                         |
   |                         | [6] Recebe NACK reason=2
   |                         |     Interpreta: rover ocupado
   |                         |
   |                         | [7] NÃO retransmite
   |                         |     (não é erro de rede)
   |                         |
   |                         | [8] Marca missão 1002
   |                         |     como PENDING
   |                         |
   |                         | [9] Aguarda REQUEST
   |                         |     futuro do rover
   |                         |
   |--- T+300s: Rover -------|
   |    completa missão 1001 |
   |                         |
   |  [10] MISSION_COMPLETE  |
   |------------------------>|
   |      mission_id=1001    |
   |      status=SUCCESS     |
   |                         |
   |  [11] ACK               |
   |<------------------------|
   |                         |
   | [12] Estado: IDLE       |
   |                         |
   |  [13] REQUEST_MISSION   |
   |------------------------>|
   |      seq=601            |
   |                         |
   |  [14] ACK (seq=601)     |
   |<------------------------|
   |                         |
   |                         | [15] Consulta fila
   |                         |      Encontra missão 1002
   |                         |      PENDING
   |                         |
   |  [16] MISSION_ASSIGNMENT|
   |<------------------------|
   |      mission_id=1002    |
   |      (finalmente!)      |
   |                         |
   |  [17] ACK               |
   |------------------------>|
   |                         |
   | [18] Inicia missão 1002 |
   |                         |
```

**Códigos de Reason para NACK:**

Definimos os seguintes códigos (uint8):

| Código | Nome | Significado | Ação |
|--------|------|-------------|------|
| 1 | CHECKSUM_FAIL | Checksum inválido | Retransmitir |
| 2 | BUSY | Rover ocupado | Não retransmitir, enfileirar |
| 3 | LOW_BATTERY | Bateria insuficiente | Não retransmitir, missão impossível |
| 4 | INVALID_AREA | Área fora de alcance | Não retransmitir, missão inválida |
| 5 | UNKNOWN_TYPE | Tipo de mensagem desconhecido | Não retransmitir, bug no código |

**Distinção Crítica:**

- **Erros recuperáveis (1):** Retransmissão automática
- **Erros de estado (2-3):** Aguardar mudança de condições
- **Erros de configuração (4-5):** Requerem intervenção humana

#### 3.5.6 MissionLink (UDP) - Rover com Bateria Baixa (NACK)

Cenário complementar ao anterior, mostrando rejeição por bateria insuficiente.

```
Rover-002                Nave-Mãe
   |                         |
   | [Estado: IDLE]          |
   | [Battery: 18%]          |  (abaixo do mínimo!)
   |                         |
   |  [1] REQUEST_MISSION    |
   |------------------------>|
   |      seq=700            |
   |      (rover pede missão)|
   |                         |
   |  [2] ACK (seq=700)      |
   |<------------------------|
   |                         |
   |                         | [3] Seleciona missão 1003
   |                         |     duration=1800s (30min)
   |                         |     Consumo estimado: 25%
   |                         |
   |  [4] MISSION_ASSIGNMENT |
   |<------------------------|
   |      mission_id=1003    |
   |      duration=1800      |
   |      task=SAMPLE        |
   |                         |
   | [5] Recebe assignment   |
   |     Checksum: OK ✅     |
   |                         |
   | [6] Valida requisitos:  |
   |     Calcula energia     |
   |     necessária          |
   |     → 25% + margem 10%  |
   |     → Total: 35%        |
   |                         |
   | [7] Verifica bateria:   |
   |     Atual: 18%          |
   |     Necessário: 35%     |
   |     → INSUFICIENTE! ❌  |
   |                         |
   | [8] Decisão: REJEITAR   |
   |     Aceitar causaria    |
   |     falha no meio da    |
   |     missão (perigoso)   |
   |                         |
   |  [9] NACK (seq=800)     |
   |------------------------>|
   |      reason=LOW_BATTERY (3)
   |      battery_level=18.0 |  (info adicional)
   |                         |
   |                         | [10] Recebe NACK reason=3
   |                         |      battery=18%
   |                         |
   |                         | [11] Analisa situação:
   |                         |      Rover indisponível
   |                         |      até recarregar
   |                         |
   |                         | [12] Marca rover como
   |                         |      LOW_POWER_MODE
   |                         |
   |                         | [13] Reassigna missão
   |                         |      1003 para Rover-003
   |                         |
   |--- T+2h: Recarga solar-|
   |                         |
   | [14] Battery: 95%       |
   |      (recuperado)       |
   |                         |
   |  [15] REQUEST_MISSION   |
   |------------------------>|
   |      seq=701            |
   |                         |
   |  [16] ACK               |
   |<------------------------|
   |                         |
   |                         | [17] Remove flag
   |                         |      LOW_POWER_MODE
   |                         |
   |                         | [18] Atribui nova missão
   |                         |
```

**Gestão Inteligente de Energia:**

Esta validação pré-aceitação evita:
1. **Missões incompletas:** Rover ficando sem bateria a meio
2. **Dados perdidos:** Missão 80% completa mas sem energia para transmitir resultados
3. **Rover "morto":** Bateria esgotada longe da estação de recarga

**Threshold de Bateria:**

Definimos requisitos mínimos por tipo de tarefa:

| Task Type | Duração Típica | Consumo Estimado | Mínimo Requerido |
|-----------|----------------|------------------|------------------|
| SURVEY | 20 min | 15% | 20% (margem 5%) |
| IMAGE | 30 min | 25% | 30% (margem 5%) |
| SAMPLE | 45 min | 35% | 40% (margem 5%) |
| DRILL | 60 min | 50% | 55% (margem 5%) |

#### 3.5.7 MissionLink (UDP) - Missão Completa (Fluxo Completo)

Diagrama final mostrando o ciclo completo desde request até conclusão bem-sucedida.

```
Rover-003                Nave-Mãe              Ground Control
   |                         |                         |
   | [T=0s]                  |                         |
   | [Estado: IDLE]          |                         |
   | [Battery: 100%]         |                         |
   |                         |                         |
   |  [1] REQUEST_MISSION    |                         |
   |------------------------>|                         |
   |      seq=1000           |                         |
   |                         |                         |
   |  [2] ACK (seq=1000)     |                         |
   |<------------------------|                         |
   |                         |                         |
   |                         | [3] mission_manager     |
   |                         |     seleciona missão    |
   |                         |     apropriada          |
   |                         |                         |
   |  [4] MISSION_ASSIGNMENT |                         |
   |<------------------------|                         |
   |      seq=2000           |                         |
   |      mission_id=1005    |                         |
   |      area=(20,30)-(25,35)|                        |
   |      task=IMAGE (4)     |                         |
   |      duration=1200s     |                         |
   |                         |                         |
   | [5] Valida:             |                         |
   |     ✅ Checksum OK      |                         |
   |     ✅ Battery OK (100%)|                         |
   |     ✅ Estado IDLE      |                         |
   |                         |                         |
   |  [6] ACK (seq=2000)     |                         |
   |------------------------>|                         |
   |                         |                         |
   | [7] Estado: MISSION     |                         |
   |     Inicia navegação    |                         |
   |     para área alvo      |                         |
   |                         |                         |
   |--- T=120s --------------|                         |
   |                         |                         |
   |  [8] MISSION_UPDATE     |                         |
   |------------------------>|                         |
   |      seq=1001           |                         |
   |      progress=15%       |                         |
   |      battery=97%        |                         |
   |      pos=(21.2, 30.5)   |                         |
   |                         |                         |
   |  [9] ACK (seq=1001)     |                         |
   |<------------------------|                         |
   |                         |                         |
   |                         |  [10] GET /missions/1005|
   |                         |<------------------------|
   |                         |                         |
   |                         |  [11] JSON: 15% done    |
   |                         |       battery 97%       |
   |                         |------------------------>|
   |                         |                         |
   |--- T=240s --------------|                         |
   |                         |                         |
   |  [12] MISSION_UPDATE    |                         |
   |------------------------>|                         |
   |      progress=35%       |                         |
   |      battery=93%        |                         |
   |                         |                         |
   |  [13] ACK               |                         |
   |<------------------------|                         |
   |                         |                         |
   |--- T=360s --------------|                         |
   |                         |                         |
   |  [14] MISSION_UPDATE    |                         |
   |------------------------>|                         |
   |      progress=58%       |                         |
   |      battery=88%        |                         |
   |                         |                         |
   |  [15] ACK               |                         |
   |<------------------------|                         |
   |                         |                         |
   |--- T=480s --------------|                         |
   |                         |                         |
   |  [16] MISSION_UPDATE    |                         |
   |------------------------>|                         |
   |      progress=80%       |                         |
   |      battery=83%        |                         |
   |                         |                         |
   |  [17] ACK               |                         |
   |<------------------------|                         |
   |                         |                         |
   |--- T=600s --------------|                         |
   |                         |                         |
   |  [18] MISSION_UPDATE    |                         |
   |------------------------>|                         |
   |      progress=100%      |                         |
   |      battery=78%        |                         |
   |      (captura completa) |                         |
   |                         |                         |
   |  [19] ACK               |                         |
   |<------------------------|                         |
   |                         |                         |
   | [20] Prepara dados      |                         |
   |      de conclusão       |                         |
   |                         |                         |
   |  [21] MISSION_COMPLETE  |                         |
   |------------------------>|                         |
   |      seq=1005           |                         |
   |      mission_id=1005    |                         |
   |      status=SUCCESS (1) |                         |
   |                         |                         |
   |                         | [22] Atualiza DB:       |
   |                         |      mission.status =   |
   |                         |      COMPLETED          |
   |                         |      end_time = now()   |
   |                         |                         |
   |  [23] ACK (seq=1005)    |                         |
   |<------------------------|                         |
   |                         |                         |
   | [24] Estado: IDLE       |                         |
   |      Battery: 78%       |                         |
   |      Pronto para nova   |                         |
   |      missão             |                         |
   |                         |                         |
   |                         |  [25] GET /missions/1005|
   |                         |<------------------------|
   |                         |                         |
   |                         |  [26] JSON: COMPLETED   |
   |                         |       100%, SUCCESS     |
   |                         |------------------------>|
   |                         |                         |
```

**Métricas do Ciclo Completo:**

- **Duração total:** 600s (10 minutos)
- **Updates enviados:** 5 (cada 120s)
- **Mensagens totais:** 16 (REQUEST, ASSIGNMENT, 5 UPDATEs, COMPLETE + ACKs)
- **Bytes transmitidos:** ~800 bytes (~1.3 bytes/segundo em média)
- **Bateria consumida:** 22% (100% → 78%)
- **Sucessos/Falhas:** 100% sucesso (todos os ACKs recebidos)

**Observações Importantes:**

1. **Updates regulares:** A cada 120s conforme especificação
2. **Progresso não-linear:** 15% → 35% → 58% → 80% → 100% (realista para navegação + captura)
3. **Bateria decrescente:** Consumo constante e previsível
4. **API sempre atualizada:** Ground Control pode consultar a qualquer momento
5. **Conclusão explícita:** MISSION_COMPLETE necessário para fechar ciclo

### 3.6 Diagramas TelemetryStream (TCP)

#### 3.6.1 TelemetryStream - Estabelecimento de Conexão

```
Rover-001                Nave-Mãe
   |                         |
   |  [1] TCP SYN            |
   |------------------------>|
   |                         |
   |  [2] TCP SYN-ACK        |
   |<------------------------|
   |                         |
   |  [3] TCP ACK            |
   |------------------------>|
   |                         |
   | [4] Conexão estabelecida|
   |========================================|
   |                         |              | (conexão persistente)
   |  [5] TELEMETRY          |              |
   |------------------------>|              |
   |   battery=100%, temp=-15°C            |
   |                         |              |
   |--- Aguardar 2s ---------|              |
   |                         |              |
   |  [6] TELEMETRY          |              |
   |------------------------>|              |
   |   battery=99.8%, temp=-16°C           |
   |                         |              |
   |--- Aguardar 2s ---------|              |
   |                         |              |
   |  [7] TELEMETRY          |              |
   |------------------------>|              |
   |   battery=99.5%, temp=-14°C           |
   |                         |              |
   |       (continua...)     |              |
   |                         |              |
   |========================================|
   |                         |
   |  [8] TCP FIN            |  (quando rover desliga)
   |------------------------>|
   |                         |
   |  [9] TCP ACK            |
   |<------------------------|
   |                         |
```

**Vantagens do TCP para Telemetria:**

- **Setup único:** Handshake TCP nos passos 1-3, depois stream contínuo
- **Sem ACKs aplicacionais:** TCP cuida das confirmações (transparente para nós)
- **Ordem garantida:** Telemetria #100 sempre chega antes de #101
- **Controlo de fluxo:** Se Nave-Mãe ficar lenta, TCP automaticamente desacelera Rover

**Análise de Performance TCP:**

Com latência de ~400ms e 5% de perda:
- **Handshake:** ~1200ms (3-way: SYN, SYN-ACK, ACK)
- **Primeira telemetria:** ~1600ms após connect()
- **Telemetrias subsequentes:** Overhead negligível (TCP já estabelecido)
- **Retransmissões TCP:** Automáticas e invisíveis para aplicação

Este overhead inicial de ~1.6s é aceitável pois a conexão persiste durante toda a missão (10-60 minutos), amortizando completamente o custo de setup.

#### 3.6.2 TelemetryStream - Streaming Contínuo de Telemetria

Este diagrama mostra o padrão de telemetria durante operação normal, com envio periódico a cada 2 segundos.

```
Rover-001                Nave-Mãe              Telemetry DB
   |                         |                         |
   | [Conexão TCP ativa]     |                         |
   | [Estado: MISSION]       |                         |
   |                         |                         |
   |--- T=0s ----------------|                         |
   |                         |                         |
   |  [1] TELEMETRY          |                         |
   |========================>|  (TCP garante entrega)  |
   |   rover_id="ROVER-001"  |                         |
   |   pos=(10.5, 20.3, 0.0) |                         |
   |   battery=100.0%        |                         |
   |   speed=1.5 m/s         |                         |
   |   temp=-15.2°C          |                         |
   |   state=MISSION (2)     |                         |
   |   timestamp=1701432000  |                         |
   |                         |                         |
   |                         | [2] Processa telemetria |
   |                         | [3] Atualiza cache      |
   |                         |     (últimos valores)   |
   |                         | [4] Insere em BD        |
   |                         |------------------------>|
   |                         |                         |
   |--- T=2s ----------------|                         |
   |                         |                         |
   |  [5] TELEMETRY          |                         |
   |========================>|                         |
   |   pos=(10.52, 20.31, 0.0)|  (rover moveu-se)     |
   |   battery=99.9%         |  (consumo mínimo)       |
   |   speed=1.5 m/s         |                         |
   |   temp=-15.3°C          |                         |
   |   state=MISSION         |                         |
   |                         |                         |
   |                         | [6] Processa + Persiste |
   |                         |------------------------>|
   |                         |                         |
   |--- T=4s ----------------|                         |
   |                         |                         |
   |  [7] TELEMETRY          |                         |
   |========================>|                         |
   |   pos=(10.55, 20.33, 0.0)|                       |
   |   battery=99.8%         |                         |
   |   speed=1.6 m/s         |  (acelerou ligeiramente)|
   |   temp=-15.1°C          |                         |
   |                         |                         |
   |                         | [8] Processa + Persiste |
   |                         |------------------------>|
   |                         |                         |
   |--- T=6s ----------------|                         |
   |                         |                         |
   |  [9] TELEMETRY          |                         |
   |========================>|                         |
   |   pos=(10.58, 20.35, 0.0)|                       |
   |   battery=99.7%         |                         |
   |   speed=1.5 m/s         |                         |
   |   temp=-14.9°C          |  (aquecimento motores) |
   |                         |                         |
   |                         | [10] Processa + Persiste|
   |                         |------------------------>|
   |                         |                         |
   |      (continua a cada 2s indefinidamente...)      |
   |                         |                         |
```

**Características do Stream TCP:**

1. **Frequência Constante:** 2 segundos exatos entre mensagens
2. **Sem Gaps:** TCP garante que todas as mensagens chegam
3. **Ordem Preservada:** Mensagem N sempre antes de N+1
4. **Backpressure Automático:** Se Nave-Mãe ficar lenta processando, TCP desacelera Rover transparentemente

**Volume de Dados:**

Por hora de telemetria:
- Frequência: 1 mensagem / 2s = 30 mensagens/minuto = 1800 mensagens/hora
- Tamanho por mensagem: 16 bytes (header) + 41 bytes (payload) = 57 bytes
- **Total/hora:** 1800 × 57 = 102,600 bytes ≈ **100 KB/hora**

Para uma missão de 8 horas: ~800 KB - extremamente eficiente!

**Comparação com HTTP Polling:**

Se usássemos HTTP REST (polling cada 2s):
```
Rover → Nave: POST /telemetry HTTP/1.1
              Content-Type: application/json
              Content-Length: 180
              
              {"rover_id": "ROVER-001", ...}

Nave → Rover: HTTP/1.1 200 OK
              Content-Length: 15
              
              {"status": "ok"}
```

Overhead HTTP: ~350 bytes por request (headers + JSON)
Total/hora: 1800 × 350 = 630 KB - **6.3x mais que TCP binário!**

#### 3.6.3 TelemetryStream - Ciclo de Vida Completo (Início ao Fim)

Diagrama integrando estabelecimento, streaming durante missão e encerramento.

```
Rover-002                Nave-Mãe TS Server    Mission Manager
   |                         |                         |
   | [T=0s: Startup]         |                         |
   | [Estado: IDLE]          |                         |
   |                         |                         |
   |  [1] TCP SYN            |                         |
   |------------------------>|                         |
   |   dst=10.0.10.20:12001  |                         |
   |                         |                         |
   |  [2] TCP SYN-ACK        |                         |
   |<------------------------|                         |
   |                         |                         |
   |  [3] TCP ACK            |                         |
   |------------------------>|                         |
   |                         |                         |
   | [4] Conexão estabelecida|                         |
   |<==========================================>|       |
   |            (socket conectado)                     |
   |                         |                         |
   |                         | [5] Cria thread para    |
   |                         |     este rover          |
   |                         |                         |
   |                         | [6] Registra rover      |
   |                         |     como ONLINE         |
   |                         |------------------------>|
   |                         |                         |
   |--- T=2s (idle) ---------|                         |
   |                         |                         |
   |  [7] TELEMETRY          |                         |
   |========================>|                         |
   |   state=IDLE (0)        |                         |
   |   battery=100%          |                         |
   |   speed=0.0 m/s         |  (parado)               |
   |   pos=(0.0, 0.0, 0.0)   |  (posição inicial)      |
   |                         |                         |
   |                         | [8] Atualiza: last_seen |
   |                         |     rover_state=IDLE    |
   |                         |------------------------>|
   |                         |                         |
   |--- (Rover pede missão via ML, recebe assignment)--|
   |                         |                         |
   |--- T=120s (em missão)---|                         |
   |                         |                         |
   | [9] Estado: MISSION     |                         |
   |                         |                         |
   |  [10] TELEMETRY         |                         |
   |========================>|                         |
   |   state=MISSION (2)     |                         |
   |   battery=95%           |                         |
   |   speed=1.5 m/s         |  (em movimento)         |
   |   pos=(12.3, 22.1, 0.0) |  (progrediu)            |
   |   temp=-16.5°C          |                         |
   |                         |                         |
   |                         | [11] Atualiza estado    |
   |                         |      rover_state=MISSION|
   |                         |------------------------>|
   |                         |                         |
   |--- T=122s --------------|                         |
   |  [12] TELEMETRY         |                         |
   |========================>|                         |
   |   battery=94.9%         |                         |
   |   pos=(12.33, 22.14, 0.0)|                       |
   |                         |                         |
   |--- T=124s --------------|                         |
   |  [13] TELEMETRY         |                         |
   |========================>|                         |
   |   battery=94.8%         |                         |
   |   pos=(12.36, 22.17, 0.0)|                       |
   |                         |                         |
   |    (stream contínua durante toda a missão...)     |
   |                         |                         |
   |--- T=600s: Missão ------|                         |
   |    completa             |                         |
   |                         |                         |
   |  [14] TELEMETRY         |                         |
   |========================>|                         |
   |   state=IDLE (0)        |  (voltou a idle)        |
   |   battery=78%           |                         |
   |   speed=0.0 m/s         |  (parou)                |
   |   pos=(15.7, 25.9, 0.0) |  (área final)           |
   |                         |                         |
   |                         | [15] Atualiza estado    |
   |                         |      rover_state=IDLE   |
   |                         |------------------------>|
   |                         |                         |
   |--- T=602s --------------|                         |
   |  [16] TELEMETRY         |                         |
   |========================>|                         |
   |   state=IDLE            |                         |
   |   battery=78%           |  (mantém)               |
   |                         |                         |
   |--- T=604s --------------|                         |
   |  [17] TELEMETRY         |                         |
   |========================>|                         |
   |                         |                         |
   |--- (Rover pode pedir nova missão ou desligar)-----|
   |                         |                         |
   |--- T=700s: Shutdown ----|                         |
   |                         |                         |
   | [18] Fecha socket       |                         |
   |  socket.close()         |                         |
   |                         |                         |
   |  [19] TCP FIN           |                         |
   |------------------------>|                         |
   |                         |                         |
   |  [20] TCP ACK           |                         |
   |<------------------------|                         |
   |                         |                         |
   |  [21] TCP FIN           |                         |
   |<------------------------|                         |
   |                         |                         |
   |  [22] TCP ACK           |                         |
   |------------------------>|                         |
   |                         |                         |
   | [23] Conexão fechada    |                         |
   |                         |                         |
   |                         | [24] Deteta EOF         |
   |                         |      recv() = 0 bytes   |
   |                         |                         |
   |                         | [25] Remove rover da    |
   |                         |      lista de ativos    |
   |                         |------------------------>|
   |                         |                         |
   |                         | [26] Termina thread     |
   |                         |                         |
```

**Análise do Ciclo de Vida:**

**Fase 1 - Setup (passos 1-6):**
- Handshake TCP: ~1.2s com latência de 400ms
- Criação de thread dedicada na Nave-Mãe
- Registo do rover como ONLINE

**Fase 2 - Idle Streaming (passos 7-8):**
- Rover envia telemetria mesmo quando idle
- Permite Nave-Mãe saber que rover está vivo
- Detecção de rovers "desaparecidos" (se não enviar por 10s)

**Fase 3 - Mission Streaming (passos 9-13):**
- Stream contínua cada 2s durante toda a missão
- Estado muda para MISSION
- Posição, bateria e temperatura atualizam em tempo real
- ~300 mensagens durante missão de 10 minutos

**Fase 4 - Post-Mission Streaming (passos 14-17):**
- Rover volta a IDLE mas continua enviando telemetria
- Pronto para nova missão sem reestabelecer conexão
- Conexão TCP persiste

**Fase 5 - Shutdown (passos 18-26):**
- Encerramento gracioso com TCP FIN (4-way handshake)
- Nave-Mãe deteta EOF no recv()
- Limpeza de recursos e remoção do rover

**Vantagens da Conexão Persistente:**

1. **Eficiência:** Handshake apenas uma vez no início
2. **Latência Previsível:** Sem variação de conexões/desconexões
3. **Stateful:** Nave-Mãe sabe quais rovers estão conectados
4. **Detecção de Falhas:** Se conexão cair, rover "desapareceu"

**Gestão de Múltiplos Rovers:**

Com 4 rovers simultâneos:
```python
# Nave-Mãe TS Server:
def start_server():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(('0.0.0.0', 12001))
    sock.listen(10)  # Aceitar até 10 rovers
    
    while True:
        client, addr = sock.accept()
        print(f"Rover conectado: {addr}")
        
        # Thread dedicada para cada rover
        thread = threading.Thread(
            target=handle_rover,
            args=(client, addr),
            daemon=True
        )
        thread.start()

def handle_rover(sock, addr):
    """Handler para um rover específico (thread dedicada)."""
    try:
        while True:
            # Ler mensagem (bloqueante, mas não afeta outros rovers)
            data = recv_full_message(sock)
            
            if not data:  # EOF: rover desconectou
                break
            
            # Processar telemetria
            header, payload = decode_message(data)
            telemetry = decode_telemetry(payload)
            
            # Atualizar estado global (thread-safe)
            with state_lock:
                update_rover_state(telemetry)
    
    except ConnectionError:
        print(f"Rover {addr} desconectou abruptamente")
    finally:
        sock.close()
        with state_lock:
            remove_rover(addr)
```

**Thread-Safety:**

Operações críticas (atualizar `rovers_state`, `missions_state`) são protegidas por locks:

```python
import threading

state_lock = threading.Lock()
rovers_state = {}  # Compartilhado entre threads

def update_rover_state(telemetry):
    """Thread-safe: múltiplas threads podem chamar simultaneamente."""
    with state_lock:
        rover_id = telemetry['rover_id']
        rovers_state[rover_id] = {
            'position': telemetry['position'],
            'battery': telemetry['battery'],
            'state': telemetry['state'],
            'last_seen': time.time()
        }
```

### 3.7 Módulo Comum (`common/protocol.py`)

Para evitar duplicação de código, centralizámos toda a lógica de encoding/decoding num módulo partilhado:

```python
# common/protocol.py

import struct
import zlib

# Constantes
HEADER_FORMAT = '!B I I 3s I'
HEADER_SIZE = 16

# Tipos de mensagens
MSG_REQUEST_MISSION = 1
MSG_MISSION_ASSIGNMENT = 2
MSG_MISSION_UPDATE = 3
MSG_MISSION_COMPLETE = 4
MSG_ACK = 5
MSG_NACK = 6
MSG_TELEMETRY = 7

# Task types
TASK_SURVEY = 1
TASK_SAMPLE = 2
TASK_DRILL = 3
TASK_IMAGE = 4

def encode_message(msg_type, sequence, payload):
    """
    Codifica uma mensagem no formato binário.
    
    Args:
        msg_type: código do tipo (1-7)
        sequence: número de sequência
        payload: bytes do payload
    
    Returns:
        bytes: mensagem completa (header + payload)
    """
    checksum = zlib.crc32(payload) & 0xFFFFFFFF
    reserved = b'\x00\x00\x00'
    length = len(payload)
    
    header = struct.pack(HEADER_FORMAT, 
                         msg_type, sequence, checksum, reserved, length)
    
    return header + payload

def decode_message(data):
    """
    Descodifica uma mensagem binária.
    
    Args:
        data: bytes da mensagem completa
    
    Returns:
        tuple: (header_dict, payload_bytes)
    
    Raises:
        ValueError: se checksum inválido
    """
    if len(data) < HEADER_SIZE:
        raise ValueError("Mensagem demasiado curta")
    
    header_bytes = data[:HEADER_SIZE]
    payload = data[HEADER_SIZE:]
    
    msg_type, sequence, checksum, reserved, length = struct.unpack(
        HEADER_FORMAT, header_bytes)
    
    # Validar checksum
    actual_checksum = zlib.crc32(payload) & 0xFFFFFFFF
    if actual_checksum != checksum:
        raise ValueError(f"Checksum inválido: esperado {checksum}, obtido {actual_checksum}")
    
    # Validar length
    if len(payload) != length:
        raise ValueError(f"Length inválido: esperado {length}, obtido {len(payload)}")
    
    header = {
        'msg_type': msg_type,
        'sequence': sequence,
        'checksum': checksum,
        'length': length
    }
    
    return header, payload

def encode_mission_assignment(mission_id, area, task_type, duration):
    """Codifica payload de MISSION_ASSIGNMENT."""
    return struct.pack('!I 4f I I',
                       mission_id,
                       area[0], area[1], area[2], area[3],
                       task_type,
                       duration)

def decode_mission_assignment(payload):
    """Descodifica payload de MISSION_ASSIGNMENT."""
    data = struct.unpack('!I 4f I I', payload)
    return {
        'mission_id': data[0],
        'area': (data[1], data[2], data[3], data[4]),
        'task_type': data[5],
        'duration': data[6]
    }

# (funções similares para outros tipos de mensagem...)
```

**Vantagens da Centralização:**

- **DRY (Don't Repeat Yourself):** Lógica de encoding/decoding num só lugar
- **Consistência:** Rovers e Nave-Mãe usam exatamente o mesmo código
- **Manutenção:** Alterações ao protocolo requerem mudanças num único ficheiro
- **Testabilidade:** Podemos testar o módulo independentemente

### 3.8 Resumo dos Diagramas de Sequência

Desenvolvemos um total de **10 diagramas detalhados** cobrindo todos os cenários de comunicação:

**MissionLink (UDP) - 7 diagramas:**

1. ✅ **Atribuição Normal:** Fluxo completo REQUEST → ASSIGNMENT → UPDATES → COMPLETE
2. ✅ **Perda de Pacote:** Retransmissões e deteção de duplicados
3. ✅ **Updates Periódicos:** Padrão de comunicação durante missão (120s)
4. ✅ **Checksum Inválido:** NACK com reason=CHECKSUM_FAIL e retransmissão
5. ✅ **Rover Ocupado:** NACK com reason=BUSY, enfileiramento de missão
6. ✅ **Bateria Baixa:** NACK com reason=LOW_BATTERY, rejeição inteligente
7. ✅ **Missão Completa:** Ciclo completo de 10 minutos com todas as fases

**TelemetryStream (TCP) - 3 diagramas:**

8. ✅ **Estabelecimento:** Handshake TCP 3-way e criação de thread
9. ✅ **Streaming Contínuo:** Telemetria cada 2s com análise de volume
10. ✅ **Ciclo de Vida Completo:** Do connect() ao close() incluindo missão

**Cobertura Total:**

- ✅ Cenários de sucesso (fluxos normais)
- ✅ Cenários de erro de rede (perda, corrupção)
- ✅ Cenários de erro de lógica (rover ocupado, bateria baixa)
- ✅ Integração com componentes (Mission Manager, Ground Control, Telemetry DB)
- ✅ Análise quantitativa (bytes, timing, consumo de bateria)

### 3.9 Estrutura Final dos Ficheiros

Após esta fase de design, a nossa estrutura de projeto ficou:

### 3.10 Validação do Design
CC/Trabalho/
├── common/
│   ├── __init__.py
│   └── protocol.py          # ★ Módulo centralizado de protocolo
│
├── rover/
│   ├── ml_client_binary.py
│   ├── telemetry_client_binary.py
│   └── rover_sim.py
│
├── nave-mae/
│   ├── ml_server_binary.py
│   ├── telemetry_server_binary.py
│   ├── api_server_http.py
│   ├── mission_manager.py
│   └── start_all_servers.py
│
├── ground-control/
│   └── gc_client_http.py
│
└── docs/
    └── specs/
        ├── protocol-ml.md   # ★ Especificação detalhada ML
        ├── protocol-ts.md   # ★ Especificação detalhada TS
        └── api-spec.md      # ★ Especificação REST API
```

### 3.8 Validação do Design

Antes de prosseguirmos para implementação, validámos o nosso design face aos requisitos:
### 3.11 Análise de Eficiência
**Checklist de Requisitos do Enunciado:**

✅ **"Desenvolver um protocolo aplicacional (MissionLink - ML) sobre UDP"**
   - Protocolo binário definido com 7 tipos de mensagem
   - Formato de header e payloads especificados byte-a-byte

✅ **"Mecanismos adicionais para garantir a entrega e integridade dos pacotes"**
   - Números de sequência para deteção de duplicados
   - Checksums CRC32 para validação de integridade
   - ACK/NACK explícitos
   - Retransmissões com timeout e backoff

✅ **"Implementar um protocolo aplicacional (TelemetryStream - TS) sobre TCP"**
   - Reutilização do formato binário
   - Conexões persistentes
   - Envio periódico cada 2 segundos

✅ **"Desenvolver uma API de Observação na Nave-Mãe"**
   - HTTP REST com 4 endpoints principais
   - Formato JSON para respostas
   - Agregação de dados de ML e TS

✅ **"Definição dos protocolos, formatos de mensagem, diagramas de sequência"**
   - Todos os formatos documentados
   - Três diagramas de sequência detalhados
   - Especificações completas em `docs/specs/`

### 3.9 Análise de Eficiência

Fizemos uma análise quantitativa da eficiência do nosso protocolo binário:

**Comparação: Binário vs JSON**

Exemplo: MISSION_ASSIGNMENT

```python
# Formato Binário:
# Header: 16 bytes
# Payload: 28 bytes (mission_id + area + task + duration)
# Total: 44 bytes

# Formato JSON equivalente:
json_msg = {
    "type": "MISSION_ASSIGNMENT",
    "sequence": 200,
    "payload": {
        "mission_id": 1001,
### 3.12 Decisões de Design Justificadas "x2": 15.7, "y2": 25.9},
        "task_type": "IMAGE",
        "duration": 1800
    }
}
# JSON string: ~180 bytes (sem indentação)

# Economia: (180 - 44) / 180 = 75.5% de redução!
```

**Projeção de Banda ao Longo de uma Missão:**

Considerando uma missão típica de 30 minutos:
- 1 REQUEST_MISSION: 16 bytes (header apenas)
- 1 MISSION_ASSIGNMENT: 44 bytes
- 15 MISSION_UPDATEs (cada 2 min): 15 × 37 bytes = 555 bytes
- 1 MISSION_COMPLETE: 21 bytes
- ACKs diversos: ~20 × 20 bytes = 400 bytes
- **Total ML:** ~1036 bytes ≈ 1 KB

Para telemetria no mesmo período:
- 900 mensagens TELEMETRY (cada 2s): 900 × 57 bytes = 51.3 KB
- **Total TS:** ~51 KB

**Total por missão: ~52 KB** - extremamente eficiente para uma missão de 30 minutos!

Com o link de 5 Mbps, este tráfego representa apenas 0.002% da capacidade, deixando ampla margem para múltiplos rovers e outros serviços.

### 3.10 Decisões de Design Justificadas

Resumimos as principais decisões tomadas nesta fase:

| Decisão | Alternativa Considerada | Justificação da Escolha |
|---------|-------------------------|-------------------------|
| Protocolo binário | JSON/texto | 75% de economia de banda, crucial em links limitados |
| CRC32 para checksums | MD5/SHA | CRC32 suficiente para deteção de erros, muito mais rápido |
| Header fixo 16 bytes | Header variável | Parsing mais simples e rápido, alinhamento ideal |
| ACK/NACK explícitos | Apenas timeouts | Distinção entre perda e rejeição, recuperação mais rápida |
| TCP para telemetria | UDP multicast | Confiabilidade mais importante que latência mínima |
| HTTP REST para API | WebSockets | Simplicidade, stateless, suficiente para polling |
| Thread por rover (TS) | Async I/O | Simplicidade de código, overhead aceitável para 4-10 rovers |
| Timeout 2s para ACK | 1s ou 5s | Baseado em RTT medido (~770ms), margem de segurança 2.5x |
| Módulo `common/` | Código duplicado | Manutenibilidade, consistência, testabilidade |

### 3.13 Resultados da Fase 2

Ao concluirmos a Fase 2, produzimos:

✅ **Especificação Completa do Protocolo Binário:**
- Header de 16 bytes documentado
- 7 tipos de mensagem com formatos byte-a-byte
- Funções de encoding/decoding em `common/protocol.py`

✅ **Mecanismos de Confiabilidade sobre UDP:**
- Números de sequência
- Checksums CRC32
- ACK/NACK com retransmissões
- Timeouts adaptativos

✅ **Especificação do TelemetryStream TCP:**
- Reutilização do formato binário
- Padrão de conexão persistente
- Frequência de 2 segundos

✅ **API de Observação HTTP REST:**
- 4 endpoints documentados
- Formato JSON das respostas
- Arquitetura stateless

✅ **Diagramas de Sequência (10 diagramas completos):**
- **ML/UDP (7):** Atribuição normal, perda de pacotes, updates periódicos, checksum inválido, rover ocupado, bateria baixa, missão completa
- **TS/TCP (3):** Estabelecimento, streaming contínuo, ciclo de vida completo
- Cobertura total de cenários normais e de erro

✅ **Análise de Eficiência:**
- 75% de economia vs JSON
- ~52 KB por missão de 30 min
- <0.01% de utilização do link

### 3.14 Próximos Passos

Com o design completo e validado, estamos prontos para a **Fase 3: Implementação do MissionLink (ML)**. Nesta fase, vamos:

1. Implementar o servidor ML na Nave-Mãe (`ml_server_binary.py`)
2. Implementar o cliente ML no Rover (`ml_client_binary.py`)
3. Implementar o gestor de missões (`mission_manager.py`)
4. Testar comunicação básica entre um rover e a nave
5. Testar mecanismos de confiabilidade (retransmissões, checksums)
6. Validar com múltiplos rovers simultâneos

---

*Fim da Fase 2*

