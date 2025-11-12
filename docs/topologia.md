# Documentação da Topologia - Fase 1

**Trabalho Prático 2 - Comunicações por Computador**  
**Grupo:** [Inserir nomes dos 3 elementos]  
**Data:** 21 de Outubro de 2025

---

## 📖 Resumo do Documento

Este documento especifica a **topologia de rede completa** da missão espacial simulada no emulador CORE. Define 4 rovers operacionais, 3 satélites em malha redundante, 1 nave-mãe servidora e 1 estação Ground Control. Inclui configurações detalhadas de latência (30-150ms), perda de pacotes (0.5-5%), largura de banda e cenários de teste para validar comunicação UDP/TCP em ambiente espacial adverso.

**Elementos principais:** 7 hosts (Nave-Mãe, Ground Control, 4 Rovers) + 3 routers (Satélites) com 10 links configurados.

---

## 1. Visão Geral da Topologia

A topologia implementada simula uma missão espacial com comunicação entre uma Nave-Mãe em órbita, satélites intermediários, rovers na superfície e um Ground Control para monitorização.
\n
## 1.1 Topologia proposta (switch + satélites)

A variante adoptada a partir desta revisão usa um **switch central** para simplificar o roteamento e reduzir problemas de múltiplas interfaces na Nave-Mãe. A Nave-Mãe mantém **duas** interfaces/IPs: uma para o Ground Control (ground-facing) e outra ligada ao switch (switch-facing). Os satélites ligam-se ao switch (não directamente à Nave-Mãe). Cada rover mantém no máximo **um** enlace com um único satélite.

Diagrama simplificado:

```
                Ground Control (10.0.5.20)
                        |
                        | (Link direto 30ms, 0.5% loss)
                        |
                Nave-Mãe (10.0.5.21 + 10.0.10.20)
                        |
                        | (Switch conectado a 10.0.10.20)
                        |
                Switch Central (10.0.10.0/24)
                    /   |   |   \
                   /    |   |    \
              Sat-1  Sat-2  Sat-3
           (10.0.10.1) (10.0.10.2) (10.0.10.3)
                |\     /|\ /|     /|
                | \   / | X |   / |  (Malha: Sat↔Sat 50ms, 1% loss)
                |  \ /  |/ \| /   |
                |   X   |   X    |
                |  / \  |\ /|    |
                | /   \ | X |    |
                |/     \|/ \|    |
              R-1    R-2   R-3   R-4
         (10.0.2.20) (10.0.3.20) (10.0.4.20) (10.0.9.20)
```

Observações:
- A Nave-Mãe terá **no máximo 2 IPs**: uma interface voltada para o Ground (10.0.5.21) e outra para a rede switch/satélites (10.0.10.20).
- Os Satélites passam a ligar ao switch central na rede 10.0.10.0/24, evitando que a Nave-Mãe precise de múltiplas interfaces diretas para cada satélite.
- Cada Rover deverá ter **no máximo 1 ligação** a um único satélite (garante 1 IP por rover e evita multihoming nos rovers).
- **Redes separadas por rover:** Rover-1 usa 10.0.2.0/24, Rover-2 usa 10.0.3.0/24, Rover-3 usa 10.0.4.0/24, Rover-4 usa 10.0.9.0/24

Esta topologia reduz a complexidade de routing no CORE e torna a configuração mais robusta e previsível durante os testes.

### Diagrama Visual

```
                              [Switch central]
                               /    |    \
                    [Satélite-1] [Satélite-2] [Satélite-3]
                       |            |             |
                  [Rover-1]    [Rover-2]     [Rover-3]
                       
     Ground-Control -- [Nave-Mãe] -- (switch-facing IP) -- [Switch central]
     (ground-facing IP)
                   
            (║ = ligação entre satélites)
```

---

## 2. Elementos da Topologia

### 2.1 Hosts (Computadores)

| Nome | Tipo | Função | IP Atribuído |
|------|------|--------|--------------|
| **Nave-Mãe** | Host | Servidor ML (UDP), TS (TCP) e API | 10.0.5.21 (ground) + 10.0.10.20 (switch) |
| **Ground-Control** | Host | Cliente da API de Observação | 10.0.5.20 |
| **Rover-1** | Host | Cliente ML e TS | 10.0.2.20 (via Sat-1) |
| **Rover-2** | Host | Cliente ML e TS | 10.0.3.20 (via Sat-2) |
| **Rover-3** | Host | Cliente ML e TS | 10.0.4.20 (via Sat-2) |
| **Rover-4** | Host | Cliente ML e TS | 10.0.9.20 (via Sat-3) |

### 2.2 Routers (Satélites)

| Nome | Tipo | Função | IPs das Interfaces |
|------|------|--------|-------------------|
| **Satélite-1** | Router | Switch + Rover-1 + Malha Sat-2 | 10.0.10.1 (switch), 10.0.2.1 (rover1), 10.0.6.2 (sat2) |
| **Satélite-2** | Router | Switch + Rover-2/3 + Malha Sat-1/3 | 10.0.10.2 (switch), 10.0.3.1 (rover2), 10.0.4.1 (rover3), 10.0.6.1 (sat1), 10.0.8.2 (sat3) |
| **Satélite-3** | Router | Switch + Rover-4 + Malha Sat-2 | 10.0.10.3 (switch), 10.0.9.1 (rover4), 10.0.8.1 (sat2) |

### 2.3 Esquema de Endereçamento Completo

| Rede | Subnet | Descrição | Gateway (.1) | Endpoints (.20 ou outros) |
|------|--------|-----------|--------------|---------------------------|
| **10.0.2.0/24** | Sat-1 ↔ Rover-1 | Comunicação Rover-1 | 10.0.2.1 (Sat-1) | 10.0.2.20 (Rover-1) |
| **10.0.3.0/24** | Sat-2 ↔ Rover-2 | Comunicação Rover-2 | 10.0.3.1 (Sat-2) | 10.0.3.20 (Rover-2) |
| **10.0.4.0/24** | Sat-2 ↔ Rover-3 | Comunicação Rover-3 | 10.0.4.1 (Sat-2) | 10.0.4.20 (Rover-3) |
| **10.0.5.0/24** | Ground ↔ Nave | Link terrestre | 10.0.5.20 (Ground) | 10.0.5.21 (Nave-Mãe) |
| **10.0.6.0/30** | Sat-1 ↔ Sat-2 | Malha satélites P2P | 10.0.6.1 (Sat-2) | 10.0.6.2 (Sat-1) |
| **10.0.8.0/30** | Sat-2 ↔ Sat-3 | Malha satélites P2P | 10.0.8.1 (Sat-3) | 10.0.8.2 (Sat-2) |
| **10.0.9.0/24** | Sat-3 ↔ Rover-4 | Comunicação Rover-4 | 10.0.9.1 (Sat-3) | 10.0.9.20 (Rover-4) |
| **10.0.10.0/24** | Switch Network | Rede central (switch) | 10.0.10.20 (Nave) | 10.0.10.1/2/3 (Satélites) |

**Notas:**
- Redes P2P (Point-to-Point) entre rovers usam /24 para simplicidade
- Malha de satélites usa /30 (apenas 2 hosts: .1 e .2)
- Rede do switch (10.0.10.0/24) conecta Nave-Mãe e todos os 3 satélites
- Cada rover tem rede dedicada para isolamento e facilitar roteamento

---

## 3. Configuração dos Links

### 3.1 Configuração de Links (netem + CORE)

| Link                          | Delay (ms) | Jitter (ms) | Loss (%) | Bandwidth (Mbps) | Descrição                                 |
|-------------------------------|------------|-------------|----------|------------------|-------------------------------------------|
| Ground Control ↔ Nave-Mãe     | 30         | 5           | 0.5      | 100              | Link de gestão terrestre estável          |
| Nave-Mãe ↔ Switch             | 10         | 2           | 0.1      | 1000             | Link interno nave-switch (baixa latência) |
| Switch ↔ Satélite-1           | 150        | 10          | 3        | 50               | Comunicação orbital crítica               |
| Switch ↔ Satélite-2           | 150        | 10          | 3        | 50               | Comunicação orbital crítica               |
| Switch ↔ Satélite-3           | 150        | 10          | 3        | 50               | Comunicação orbital crítica               |
| Satélite-1 ↔ Satélite-2       | 50         | 8           | 1        | 20               | Malha: redundância inter-satélite         |
| Satélite-2 ↔ Satélite-3       | 50         | 8           | 1        | 20               | Malha: redundância inter-satélite         |
| Satélite-1 ↔ Rover-1          | 100        | 15          | 5        | 10               | Comunicação rover (ambiente adverso)      |
| Satélite-2 ↔ Rover-2          | 100        | 15          | 5        | 10               | Comunicação rover (ambiente adverso)      |
| Satélite-2 ↔ Rover-3          | 100        | 15          | 5        | 10               | Comunicação rover (ambiente adverso)      |
| Satélite-3 ↔ Rover-4          | 100        | 15          | 5        | 10               | Comunicação rover (ambiente adverso)      |

**Nota:** 
- Atualmente temos 4 rovers configurados na topologia (Rover-1, Rover-2, Rover-3, Rover-4)
- Satélite-1 conecta apenas Rover-1 (rede 10.0.2.0/24)
- Satélite-2 conecta Rover-2 e Rover-3 (redes 10.0.3.0/24 e 10.0.4.0/24)
- Satélite-3 conecta apenas Rover-4 (rede 10.0.9.0/24)
- Não existe ligação direta Satélite-1 ↔ Satélite-3 (apenas via Satélite-2)

### 3.2 Justificação das Configurações

**Ground-Control ↔ Nave-Mãe (30ms, 0.5%):**
- Ligação terrestre estável e de baixa latência
- Perda mínima de pacotes para garantir boa visualização dos dados

**Nave-Mãe ↔ Satélites (150ms, 3%):**
- Comunicação orbital com latência moderada
- Perda de pacotes simulando interferências espaciais

**Satélite ↔ Satélite (50ms, 1%):**
- Comunicação inter-satélite em órbita similar
- Menor latência que ligações Terra-Órbita
- Redundância para testes de falhas

**Satélites ↔ Rovers (100ms, 5%):**
- Comunicação superfície-órbita mais desafiante
- Maior perda devido a condições atmosféricas e obstáculos
- Testa robustez do protocolo UDP (MissionLink)

---

## 4. Protocolos por Link

| Comunicação | Protocolo | Porta | Camada Transporte |
|-------------|-----------|-------|-------------------|
| Rover → Nave-Mãe (Missões) | MissionLink (ML) | 5000 | UDP |
| Rover → Nave-Mãe (Telemetria) | TelemetryStream (TS) | 6000 | TCP |
| Ground-Control → Nave-Mãe | API Observação | 8000 | HTTP/WebSocket |

---

## 5. Requisitos Cumpridos

✅ **Secção 7.1 - Requisitos Mínimos:**
- [x] Nave-Mãe como servidor
- [x] Pelo menos 2 rovers (temos 4)
- [x] Pelo menos uma rede de satélites (temos 3)
- [x] Nó Ground Control

✅ **Secção 7.2 - Decisões de Design:**
- [x] Topologia detalhada definida
- [x] Configuração de latência, perda e jitter aplicada
- [x] Redundância através de ligação inter-satélites

---

## 6. Cenários de Teste Planejados

### 6.1 Teste de Conectividade Básica
- Ping entre todos os nós
- Traceroute para verificar caminhos

### 6.2 Teste de Latência
- Medir RTT (Round-Trip Time) entre Nave-Mãe e Rovers
- Verificar impacto da latência no protocolo UDP

### 6.3 Teste de Perda de Pacotes
- Avaliar taxa real de perda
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
- Definir formato das mensagens ML e TS
- Criar diagramas de sequência
- Especificar mecanismos de controlo UDP

### Fase 3-5 - Implementação
- Desenvolver servidores e clientes
- Implementar API de Observação
- Criar Ground Control

### Fase 6 - Testes e Integração
- Executar cenários de teste
- Documentar resultados

---

## 8. Notas e Observações

- A topologia é totalmente estática no CORE
- Movimento dos rovers será simulado a nível aplicacional
- IPs podem ser ajustados conforme necessário durante implementação
- Configurações de rede podem ser refinadas após testes iniciais

---

**Última Atualização:** 21 de Outubro de 2025  
**Estado:** Fase 1 Concluída ✅
