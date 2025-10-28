# README - Trabalho Prático 2 - Comunicações por Computador

**Universidade do Minho - Licenciatura em Engenharia Informática**  
**Grupo:** [Inserir nomes dos 3 elementos]  
**Ano Letivo:** 2025/2026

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
│   ├── topologia.md
│   ├── ips.txt
│   └── protocolos.md (Fase 2)
├── tests/                # Scripts de teste
│   └── test_connectivity.sh
├── nave-mae/             # Código servidor Nave-Mãe
├── rover/                # Código cliente Rover
├── ground-control/       # Código cliente Ground Control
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

- [Enunciado Completo](Enunciado.md)
- [Documentação da Topologia](docs/topologia.md)
- [Checklist Fase 1](FASE1_CHECKLIST.md)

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

- **Elemento 1:** [Nome] - [Responsabilidade]
- **Elemento 2:** [Nome] - [Responsabilidade]
- **Elemento 3:** [Nome] - [Responsabilidade]

---

## 📝 Notas

- Duração total: 8 semanas
- Entrega: [Data a definir]
- Plataforma: e-learning UC Comunicações por Computador

---

**Última Atualização:** 21 de Outubro de 2025
