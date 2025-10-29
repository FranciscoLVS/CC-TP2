# 📊 Resumo do Estado Atual do Projeto

**Trabalho Prático 2 - Comunicações por Computador**  
**Atualizado:** 29 de Outubro de 2025

---

## ✅ Fases Concluídas

### **Fase 1: Preparação e Ambiente** ✅ 100%
- ✅ Topologia criada e testada no CORE (`core-config/CC_TP2.imn`)
- ✅ 4 tipos de missões definidos (CAPTURE_IMAGE, COLLECT_SAMPLE, SCIENTIFIC_ANALYSIS, PATROL)
- ✅ Telemetria mínima especificada (rover_id, timestamp, position, status)
- ✅ **Telemetria com bateria** (campo `battery` 0-100%, estados, consumo básico)
- ✅ Documentação completa em `docs/fase1_definicoes.md`
- ✅ Scripts de teste criados

### **Fase 2: Design dos Protocolos** ✅ 100%
- ✅ Protocolo MissionLink (ML) sobre UDP especificado
- ✅ Protocolo TelemetryStream (TS) sobre TCP especificado
- ✅ Mensagens definidas (REQUEST_MISSION, MISSION_ASSIGNMENT, etc.)
- ✅ Mecanismos de fiabilidade UDP (seq_num, ACK, checksum, timeout, duplicados)
- ✅ Diagramas de sequência criados
- ✅ Diagramas de estados (Rover e Nave-Mãe)
- ✅ Funções auxiliares implementadas (`utils.py`)
- ✅ Esqueletos de código preparados
- ✅ Documentação completa em `docs/fase2_protocolos.md` e `docs/fase2_exemplos_codigo.md`

---

## 📂 Ficheiros do Projeto

### **Documentação**
```
docs/
├── fase1_definicoes.md          ← Missões, telemetria e bateria básica
├── fase2_protocolos.md          ← Design ML/TS, diagramas, mecanismos
├── fase2_exemplos_codigo.md     ← Código base completo
├── funcionalidades_avancadas.md ← Painéis solares (opcional, Fases 5-6)
├── topologia.md                 ← Diagrama da rede
└── ips.txt                      ← Tabela de IPs
```

### **Código Base**
```
nave-mae/
└── utils.py                     ← Funções auxiliares (checksum, etc)

rover/
└── utils.py                     ← Funções auxiliares (checksum, etc)
```

### **Configuração**
```
core-config/
└── CC_TP2.imn                   ← Topologia CORE testada

tests/
└── test_connectivity.sh         ← Script de testes de rede
```

### **Acompanhamento**
```
FASE1_CHECKLIST.md               ← Estado Fase 1 ✅
FASE2_CHECKLIST.md               ← Estado Fase 2 ✅
README.md                        ← Visão geral
Enunciado.md                     ← Especificação oficial
```

---

## 🎯 Próxima Fase: Implementação MissionLink

**Fase 3: Implementação do protocolo MissionLink (UDP)**

### O que vais fazer:

1. **Implementar `nave-mae/ml_server.py`**
   - Servidor UDP para receber mensagens dos rovers
   - Gestão de fila de missões
   - Atribuição de missões a rovers
   - Tracking de progresso
   - ACKs e NACKs

2. **Implementar `rover/ml_client.py`**
   - Cliente UDP para comunicar com Nave-Mãe
   - Solicitar missões
   - Enviar updates de progresso
   - Reportar conclusão
   - Retransmissões automáticas

3. **Testar**
   - Teste local (localhost)
   - Teste na topologia CORE
   - Validar mecanismos de fiabilidade

### Recursos disponíveis:

- ✅ `docs/fase2_exemplos_codigo.md` - Código completo pronto a copiar
- ✅ `utils.py` - Funções auxiliares já implementadas
- ✅ `docs/fase2_protocolos.md` - Especificação detalhada

---

## 📋 Comandos Úteis

### Testar funções auxiliares:
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/nave-mae
python3 utils.py
```

```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/rover
python3 utils.py
```

### Ver documentação:
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/docs
cat fase2_exemplos_codigo.md  # Código completo
cat fase2_protocolos.md        # Especificação
```

---

## 🎓 O que já sabes

### Estrutura das mensagens ML:
- REQUEST_MISSION
- MISSION_ASSIGNMENT
- MISSION_UPDATE
- MISSION_COMPLETE
- ACK / NACK

### Mecanismos de fiabilidade:
- Números de sequência (`seq_num`)
- ACKs confirmam receção
- Checksum SHA256 (8 chars)
- Timeouts (3s padrão)
- Máximo 5 retransmissões
- Deteção de duplicados

### Fluxo básico:
```
1. Rover → REQUEST_MISSION → Nave-Mãe
2. Nave-Mãe → MISSION_ASSIGNMENT → Rover
3. Rover → ACK → Nave-Mãe
4. [Loop] Rover → MISSION_UPDATE → Nave-Mãe
5. [Loop] Nave-Mãe → ACK → Rover
6. Rover → MISSION_COMPLETE → Nave-Mãe
7. Nave-Mãe → ACK → Rover
```

---

## 🚀 Começar Fase 3

**Passo 1:** Ler `docs/fase2_exemplos_codigo.md`

**Passo 2:** Copiar código base:
- `ml_server.py` para `nave-mae/`
- `ml_client.py` para `rover/`

**Passo 3:** Testar localmente

**Passo 4:** Testar no CORE

---

**Estado:** Pronto para Fase 3! 🚀
