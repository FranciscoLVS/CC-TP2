# Análise de Consistência de IPs na Topologia

**Data:** 11 de Novembro de 2025  
**Projeto:** CC-TP2 - Trabalho Prático 2  
**Objetivo:** Verificar consistência entre IPs implementados no CORE e documentação

---

## 📊 Tabela Comparativa: IPs Implementados vs Documentação Atual

### **NOVOS IPS IMPLEMENTADOS (CORE):**

| Nó | Interface/Ligação | IP Implementado | Status |
|----|-------------------|-----------------|--------|
| **Ground Control** | eth0 (ligação Nave-Mãe) | `10.0.5.20/24` | ✅ |
| **Nave-Mãe (Mother Ship)** | eth0 (ligação Ground Control) | `10.0.5.21/24` | ✅ |
| **Nave-Mãe (Mother Ship)** | eth1 (ligação Switch) | `10.0.10.20/24` | ✅ |
| **Satélite-1** | eth4 (ligação Switch) | `10.0.10.1/24` | ✅ |
| **Satélite-1** | eth1 (ligação Satélite-2) | `10.0.6.2/30` | ✅ |
| **Satélite-1** | eth3 (ligação Rover-1) | `10.0.2.1/24` | ✅ |
| **Satélite-2** | eth0 (ligação Satélite-1) | `10.0.6.1/30` | ✅ |
| **Satélite-2** | eth5 (ligação Switch) | `10.0.10.2/24` | ✅ |
| **Satélite-2** | eth1 (ligação Satélite-3) | `10.0.8.2/30` | ✅ |
| **Satélite-2** | eth2 (ligação Rover-2) | `10.0.3.1/24` | ✅ |
| **Satélite-2** | eth3 (ligação Rover-3) | `10.0.4.1/24` | ✅ |
| **Satélite-3** | eth0 (ligação Satélite-2) | `10.0.8.1/30` | ✅ |
| **Satélite-3** | eth2 (ligação Switch) | `10.0.10.3/24` | ✅ |
| **Satélite-3** | eth1 (ligação Rover-4) | `10.0.9.1/24` | ✅ |
| **Rover-1** | eth0 (ligação Satélite-1) | `10.0.2.20/24` | ✅ |
| **Rover-2** | eth0 (ligação Satélite-2) | `10.0.3.20/24` | ✅ |
| **Rover-3** | eth0 (ligação Satélite-2) | `10.0.4.20/24` | ✅ |
| **Rover-4** | eth0 (ligação Satélite-3) | `10.0.9.20/24` | ✅ |

---

## 🔍 INCONSISTÊNCIAS ENCONTRADAS

### **1. Ficheiro: `docs/topologia.md`**

#### **Secção 2.1 - Tabela de Hosts:**

**ATUAL (ERRADO):**
```markdown
| **Nave-Mãe** | Host | Servidor ML (UDP), TS (TCP) e API | 10.0.0.1 (ground) + 10.0.1.1 (switch) |
| **Ground-Control** | Host | Cliente da API de Observação | 10.0.0.2 |
| **Rover-1** | Host | Cliente ML e TS | 10.0.2.11 (via Sat-1) |
| **Rover-2** | Host | Cliente ML e TS | 10.0.2.12 (via Sat-2) |
| **Rover-3** | Host | Cliente ML e TS | 10.0.2.13 (via Sat-3) |
| **Rover-4** | Host | Cliente ML e TS | 10.0.2.14 (via Sat-1) |
```

**DEVE SER (CORRETO):**
```markdown
| **Nave-Mãe** | Host | Servidor ML (UDP), TS (TCP) e API | 10.0.5.21 (ground) + 10.0.10.20 (switch) |
| **Ground-Control** | Host | Cliente da API de Observação | 10.0.5.20 |
| **Rover-1** | Host | Cliente ML e TS | 10.0.2.20 (via Sat-1) |
| **Rover-2** | Host | Cliente ML e TS | 10.0.3.20 (via Sat-2) |
| **Rover-3** | Host | Cliente ML e TS | 10.0.4.20 (via Sat-2) |
| **Rover-4** | Host | Cliente ML e TS | 10.0.9.20 (via Sat-3) |
```

#### **Secção 2.2 - Tabela de Satélites:**

**ATUAL (ERRADO):**
```markdown
| **Satélite-1** | Router | Encaminhamento Switch ↔ Rover-1/4 + malha | 10.0.1.11, 10.0.2.11, 10.0.2.14, 10.0.4.x, 10.0.5.x |
| **Satélite-2** | Router | Encaminhamento Switch ↔ Rover-2 + malha | 10.0.1.12, 10.0.2.12, 10.0.4.x, 10.0.6.x |
| **Satélite-3** | Router | Encaminhamento Switch ↔ Rover-3 + malha | 10.0.1.13, 10.0.2.13, 10.0.5.x, 10.0.6.x |
```

**DEVE SER (CORRETO):**
```markdown
| **Satélite-1** | Router | Switch + Rover-1 + Malha Sat-2 | 10.0.10.1 (switch), 10.0.2.1 (rover1), 10.0.6.2 (sat2) |
| **Satélite-2** | Router | Switch + Rover-2/3 + Malha Sat-1/3 | 10.0.10.2 (switch), 10.0.3.1 (rover2), 10.0.4.1 (rover3), 10.0.6.1 (sat1), 10.0.8.2 (sat3) |
| **Satélite-3** | Router | Switch + Rover-4 + Malha Sat-2 | 10.0.10.3 (switch), 10.0.9.1 (rover4), 10.0.8.1 (sat2) |
```

#### **Diagrama ASCII (linhas 20-55):**

**ATUAL:** Mostra IPs antigos `10.0.0.x` e `10.0.1.x` para Ground/Nave  
**DEVE SER:** Atualizar para `10.0.5.20/21` e `10.0.10.20`

---

### **2. Ficheiro: `tests/test_connectivity.sh`**

**ATUAL (ERRADO):**
```bash
NAVE_MAE="10.0.5.20"         # ❌ ERRADO - deveria ser 10.0.5.21
GROUND_CONTROL="10.0.5.20"   # ✅ CORRETO
SAT1="10.0.1.11"             # ❌ ERRADO - deveria ser 10.0.10.1
SAT2="10.0.1.12"             # ❌ ERRADO - deveria ser 10.0.10.2
SAT3="10.0.1.13"             # ❌ ERRADO - deveria ser 10.0.10.3
ROVER1="10.0.2.11"           # ❌ ERRADO - deveria ser 10.0.2.20
ROVER2="10.0.2.12"           # ❌ ERRADO - deveria ser 10.0.3.20
ROVER3="10.0.2.13"           # ❌ ERRADO - deveria ser 10.0.4.20
ROVER4="10.0.2.14"           # ❌ ERRADO - deveria ser 10.0.9.20
```

**DEVE SER (CORRETO):**
```bash
NAVE_MAE="10.0.5.21"         # Interface para Ground Control
GROUND_CONTROL="10.0.5.20"   # Interface para Nave-Mãe
SAT1="10.0.10.1"             # Interface para Switch
SAT2="10.0.10.2"             # Interface para Switch
SAT3="10.0.10.3"             # Interface para Switch
ROVER1="10.0.2.20"           # Interface para Satélite-1
ROVER2="10.0.3.20"           # Interface para Satélite-2
ROVER3="10.0.4.20"           # Interface para Satélite-2
ROVER4="10.0.9.20"           # Interface para Satélite-3
```

---

### **3. Ficheiro: `core-config/CC_TP2.imn`**

**STATUS:** ⚠️ PRECISA VERIFICAÇÃO DETALHADA

Os IPs atuais no ficheiro parecem estar na estrutura antiga. Precisam ser atualizados para:

#### **Rovers (atualmente incorretos):**
- Rover-1: `10.0.2.11` → **DEVE SER:** `10.0.2.20`
- Rover-2: `10.0.2.12` → **DEVE SER:** `10.0.3.20`
- Rover-3: `10.0.2.13` → **DEVE SER:** `10.0.4.20`
- Rover-4: `10.0.2.14` → **DEVE SER:** `10.0.9.20`

#### **Nave-Mãe (atualmente incorretos):**
- Interface eth0: `10.0.0.1` → **DEVE SER:** `10.0.5.21`
- Interface eth1: `10.0.1.1` → **DEVE SER:** `10.0.10.20`

#### **Ground Control (atualmente incorreto):**
- Interface eth0: `10.0.0.2` → **DEVE SER:** `10.0.5.20`

#### **Satélites (precisam atualização completa):**
- Satélite-1 interfaces: Múltiplos IPs precisam correção
- Satélite-2 interfaces: Múltiplos IPs precisam correção
- Satélite-3 interfaces: Múltiplos IPs precisam correção

---

## 📋 Esquema de Endereçamento (NOVO - IMPLEMENTADO)

### **Redes Point-to-Point (P2P):**

| Rede | Subnet | Gateway (.1) | Peer (.2 ou .20) | Uso |
|------|--------|--------------|------------------|-----|
| **10.0.2.0/24** | Sat-1 ↔ Rover-1 | 10.0.2.1 (Sat-1) | 10.0.2.20 (Rover-1) | Comunicação rover |
| **10.0.3.0/24** | Sat-2 ↔ Rover-2 | 10.0.3.1 (Sat-2) | 10.0.3.20 (Rover-2) | Comunicação rover |
| **10.0.4.0/24** | Sat-2 ↔ Rover-3 | 10.0.4.1 (Sat-2) | 10.0.4.20 (Rover-3) | Comunicação rover |
| **10.0.5.0/24** | Ground ↔ Nave | 10.0.5.20 (Ground) | 10.0.5.21 (Nave) | Link terrestre |
| **10.0.6.0/30** | Sat-1 ↔ Sat-2 | 10.0.6.1 (Sat-2) | 10.0.6.2 (Sat-1) | Malha satélites |
| **10.0.8.0/30** | Sat-2 ↔ Sat-3 | 10.0.8.1 (Sat-3) | 10.0.8.2 (Sat-2) | Malha satélites |
| **10.0.9.0/24** | Sat-3 ↔ Rover-4 | 10.0.9.1 (Sat-3) | 10.0.9.20 (Rover-4) | Comunicação rover |
| **10.0.10.0/24** | Switch Network | 10.0.10.1 (Sat-1), 10.0.10.2 (Sat-2), 10.0.10.3 (Sat-3), 10.0.10.20 (Nave) | - | Rede central |

---

## 🎯 Plano de Correção

### **Prioridade 1 (CRÍTICO):**
1. ✅ `tests/test_connectivity.sh` - Corrigir todos os IPs das variáveis
2. ✅ `docs/topologia.md` - Atualizar Tabela 2.1 (Hosts)
3. ✅ `docs/topologia.md` - Atualizar Tabela 2.2 (Satélites)
4. ✅ `docs/topologia.md` - Atualizar diagrama ASCII

### **Prioridade 2 (IMPORTANTE):**
5. ⚠️ `core-config/CC_TP2.imn` - Verificar e corrigir IPs de todos os nós
6. ✅ Criar nova tabela de esquema de endereçamento completo

### **Prioridade 3 (DOCUMENTAÇÃO):**
7. ✅ Documentar mudanças no CORRECOES_TOPOLOGIA.md
8. ✅ Adicionar tabela de roteamento esperada para cada satélite

---

## ✅ Validação Final

### **Checklist de Consistência:**
- [ ] Ground Control tem IP `10.0.5.20` em todos os ficheiros
- [ ] Nave-Mãe tem IPs `10.0.5.21` + `10.0.10.20` documentados
- [ ] Rover-1 usa `10.0.2.20` (não `.11`)
- [ ] Rover-2 usa `10.0.3.20` (não `.12`)
- [ ] Rover-3 usa `10.0.4.20` (não `.13`)
- [ ] Rover-4 usa `10.0.9.20` (não `.14`)
- [ ] Satélites usam `10.0.10.x` para conexão ao switch (não `10.0.1.x`)
- [ ] Malha satélites usa redes /30 (`10.0.6.0/30`, `10.0.8.0/30`)
- [ ] test_connectivity.sh tem IPs corretos para testes
- [ ] Diagrama ASCII reflete topologia real

---

## 🚨 RESUMO DE AÇÕES NECESSÁRIAS

**FICHEIROS A CORRIGIR:**
1. ✅ `/docs/topologia.md` - 4 secções (diagrama, Tabela 2.1, Tabela 2.2, links)
2. ✅ `/tests/test_connectivity.sh` - 9 variáveis de IP
3. ⚠️ `/core-config/CC_TP2.imn` - Múltiplos nós (todos os IPs)

**TOTAL DE IPS PARA VERIFICAR/CORRIGIR:** ~30 ocorrências

---

**Próximo Passo:** Aplicar correções ficheiro por ficheiro, começando por `test_connectivity.sh` (mais simples) e depois `topologia.md` (mais complexo).
