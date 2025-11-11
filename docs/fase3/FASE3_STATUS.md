# 📊 Fase 3 - Estado Atual da Implementação

**Data:** 4 de Novembro de 2025  
**Objetivo:** Implementar protocolo MissionLink (UDP) com fiabilidade

---

## ✅ O Que Já Tens

### 1. **Documentação Completa** ✅
- `docs/fase2_protocolos.md` - Especificação completa do protocolo ML/TS
- `docs/fase2_exemplos_codigo.md` - Código Python completo pronto a copiar (~658 linhas)
- `INICIO_RAPIDO_FASE3.md` - Guia de arranque rápido

### 2. **Estrutura de Diretórios** ✅
```
CC/Trabalho/
├── nave-mae/
│   ├── ml_Server.py ❌ (vazio)
│   ├── mission_manager.py ❌ (vazio)
│   └── utils.py ✅ (completo - checksum SHA256)
│
├── rover/
│   ├── ml_Client.py ❌ (vazio)
│   ├── rover_sim.py ❌ (vazio)
│   └── utils.py ✅ (completo - checksum SHA256)
│
├── ground-control/
│   └── .gitkeep ❌ (vazio - para Fase 5)
│
└── docs/ ✅ (completo)
```

### 3. **Funções Auxiliares (utils.py)** ✅
- `calculate_checksum()` - SHA256 dos primeiros 8 chars
- `verify_checksum()` - Validação de integridade
- Testado e funcional em ambos os lados (rover + nave-mãe)

### 4. **Design Corrigido** ✅
- **Comportamento IDLE-only:** Rover só pede missão quando status=IDLE
- **Proteção ROVER_BUSY:** NACK só em caso de erro (não fluxo normal)
- **Estado circular:** IDLE → IN_MISSION → COMPLETE → IDLE
- Todos os diagramas e pseudocódigo atualizados

---

## ❌ O Que Falta Implementar

### **Prioridade ALTA - Fase 3 (esta semana)**

#### 1. **Rover - Cliente MissionLink** (`rover/ml_Client.py`)
**Tamanho estimado:** ~200-250 linhas

**Funcionalidades a implementar:**
- [ ] Classe `RoverML` com socket UDP
- [ ] `request_mission()` - Só quando status=IDLE ✅
- [ ] `send_update()` - Progresso periódico
- [ ] `send_mission_complete()` - Conclusão de missão
- [ ] `send_with_retry()` - Retransmissão automática (max 5x)
- [ ] `receive_with_timeout()` - Timeout de 3s
- [ ] `send_ack()` / `send_nack()` - Confirmações
- [ ] Deteção de duplicados (seq_num)
- [ ] Loop principal `run()` com máquina de estados

**Código base:** Disponível em `docs/fase2_exemplos_codigo.md` linhas 40-250

---

#### 2. **Rover - Simulador** (`rover/rover_sim.py`)
**Tamanho estimado:** ~100-150 linhas

**Funcionalidades a implementar:**
- [ ] Classe `RoverSimulator` 
- [ ] Simulação de movimento (GPS fake)
- [ ] Gestão de bateria (100% → 0%, drain por tipo de missão)
- [ ] Execução de missões (CAPTURE_IMAGE, COLLECT_SAMPLE, etc.)
- [ ] Cálculo de progresso (0% → 100%)
- [ ] Estados: IDLE, IN_MISSION, CHARGING, ERROR
- [ ] Integração com `ml_Client.py`

**Código base:** Disponível em `docs/fase2_exemplos_codigo.md` linhas 450-580

---

#### 3. **Nave-Mãe - Servidor MissionLink** (`nave-mae/ml_Server.py`)
**Tamanho estimado:** ~250-300 linhas

**Funcionalidades a implementar:**
- [ ] Classe `MothershipML` com socket UDP bind
- [ ] `listen()` - Loop de escuta UDP
- [ ] `handle_message()` - Router de mensagens por tipo
- [ ] `handle_request_mission()` - Atribuir missão
- [ ] `handle_mission_update()` - Receber progresso
- [ ] `handle_mission_complete()` - Arquivar missão
- [ ] `send_ack()` / `send_nack()` - Confirmações
- [ ] `is_duplicate()` - Deteção de duplicados por rover
- [ ] Proteção ROVER_BUSY (verificar se já tem missão ativa)
- [ ] Tracking de missões ativas: `{rover_id: mission_id}`

**Código base:** Disponível em `docs/fase2_exemplos_codigo.md` linhas 260-430

---

#### 4. **Nave-Mãe - Gestor de Missões** (`nave-mae/mission_manager.py`)
**Tamanho estimado:** ~150-200 linhas

**Funcionalidades a implementar:**
- [ ] Classe `MissionManager`
- [ ] Criar missões automaticamente (tipos: CAPTURE_IMAGE, COLLECT_SAMPLE, MEASURE_RADIATION, PATROL_AREA)
- [ ] Fila de missões disponíveis (`mission_queue`)
- [ ] Atribuir missão a rover (`assign_mission()`)
- [ ] Tracking de missões ativas (`active_missions`)
- [ ] Arquivo de missões completas (`completed_missions`)
- [ ] Gerar coordenadas aleatórias (área de 1000x1000)
- [ ] Calcular duração baseada no tipo

**Código base:** Disponível em `docs/fase2_exemplos_codigo.md` linhas 580-658

---

## 🎯 Plano de Implementação (Ordem Recomendada)

### **Dia 1 (2-3 horas) - Nave-Mãe**
1. ✅ Copiar código de `mission_manager.py` do exemplo
2. ✅ Testar criação de missões
3. ✅ Copiar código de `ml_Server.py` do exemplo
4. ✅ Adaptar para design IDLE-only (handle_request_mission)
5. ✅ Testar localmente (bind 127.0.0.1:5000)

### **Dia 2 (2-3 horas) - Rover Cliente**
6. ✅ Copiar código de `rover_sim.py` do exemplo
7. ✅ Testar simulação de bateria e movimento
8. ✅ Copiar código de `ml_Client.py` do exemplo
9. ✅ Adaptar `run()` para só pedir missão em IDLE
10. ✅ Testar localmente (conectar a 127.0.0.1:5000)

### **Dia 3 (1-2 horas) - Testes Integrados**
11. ✅ Executar Nave-Mãe + 1 Rover
12. ✅ Verificar REQUEST → ASSIGNMENT → UPDATEs → COMPLETE
13. ✅ Testar retransmissão (simular perda de pacote)
14. ✅ Testar checksum inválido (NACK)
15. ✅ Verificar logs de ambos os lados

### **Dia 4 (1-2 horas) - Testes no CORE**
16. ✅ Deploy para topologia CORE (4 rovers)
17. ✅ Verificar routing via satélites
18. ✅ Testar múltiplos rovers simultâneos
19. ✅ Verificar sem colisões de missões

---

## 📋 Checklist de Validação

### **Protocolo MissionLink (UDP)**
- [ ] REQUEST_MISSION funciona (rover → nave-mãe)
- [ ] MISSION_ASSIGNMENT funciona (nave-mãe → rover)
- [ ] ACK recebido e processado
- [ ] MISSION_UPDATE periódico (a cada 120s)
- [ ] MISSION_COMPLETE funciona
- [ ] NACK INVALID_CHECKSUM testado
- [ ] NACK ROVER_BUSY testado (proteção)
- [ ] NACK NO_MISSIONS testado (fila vazia)
- [ ] Retransmissão automática funciona (timeout 3s, max 5x)
- [ ] Deteção de duplicados funciona
- [ ] Checksum SHA256 validado

### **Comportamento Rover (IDLE-only)**
- [ ] Rover IDLE → pede missão ✅
- [ ] Rover IN_MISSION → NÃO pede missão ✅
- [ ] Rover IN_MISSION → envia UPDATEs periódicos
- [ ] Rover COMPLETE → volta para IDLE
- [ ] Rover IDLE → pode pedir nova missão (ciclo)

### **Simulação Rover**
- [ ] Bateria drena durante missão
- [ ] GPS atualiza posição
- [ ] Progresso calculado corretamente (0% → 100%)
- [ ] Diferentes tipos de missão funcionam
- [ ] Estado CHARGING quando bateria baixa

### **Gestão de Missões (Nave-Mãe)**
- [ ] Missões criadas automaticamente
- [ ] Fila gerida corretamente (FIFO)
- [ ] Atribuição sem conflitos (1 rover = 1 missão)
- [ ] Tracking de missões ativas
- [ ] Arquivo de missões completas

---

## 🔧 Comandos Úteis

### **Testar Localmente**
```bash
# Terminal 1 - Nave-Mãe
cd /home/francisco0504/uni/5semestre/CC/Trabalho/nave-mae
python3 ml_Server.py

# Terminal 2 - Rover
cd /home/francisco0504/uni/5semestre/CC/Trabalho/rover
python3 ml_Client.py R-001 127.0.0.1
```

### **Verificar Código Exemplo**
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/docs
cat fase2_exemplos_codigo.md | grep -A 50 "class RoverML"
```

### **Git Status**
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho
git status
git diff
```

---

## 📚 Documentação de Referência

### **Para Implementação:**
1. `docs/fase2_exemplos_codigo.md` - **CÓDIGO COMPLETO** pronto a copiar
2. `docs/fase2_protocolos.md` - Especificação técnica
3. `INICIO_RAPIDO_FASE3.md` - Guia passo-a-passo

### **Para Debugging:**
1. `docs/CONTROLO_ERROS_UDP.md` - Mecanismos de fiabilidade
2. `docs/topologia.md` - IPs e portas

---

## ⚠️ Pontos Críticos de Atenção

### **1. Comportamento IDLE-only (CRÍTICO)**
```python
# ✅ CORRETO
def run(self):
    if self.status == "IDLE":
        self.request_mission()  # ✅ OK
    elif self.status == "IN_MISSION":
        # ❌ NÃO pedir missão aqui!
        self.execute_mission()
```

### **2. Proteção ROVER_BUSY (Nave-Mãe)**
```python
# ✅ CORRETO
def handle_request_mission(self, message, addr):
    rover_id = message["rover_id"]
    
    if rover_id in self.active_missions:
        # ⚠️ ERRO - Rover pediu mas já tem missão
        print(f"⚠️ {rover_id} já tem missão ativa!")
        self.send_nack(message["seq_num"], "ROVER_BUSY", addr)
        return  # ✅ Rejeitar pedido
```

### **3. Retransmissão com Timeout**
```python
# ✅ CORRETO
def send_with_retry(self, message):
    for attempt in range(5):  # Max 5 tentativas
        self.send_message(message)
        
        # Aguardar ACK com timeout
        ack = self.receive_with_timeout(3.0)  # 3s
        
        if ack and ack["type"] == "ACK":
            return True  # ✅ Sucesso
        
        print(f"Tentativa {attempt+1}/5 falhou, retransmitir...")
    
    return False  # ❌ Falhou após 5 tentativas
```

### **4. Checksum em Todas as Mensagens**
```python
# ✅ SEMPRE adicionar checksum antes de enviar
message = {"type": "REQUEST_MISSION", ...}
message["checksum"] = calculate_checksum(message)  # ✅
self.send_message(message)

# ✅ SEMPRE verificar checksum ao receber
if verify_checksum(received):  # ✅
    # Processar mensagem
else:
    # Enviar NACK
    self.send_nack(seq_num, "INVALID_CHECKSUM", addr)
```

---

## 🚀 Próximos Passos IMEDIATOS

### **Agora (próximos 30 min):**
1. Abrir `docs/fase2_exemplos_codigo.md`
2. Copiar código de `mission_manager.py` (linhas 580-658)
3. Colar em `nave-mae/mission_manager.py`
4. Testar: `python3 nave-mae/mission_manager.py`

### **Depois (1-2 horas):**
5. Copiar código de `ml_Server.py` (linhas 260-430)
6. Adaptar `handle_request_mission()` para IDLE-only
7. Testar servidor: `python3 nave-mae/ml_Server.py`

### **Amanhã:**
8. Copiar código de `rover_sim.py` + `ml_Client.py`
9. Testar localmente (127.0.0.1)
10. Ajustar conforme necessário

---

## 📊 Progresso Estimado

```
Fase 3 - MissionLink (UDP)
├─ [█████████░] 90% Design (completo e corrigido)
├─ [██░░░░░░░░] 20% Código (só utils.py)
├─ [░░░░░░░░░░]  0% Testes locais
└─ [░░░░░░░░░░]  0% Testes CORE

Total: ~27% completo
```

**Tempo estimado para concluir Fase 3:** 6-8 horas (2-3 dias)

---

**Última Atualização:** 4 de Novembro de 2025
