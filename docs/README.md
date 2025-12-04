# 📚 Documentação - Sistema Mars Rover

**Trabalho Prático 2 - Comunicações por Computador**  
**Data:** Dezembro 2025

---

## 📖 Estrutura da Documentação

Esta documentação está organizada em 4 categorias principais:

### 📋 [specs/](specs/) - Especificações Técnicas
Documentação técnica detalhada dos protocolos e arquitetura do sistema.

- **[PROTOCOLO_BINARIO_COMPLETO.md](specs/PROTOCOLO_BINARIO_COMPLETO.md)** (11KB)  
  Especificação completa do protocolo binário: estrutura de pacotes, tipos de mensagens, encoding/decoding, checksum CRC32.

- **[TOPOLOGIA_REDE.md](specs/TOPOLOGIA_REDE.md)** (16KB)  
  Arquitetura de rede: componentes, portas, fluxos de dados, diagrama da topologia.

- **[DESIGN_PROTOCOLOS.md](specs/DESIGN_PROTOCOLOS.md)** (26KB)  
  Design detalhado dos protocolos MissionLink (UDP) e TelemetryStream (TCP).

### 🎯 [guides/](guides/) - Guias de Uso
Guias práticos para usar, testar e integrar o sistema.

- **[GUIA_COMANDOS.md](guides/GUIA_COMANDOS.md)** (12KB)  
  Comandos completos para executar todos os componentes do sistema (Fases 1-5).

- **[GUIA_TESTES.md](guides/GUIA_TESTES.md)** (6.5KB)  
  Guia de testes: cenários, validação, troubleshooting.

- **[FASE6_GUIA_RAPIDO.md](guides/FASE6_GUIA_RAPIDO.md)** (6.9KB)  
  Setup e execução rápida da Fase 6 (integração com CORE).

### 🏗️ [design/](design/) - Decisões de Design
Documentação sobre escolhas técnicas e mudanças importantes.

- **[MUDANCA_HTTP_JSON.md](design/MUDANCA_HTTP_JSON.md)** (5.4KB)  
  Mudança de última hora: API Observation de TCP/Binário para HTTP/JSON (Fase 5).

### 📦 [archive/](archive/) - Arquivo Histórico
Documentação de fases antigas e ficheiros redundantes (mantidos para referência histórica).

---

## 🚀 Quick Start

### 1. Entender o Sistema
1. Leia **[TOPOLOGIA_REDE.md](specs/TOPOLOGIA_REDE.md)** para compreender a arquitetura
2. Consulte **[PROTOCOLO_BINARIO_COMPLETO.md](specs/PROTOCOLO_BINARIO_COMPLETO.md)** para detalhes técnicos

### 2. Executar o Sistema
1. Siga **[GUIA_COMANDOS.md](guides/GUIA_COMANDOS.md)** para iniciar componentes
2. Use **[GUIA_TESTES.md](guides/GUIA_TESTES.md)** para validar funcionamento

### 3. API HTTP (Fase 5)
Consulte **[FASE5_API_OBSERVACAO.md](FASE5_API_OBSERVACAO.md)** para:
- Endpoints REST
- Estrutura JSON
- Exemplos de requisições

---

## 🛠️ Componentes do Sistema

### Nave-Mãe (Mothership)
- **MissionLink Server** (UDP) - Porta 5000
- **TelemetryStream Server** (TCP) - Porta 6000
- **API Observation Server** (HTTP) - Porta 8080

### Rover
- **MissionLink Client** (UDP) - Conecta à porta 5000
- **TelemetryStream Client** (TCP) - Conecta à porta 6000
- **Rover Simulator** - Simula movimento e missões

### Ground Control
- **Ground Control Client** (HTTP) - Consulta API na porta 8080

---

## 📡 Protocolos Implementados

### MissionLink (ML) - UDP Binário
- Request Mission
- Mission Assignment
- Mission Update
- Mission Complete
- ACK/NACK

### TelemetryStream (TS) - TCP Binário
- Telemetria periódica (2s)
- Battery, Position, Status
- Informação de missão atual

### API Observation - HTTP REST/JSON
- `GET /status` - Estado geral
- `GET /rovers` - Lista de rovers
- `GET /telemetry/<id>` - Telemetria atual
- `GET /missions` - Missões (fila, ativas, completas)

---

## 🔧 Tecnologias

- **Linguagem:** Python 3
- **Protocolos:** UDP, TCP, HTTP
- **Encoding:** Binário (struct) com CRC32 + JSON (HTTP)
- **Servidor HTTP:** Built-in http.server
- **Controle de Concorrência:** threading

---

## 📝 Histórico de Versões

| Fase | Descrição | Protocolo | Status |
|------|-----------|-----------|--------|
| Fase 1 | Definições e Ambiente | - | ✅ Completa |
| Fase 2 | MissionLink (ML) | UDP Texto | ✅ Completa |
| Fase 3 | MissionLink (ML) | UDP Binário | ✅ Completa |
| Fase 4 | TelemetryStream (TS) | TCP Binário | ✅ Completa |
| Fase 5 | API Observation | HTTP REST/JSON | ✅ Completa |
| Fase 6 | Integração CORE | - | ✅ Completa |

---

## 📞 Informações Adicionais

Para detalhes sobre implementação, consulte os ficheiros de código-fonte:
- `common/` - Módulo do protocolo binário
- `rover/` - Implementação do Rover
- `nave-mae/` - Implementação da Nave-Mãe
- `ground-control/` - Cliente HTTP

Para questões sobre refactoring recente, consulte:
- `REFACTORING_FASE2_COMPLETO.md` (raiz do projeto)

---

**Última atualização:** 1 de Dezembro de 2025  
**Projeto:** CC TP2 - Mars Rover System
