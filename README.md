# README - Trabalho Prático 2 - Comunicações por Computador

**Universidade do Minho - Licenciatura em Engenharia Informática**  
**Grupo:** PL309  
**Ano Letivo:** 2025/2026

---

## 📊 Estado Atual

👉 **[VER ESTADO COMPLETO](ESTADO_ATUAL.md)** - Resumo detalhado do progresso

**Fases Concluídas:**
- ✅ **Fase 1:** Preparação e Ambiente (100%)
- ✅ **Fase 2:** Design dos Protocolos (100%)

**Próxima Fase:**
- 🔜 **Fase 3:** Implementação MissionLink (UDP)

---

## 📋 Descrição do Projeto

Desenvolvimento de protocolos de comunicação para uma missão espacial simulada, envolvendo:
- **MissionLink (ML):** Protocolo sobre UDP para comunicação crítica de missões
- **TelemetryStream (TS):** Protocolo sobre TCP para telemetria contínua
- **API de Observação:** Interface HTTP/WebSocket para monitorização em tempo real
- **Ground Control:** Aplicação de visualização dos dados da missão

---

## 🗂️ Estrutura do Projeto

```
CC/Trabalho/
├── core-config/          # Configuração da topologia CORE
│   └── topologia.imn
├── docs/                 # Documentação
│   ├── fase1_definicoes.md
│   ├── fase2_protocolos.md
│   ├── fase2_exemplos_codigo.md
│   ├── topologia.md
│   └── ips.txt
├── tests/                # Scripts de teste
│   └── test_connectivity.sh
├── nave-mae/             # Código servidor Nave-Mãe (Fase 3+)
│   └── utils.py
├── rover/                # Código cliente Rover (Fase 3+)
│   └── utils.py
├── ground-control/       # Código Ground Control (Fase 5+)
├── Enunciado.md          # Enunciado do trabalho
├── FASE1_CHECKLIST.md    # Checklist Fase 1
└── README.md             # Este ficheiro
```

---

## 📅 Plano de Trabalho (8 Semanas)

| Fase | Descrição | Duração | Estado |
|------|-----------|---------|--------|
| **1** | Preparação e Ambiente | 1 semana | ✅ Concluída |
| **2** | Design dos Protocolos | 1 semana | 🔜 Próxima |
| **3** | Implementação MissionLink (UDP) | 2 semanas | ⏳ Pendente |
| **4** | Implementação TelemetryStream (TCP) | 1 semana | ⏳ Pendente |
| **5** | API Observação e Ground Control | 1 semana | ⏳ Pendente |
| **6** | Integração e Testes | 1 semana | ⏳ Pendente |
| **7** | Documentação Final | 1 semana | ⏳ Pendente |

---

## 🛰️ Topologia da Rede

```
                        [Satélite-1]
                       /      ║      \
    [Ground-Control] - [Nave-Mãe] - [Satélite-2] - [Rover-2]
                                  \              \
                                   [Rover-1]      [Rover-3]
```

**Elementos:**
- 1 Nave-Mãe (servidor)
- 1 Ground Control (cliente API)
- 3 Satélites (routers em malha)
- 4 Rovers (clientes)

---

## 🚀 Como Executar (Fase 1)

### 1. Abrir o CORE
```bash
sudo core-gui
```

### 2. Carregar a topologia
```
File → Open → core-config/topologia.imn
```

### 3. Iniciar a sessão
```
Clicar no botão "Start" (▶️)
```

### 4. Testar conectividade
Em cada terminal de nó no CORE:
```bash
# Verificar IP
ip addr

# Testar ping
ping -c 5 <IP_destino>

# Verificar rota
traceroute <IP_destino>
```

---

## 🔧 Tecnologias e Ferramentas

- **Emulação de Rede:** CORE (Common Open Research Emulator)
- **Linguagem:** Python 3.x
- **Protocolos:** UDP, TCP, HTTP/WebSocket
- **Bibliotecas:** socket, flask/fastapi, requests

---

## 📚 Documentação

### Documentação por Fases
- **[Fase 1 - Definições](docs/fase1_definicoes.md)** - Missões, telemetria e bateria básica
- **[Fase 2 - Protocolos](docs/fase2_protocolos.md)** - Design ML (UDP) e TS (TCP)
- **[Fase 2 - Exemplos de Código](docs/fase2_exemplos_codigo.md)** - Código base para implementação

### Funcionalidades Opcionais (Fases 5-6)
- **[Funcionalidades Avançadas](docs/funcionalidades_avancadas.md)** - Painéis solares, ciclo dia/noite (opcional)

### Referência
- **[Enunciado Completo](Enunciado.md)** - Especificação oficial do trabalho
- **[Topologia da Rede](docs/topologia.md)** - Diagrama e configuração da rede
- **[Tabela de IPs](docs/ips.txt)** - Endereços IP de todos os nós

### Estado do Projeto
- **[Checklist Fase 1](FASE1_CHECKLIST.md)** - ✅ Concluída
- **[Checklist Fase 2](FASE2_CHECKLIST.md)** - ✅ Concluída

---

## ✅ Fase 1 - Concluída

**Realizações:**
- ✅ Topologia criada e configurada no CORE
- ✅ Links configurados com delay, loss, jitter
- ✅ Estrutura de diretórios criada
- ✅ Documentação inicial preparada
- ✅ Scripts de teste desenvolvidos

**Próximos Passos:**
- Fase 2: Design dos protocolos ML e TS
- Definir formato das mensagens
- Criar diagramas de sequência

---

## 👥 Equipa

- **Elemento 1:** Carlos Miguel Lopes Silva - A106792
- **Elemento 2:** Francisco Luís Veloso Soares - A106882
- **Elemento 3:** Nuno Francisco Rocha Soares - A107366

---

## 📝 Notas

- Duração total: 8 semanas
- Entrega: 13/12/2025
- Plataforma: e-learning UC Comunicações por Computador

---

**Última Atualização:** 29 de Outubro de 2025
