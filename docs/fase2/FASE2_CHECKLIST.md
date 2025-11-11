# ✅ Checklist - Fase 2: Design dos Protocolos

**Trabalho Prático 2 - Comunicações por Computador**  
**Data de Início:** 29 de Outubro de 2025  
**Estado:** 🔄 Em Progresso

---

## 📋 Objetivos da Fase 2

- [ ] **Design completo do protocolo MissionLink (ML)**
- [ ] **Design completo do protocolo TelemetryStream (TS)**
- [ ] **Diagramas de sequência**
- [ ] **Especificação de mensagens**
- [ ] **Mecanismos de fiabilidade UDP**

---

## 🎯 Tarefas

### 1. Protocolo MissionLink (ML) - UDP

- [x] Definir estrutura de mensagens
  - [x] REQUEST_MISSION
  - [x] MISSION_ASSIGNMENT
  - [x] MISSION_UPDATE
  - [x] MISSION_COMPLETE
  - [x] ACK
  - [x] NACK
- [x] Especificar mecanismos de fiabilidade
  - [x] Números de sequência
  - [x] ACKs e NACKs
  - [x] Checksum (SHA256)
  - [x] Timeouts e retransmissões
  - [x] Deteção de duplicados
- [x] Criar diagramas de sequência
  - [x] Atribuição normal
  - [x] Atribuição com perda de pacote
  - [x] Updates periódicos
- [x] Definir parâmetros de configuração
  - [x] Portas
  - [x] Timeouts
  - [x] Número máximo de tentativas

### 2. Protocolo TelemetryStream (TS) - TCP

- [x] Definir estrutura de telemetria
  - [x] Telemetria mínima (obrigatória)
  - [x] Formato JSON
  - [x] Frequência de envio
- [x] Especificar estabelecimento de conexão
- [x] Definir parâmetros
  - [x] Porta TCP
  - [x] Intervalo de envio
  - [x] Timeout de reconexão

### 3. Implementação de Suporte

- [x] Criar `utils.py` (nave-mae)
  - [x] calculate_checksum()
  - [x] verify_checksum()
  - [x] create_message()
  - [x] get_timestamp()
- [x] Criar `utils.py` (rover)
  - [x] calculate_checksum()
  - [x] verify_checksum()
  - [x] create_message()
  - [x] get_timestamp()
- [x] Criar exemplos de código
  - [x] Esqueleto ml_server.py
  - [x] Esqueleto ml_client.py

### 4. Documentação

- [x] Documentar protocolo ML
  - [x] Estrutura de mensagens
  - [x] Mecanismos de fiabilidade
  - [x] Diagramas de sequência
  - [x] Tabela de mensagens
- [x] Documentar protocolo TS
  - [x] Estrutura de telemetria
  - [x] Estabelecimento de conexão
  - [x] Frequências
- [x] Criar pseudocódigo
  - [x] Cliente ML (Rover)
  - [x] Servidor ML (Nave-Mãe)
- [x] Diagramas de estados
  - [x] Estados do Rover
  - [x] Estados da Nave-Mãe

---

## 📊 Progresso Geral

**Fase 2:** 100% ✅

- ✅ Especificação ML (UDP) - 100%
- ✅ Especificação TS (TCP) - 100%
- ✅ Diagramas - 100%
- ✅ Código base - 100%
- ✅ Documentação - 100%

---

## 🎯 Próximos Passos

**Fase 3:** Implementação do MissionLink (UDP)
1. Completar `nave-mae/ml_server.py`
2. Completar `rover/ml_client.py`
3. Testar localmente (localhost)
4. Testar na topologia CORE
5. Validar mecanismos de fiabilidade:
   - Retransmissões funcionam?
   - Duplicados são detetados?
   - Checksum valida corretamente?
   - Timeouts configurados adequadamente?

---

## 📝 Notas

- Design completo da Fase 2 está em `docs/fase2_protocolos.md`
- Exemplos de código em `docs/fase2_exemplos_codigo.md`
- Funções auxiliares implementadas em `nave-mae/utils.py` e `rover/utils.py`
- Pronto para começar implementação na Fase 3

---

**Última Atualização:** 29 de Outubro de 2025
