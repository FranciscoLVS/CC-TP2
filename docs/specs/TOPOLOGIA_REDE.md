# Documentação da Topologia - Implementação Final

**Trabalho Prático 2 - Comunicações por Computador**  
**Data Atualização:** 18 de Novembro de 2025  
**Baseado em:** Ficheiro CORE `CC_TP2.imn`

---

## 📖 Resumo do Documento

Este documento especifica a **topologia de rede real** implementada no emulador CORE. Define 4 rovers operacionais, 3 satélites (routers OSPF), 1 nave-mãe servidora, 1 estação Ground Control e 1 switch central. Inclui configurações detalhadas de latência (30ms-150ms), perda de pacotes (BER 0.5%-5%), largura de banda (5-100 Mbps) e jitter (5ms-20ms) para simular ambiente espacial adverso.

**Elementos principais:** 7 hosts + 3 routers + 1 switch = **11 nós** com **11 links** configurados.

**Endereçamento IP:** Redes 10.0.2.0/24 a 10.0.10.0/24 (9 subredes)

---

## 1. Visão Geral da Topologia

A topologia implementada simula uma missão espacial com comunicação entre uma Nave-Mãe em órbita, satélites intermediários (routers OSPF), rovers na superfície e um Ground Control para monitorização. Usa um switch central (n10) para interligar Nave-Mãe e os 3 satélites.

### Diagrama Visual (Implementação Real)

```
    [Ground-Control] ────── [Mother-ship]
      (10.0.5.20)              |  (10.0.5.21 / 10.0.10.20)
                               |
                           [Switch]
                          (n10 - LAN)
                    ___________/|\___________
                   /            |            \
          [Satellite1]    [Satellite2]    [Satelite3]
         (10.0.2.1/         (10.0.3.1/      (10.0.8.1/
          10.0.6.1/          10.0.4.1/       10.0.9.1/
          10.0.10.1)         10.0.6.2/       10.0.10.3)
              |              10.0.8.2/
              |              10.0.10.2)
              |                 / \              |
          [rover1]      [rover2] [rover3]   [rover4]
        (10.0.2.20)   (10.0.3.20)(10.0.4.20) (10.0.9.20)
                               
    + Malha inter-satélites: Sat1 ↔ Sat2 (10.0.6.x), Sat2 ↔ Sat3 (10.0.8.x)
```

---

## 2. Elementos da Topologia

### 2.1 Hosts (PCs)

| Nome CORE | Hostname | Modelo | Função | IP(s) Atribuído(s) | Interface |
|-----------|----------|--------|--------|-------------------|-----------|
| **n6** | Mother-ship | PC | Servidor ML (UDP porta 5000) | 10.0.10.20/24<br>10.0.5.21/24 | eth0 (→ Switch)<br>eth2 (→ Ground) |
| **n7** | Ground-Control | PC | Monitorização (não implementado) | 10.0.5.20/24 | eth0 (→ Mother-ship) |
| **n1** | rover1 | PC | Cliente ML (Rover 1) | 10.0.2.20/24 | eth0 (→ Satellite1) |
| **n2** | rover2 | PC | Cliente ML (Rover 2) | 10.0.3.20/24 | eth0 (→ Satellite2) |
| **n3** | rover3 | PC | Cliente ML (Rover 3) | 10.0.4.20/24 | eth0 (→ Satellite2) |
| **n9** | rover4 | PC | Cliente ML (Rover 4) | 10.0.9.20/24 | eth0 (→ Satelite3) |

**Nota:** Todos os hosts usam serviço `DefaultRoute` para routing.

### 2.2 Routers (Satélites)

| Nome CORE | Hostname | Modelo | IPs das Interfaces | Serviços |
|-----------|----------|--------|-------------------|----------|
| **n4** | Satellite1 | Router | eth1: 10.0.2.1/24 (→ rover1)<br>eth2: 10.0.6.1/24 (→ Sat2)<br>eth3: 10.0.10.1/24 (→ Switch) | zebra, OSPFv2, OSPFv3, IPForward |
| **n5** | Satellite2 | Router | eth1: 10.0.3.1/24 (→ rover2)<br>eth2: 10.0.4.1/24 (→ rover3)<br>eth3: 10.0.6.2/24 (→ Sat1)<br>eth4: 10.0.8.2/24 (→ Sat3)<br>eth5: 10.0.10.2/24 (→ Switch) | zebra, OSPFv2, OSPFv3, IPForward |
| **n8** | Satelite3 | Router | eth1: 10.0.8.1/24 (→ Sat2)<br>eth2: 10.0.9.1/24 (→ rover4)<br>eth3: 10.0.10.3/24 (→ Switch) | zebra, OSPFv2, OSPFv3, IPForward |

**Nota:** Todos os routers executam OSPF (v2 e v3) para routing dinâmico.

### 2.3 Switch Central

| Nome CORE | Hostname | Tipo | Função |
|-----------|----------|------|--------|
| **n10** | Switch | lanswitch | Interliga Mother-ship e os 3 satélites (rede 10.0.10.0/24) |

**Interfaces do switch:** e0 (→ Sat1), e1 (→ Sat2), e2 (→ Sat3), e3 (→ Mother-ship)

---

## 3. Configuração dos Links

### 3.1 Tabela Completa de Links (Implementação Real)

| Link ID | Nós (Origem → Destino) | Delay | BER (Loss) | Jitter | Bandwidth | Rede |
|---------|------------------------|-------|------------|--------|-----------|------|
| **l1** | Switch (n10) ↔ Satellite1 (n4) | 150ms | 3.0% | 20ms | 10 Mbps | 10.0.10.0/24 |
| **l2** | Switch (n10) ↔ Satellite2 (n5) | 150ms | 3.0% | 20ms | 10 Mbps | 10.0.10.0/24 |
| **l3** | Switch (n10) ↔ Satelite3 (n8) | 150ms | 3.0% | 20ms | 10 Mbps | 10.0.10.0/24 |
| **l4** | Switch (n10) ↔ Mother-ship (n6) | 0ms | 0% | 0ms | **Default** | 10.0.10.0/24 |
| **l5** | Satellite1 (n4) ↔ rover1 (n1) | 100ms | 5.0% | 15ms | 5 Mbps | 10.0.2.0/24 |
| **l6** | Satellite2 (n5) ↔ rover2 (n2) | 100ms | 5.0% | 15ms | 5 Mbps | 10.0.3.0/24 |
| **l7** | Satellite2 (n5) ↔ rover3 (n3) | 100ms | 5.0% | 15ms | 5 Mbps | 10.0.4.0/24 |
| **l8** | Ground-Control (n7) ↔ Mother-ship (n6) | 30ms | 0.5% | 5ms | 100 Mbps | 10.0.5.0/24 |
| **l9** | Satellite1 (n4) ↔ Satellite2 (n5) | 50ms | 1.0% | 10ms | 10 Mbps | 10.0.6.0/24 |
| **l10** | Satelite3 (n8) ↔ Satellite2 (n5) | 50ms | 1.0% | 10ms | **100 Mbps** | 10.0.8.0/24 |
| **l11** | rover4 (n9) ↔ Satelite3 (n8) | 100ms | 5.0% | 15ms | 5 Mbps | 10.0.9.0/24 |

**Notas importantes:**
- **BER (Bit Error Rate)** é usado em vez de "packet loss" no CORE
- Link l4 (Switch ↔ Mother-ship) não tem restrições (ligação local)
- Link l10 (Sat3 ↔ Sat2) tem bandwidth de 100 Mbps (10x maior que outros inter-satélites!)

### 3.2 Justificação das Configurações (Implementação Real)

**Ground-Control ↔ Mother-ship (l8: 30ms, 0.5%, 100 Mbps):**
- Ligação terrestre estável e de baixa latência
- Perda mínima de pacotes (BER 0.5%)
- Alta largura de banda para visualização de dados
- **Única ligação direta Ground ↔ Nave (não passa por satélites)**

**Switch ↔ Satélites (l1, l2, l3: 150ms, 3%):**
- Comunicação orbital Switch-central ↔ Satélites
- Latência moderada (150ms) simulando comunicação espacial
- BER 3% (perda de pacotes por interferências)
- Jitter 20ms (variação de latência)
- Bandwidth 10 Mbps (típico de comunicação satélite)

**Switch ↔ Mother-ship (l4: sem restrições):**
- Ligação local no switch (LAN)
- Sem delay, perda ou restrições de bandwidth
- **Mother-ship comunica com satélites através do switch**

**Satélite ↔ Satélite Malha (l9, l10: 50ms, 1%):**
- **l9** (Sat1 ↔ Sat2): 50ms, 1% BER, 10 Mbps - Redundância
- **l10** (Sat2 ↔ Sat3): 50ms, 1% BER, **100 Mbps** - **Link prioritário!**
- Comunicação inter-satélite em órbita similar
- Menor latência que ligações Terra-Órbita
- l10 tem 10x mais bandwidth (possível backbone)

**Satélites ↔ Rovers (l5, l6, l7, l11: 100ms, 5%, 5 Mbps):**
- Comunicação superfície ↔ órbita mais desafiante
- BER 5% (maior perda devido a atmosfera/obstáculos)
- Jitter 15ms (variação de sinal)
- Bandwidth limitado a 5 Mbps
- **Testa robustez do protocolo UDP MissionLink**
- **Distribuição:** Sat1→rover1, Sat2→rover2+rover3, Sat3→rover4

---

## 4. Routing e Protocolos

### 4.1 Routing Dinâmico (OSPF)

**Routers (Satélites) executam:**
- **zebra**: Daemon de routing base
- **OSPFv2**: Open Shortest Path First para IPv4
- **OSPFv3**: OSPF para IPv6
- **IPForward**: Forwarding de pacotes IP ativado

**Hosts (Rovers, Nave, Ground) usam:**
- **DefaultRoute**: Rota padrão estática para o gateway

**Vantagem:** OSPF permite descoberta automática de rotas alternativas se um satélite falhar.

### 4.2 Protocolos Aplicacionais (Implementados)

| Comunicação | Protocolo | Porta | Camada Transporte | Status |
|-------------|-----------|-------|-------------------|--------|
| Rover → Mother-ship (Missões) | MissionLink (ML) | 5000 | UDP | ✅ Implementado (Binário) |
| Rover → Mother-ship (Telemetria) | TelemetryStream (TS) | 6000 | TCP | ❌ Não implementado |
| Ground → Mother-ship | API Observação | 8000 | HTTP | ❌ Não implementado |

---

## 5. Subredes e Endereçamento

### 5.1 Mapeamento de Redes

| Rede | Subrede | Gateway | Hosts | Função |
|------|---------|---------|-------|--------|
| **10.0.2.0/24** | Rover1 ↔ Sat1 | 10.0.2.1 (Sat1) | rover1: .20 | Comunicação rover1 |
| **10.0.3.0/24** | Rover2 ↔ Sat2 | 10.0.3.1 (Sat2) | rover2: .20 | Comunicação rover2 |
| **10.0.4.0/24** | Rover3 ↔ Sat2 | 10.0.4.1 (Sat2) | rover3: .20 | Comunicação rover3 |
| **10.0.5.0/24** | Ground ↔ Mother | - | Ground: .20<br>Mother: .21 | Link direto |
| **10.0.6.0/24** | Sat1 ↔ Sat2 | - | Sat1: .1<br>Sat2: .2 | Malha satélites |
| **10.0.8.0/24** | Sat2 ↔ Sat3 | - | Sat2: .2<br>Sat3: .1 | Malha satélites |
| **10.0.9.0/24** | Rover4 ↔ Sat3 | 10.0.9.1 (Sat3) | rover4: .20 | Comunicação rover4 |
| **10.0.10.0/24** | Switch ↔ All | - | Sat1: .1<br>Sat2: .2<br>Sat3: .3<br>Mother: .20 | Rede central (backbone) |

**Padrão de endereçamento:**
- **Rovers:** Sempre `.20` na sua subrede
- **Satélites:** `.1` ou `.2` conforme ordem de ligação
- **Mother-ship:** `.20` na rede central, `.21` no link com Ground

---

## 6. Requisitos Cumpridos

✅ **Secção 7.1 - Requisitos Mínimos:**
- [x] Nave-Mãe como servidor (Mother-ship n6)
- [x] Pelo menos 2 rovers (**temos 4:** rover1-4)
- [x] Pelo menos uma rede de satélites (**temos 3 routers OSPF**)
- [x] Nó Ground Control (n7)
- [x] Switch central para interligar backbone (n10)

✅ **Secção 7.2 - Decisões de Design:**
- [x] Topologia detalhada definida e implementada
- [x] Configuração de latência (30ms-150ms), perda (BER 0.5%-5%) e jitter (5ms-20ms)
- [x] Redundância através de malha inter-satélites (l9, l10)
- [x] OSPF para routing dinâmico (descoberta automática de rotas)
- [x] 9 subredes distintas (10.0.2.0/24 a 10.0.10.0/24)

---

## 7. Arquitetura de Routing

### Caminhos Típicos (Rover → Mother-ship):

**rover1 → Mother-ship:**
```
rover1 (10.0.2.20) 
  → Satellite1 (10.0.2.1) 
  → Switch (via 10.0.10.1) 
  → Mother-ship (10.0.10.20)
```

**rover2/rover3 → Mother-ship:**
```
rover2/3 (10.0.3.20 / 10.0.4.20)
  → Satellite2 (10.0.3.1 / 10.0.4.1)
  → Switch (via 10.0.10.2)
  → Mother-ship (10.0.10.20)
```

**rover4 → Mother-ship:**
```
rover4 (10.0.9.20)
  → Satelite3 (10.0.9.1)
  → Switch (via 10.0.10.3)
  → Mother-ship (10.0.10.20)
```

### Rotas Alternativas (OSPF):

Se Satellite1 falhar, rover1 pode usar:
```
rover1 → Satellite1 (down!)
  → Alternativa via Satellite2:
     Sat1 (10.0.6.1) → Sat2 (10.0.6.2) → Switch → Mother-ship
```

---

## 8. Comandos Úteis para Validação

### Testar Conectividade (executar nos rovers):
```bash
# Ping para Mother-ship
ping -c 4 10.0.10.20

# Traceroute para ver caminho
traceroute 10.0.10.20

# Ping para Ground-Control (caminho mais longo)
ping -c 4 10.0.5.20
```

### Verificar Rotas OSPF (executar nos satélites):
```bash
# Ver tabela de routing
ip route show

# Ver vizinhos OSPF (requer acesso ao vtysh)
vtysh -c "show ip ospf neighbor"
```

### Medir Latência Real:
```bash
# Medir RTT médio (deve ser ~150ms + 100ms = 250ms)
ping -c 100 10.0.10.20 | tail -1
```
- Testar mecanismos de retransmissão do MissionLink

### 6.4 Teste de Redundância
- Simular falha de um satélite
- Verificar se comunicação continua pelo caminho alternativo

### 6.5 Teste de Múltiplos Rovers
- 4 rovers solicitando missões simultaneamente
- Verificar capacidade da Nave-Mãe de lidar com múltiplas conexões

---

## 7. Próximas Fases

### Fase 2 - Design dos Protocolos
---

## 9. Comparação: Planeado vs Implementado

### Mudanças em relação ao plano inicial:

| Aspecto | Planeado (Fase 1) | Implementado (Final) |
|---------|-------------------|----------------------|
| **Nº Rovers** | 4 | ✅ 4 (correto) |
| **Nº Satélites** | 3 | ✅ 3 (correto) |
| **Switch Central** | Não mencionado | ✅ Adicionado (n10) |
| **IPs Nave-Mãe** | 10.0.0.1 | ❌ **10.0.10.20 + 10.0.5.21** |
| **IPs Ground** | 10.0.0.2 | ❌ **10.0.5.20** |
| **IPs Rovers** | 10.0.2.1-4 | ❌ **10.0.2.20, 10.0.3.20, 10.0.4.20, 10.0.9.20** |
| **Arquitetura** | Direct links | ✅ **Switch-based + OSPF** (melhor!) |
| **Malha Satélites** | Sat1↔Sat2, Sat1↔Sat3, Sat2↔Sat3 | ❌ **Apenas Sat1↔Sat2, Sat2↔Sat3** |
| **Link Sat2↔Sat3** | 10 Mbps | ✅ **100 Mbps** (10x mais rápido!) |

**Conclusão:** A implementação final é **mais robusta** que o plano inicial, com switch central, OSPF dinâmico e link de alta velocidade entre Sat2↔Sat3.

---

## 10. Como Testar na Topologia CORE

### 🚀 Preparação do Ambiente CORE:

1. **Abrir a topologia no CORE:**
   ```bash
   cd /home/francisco0504/uni/5semestre/CC/Trabalho/core-config
   core-gui CC_TP2.imn
   ```

2. **Iniciar a emulação:**
   - Clicar no botão "Start" (▶️) no CORE GUI
   - Aguardar todos os nós ficarem verdes

3. **Verificar IPs atribuídos:**
   - Duplo-clique no nó Mother-ship (n6)
   - Abrir terminal e executar: `ip addr`
   - Confirmar IPs: `10.0.10.20` (eth0) e `10.0.5.21` (eth2)

### 📡 Executar Servidor na Mother-ship:

1. **Copiar código para o nó CORE:**
   - Clicar com botão direito em Mother-ship (n6) → Shell
   - No terminal do nó:
   ```bash
   # Copiar ficheiros do projeto
   # (ajustar caminho conforme necessário)
   ```

2. **Iniciar servidor:**
   ```bash
   python3 ml_Server_binary.py
   ```
   
   Deverás ver:
   ```
   🚀 MISSIONLINK SERVER ATIVO (PROTOCOLO BINÁRIO)
   IP: 0.0.0.0, Porta: 5000
   ```

### 🤖 Executar Clientes nos Rovers:

Para cada rover (n1, n2, n3, n9), abrir shell e executar:

**Rover 1 (n1):**
```bash
python3 ml_Client_binary.py R-001 10.0.10.20 5000 6000
```

**Rover 2 (n2):**
```bash
python3 ml_Client_binary.py R-002 10.0.10.20 5000 6000
```

**Rover 3 (n3):**
```bash
python3 ml_Client_binary.py R-003 10.0.10.20 5000 6000
```

**Rover 4 (n9):**
```bash
python3 ml_Client_binary.py R-004 10.0.10.20 5000 6000
```

> **⚠️ IMPORTANTE:**  
> Usar IP `10.0.10.20` (Mother-ship no CORE), **NÃO** `127.0.0.1`!

### 🔍 Testar Conectividade (Opcional):

Antes de executar o código, verificar routing:

**Ping de rover1 para Mother-ship:**
```bash
# No nó rover1 (n1)
ping -c 4 10.0.10.20
```

**Traceroute para ver caminho:**
```bash
traceroute 10.0.10.20
```

Deverás ver: rover1 → Satellite1 → Switch → Mother-ship

### 📝 Adaptação dos Scripts de Teste:

Para usar os scripts em `tests/` no CORE, edita manualmente antes de executar:

**`launch_4_rovers.sh` (linha 9):**
```bash
NAVE_HOST="10.0.10.20"  # Alterar de 127.0.0.1
```

**`test_multi_rover.sh` (linha 12):**
```bash
NAVE_HOST="10.0.10.20"  # Alterar de 127.0.0.1
```

---

## 11. Pontos Importantes para o Relatório

### ✅ Destaques Técnicos:

1. **Arquitetura switch-based:** Mais escalável que ligações ponto-a-ponto
2. **OSPF dinâmico:** Routing automático com failover
3. **9 subredes distintas:** Segmentação clara de redes
4. **Link prioritário Sat2↔Sat3:** 100 Mbps (possível backbone de dados)
5. **BER configurado:** Simula perda de pacotes realista (0.5%-5%)
6. **Jitter configurado:** Simula variação de latência (5ms-20ms)

### ⚠️ Clarificações Necessárias:

1. **IPs diferentes do planeado:** Mother-ship usa 10.0.10.20 (não 10.0.0.1)
2. **Rovers em subredes diferentes:** Cada rover numa rede própria (não todos em 10.0.2.x)
3. **Malha incompleta:** Não há link direto Sat1↔Sat3 (routing via Sat2)
4. **Ground-Control não implementado:** Só existe na topologia CORE

---

## 11. Ficheiro CORE de Referência

**Localização:** `core-config/CC_TP2.imn`

**Para abrir no CORE:**
```bash
core-gui CC_TP2.imn
```

**Para exportar topologia atualizada:**
1. Abrir no CORE GUI
2. File → Export → Python script (ou outro formato)
3. Screenshot da topologia visual

---

**Última Atualização:** 18 de Novembro de 2025  
**Estado:** Topologia Validada e Documentada ✅  
**Baseado em:** Ficheiro real `CC_TP2.imn` fornecido
