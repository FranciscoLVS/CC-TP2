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

### Diagrama Visual

```
                        [Satélite-1]
                       /      ║      \
    [Ground-Control] - [Nave-Mãe] - [Satélite-2] - [Rover-2]
                       |          \              \
                  [Satélite-3]     [Rover-1]      [Rover-3]
                       |
                   [Rover-4]
                   
            (║ = ligação entre satélites)
```

---

## 2. Elementos da Topologia

### 2.1 Hosts (Computadores)

| Nome | Tipo | Função | IP Atribuído |
|------|------|--------|--------------|
| **Nave-Mãe** | Host | Servidor ML (UDP), TS (TCP) e API | 10.0.0.1 |
| **Ground-Control** | Host | Cliente da API de Observação | 10.0.0.2 |
| **Rover-1** | Host | Cliente ML e TS | 10.0.2.1 |
| **Rover-2** | Host | Cliente ML e TS | 10.0.2.2 |
| **Rover-3** | Host | Cliente ML e TS | 10.0.2.3 |
| **Rover-4** | Host | Cliente ML e TS | 10.0.2.4 |

### 2.2 Routers (Satélites)

| Nome | Tipo | Função | IPs das Interfaces |
|------|------|--------|-------------------|
| **Satélite-1** | Router | Encaminhamento Nave-Mãe ↔ Rovers | 10.0.1.1, 10.0.3.1 |
| **Satélite-2** | Router | Encaminhamento Nave-Mãe ↔ Rovers | 10.0.1.2, 10.0.4.1 |
| **Satélite-3** | Router | Encaminhamento via malha satélites | 10.0.5.1, 10.0.6.1 |

---

## 3. Configuração dos Links

### 3.1 Tabela de Configurações

| Link (Origem → Destino) | Delay | Loss | Jitter | Bandwidth |
|-------------------------|-------|------|--------|-----------|
| Ground-Control ↔ Nave-Mãe | 30ms | 0.5% | 5ms | 100 Mbps |
| Nave-Mãe ↔ Satélite-1 | 150ms | 3% | 20ms | 10 Mbps |
| Nave-Mãe ↔ Satélite-2 | 150ms | 3% | 20ms | 10 Mbps |
| Satélite-1 ↔ Satélite-2 | 50ms | 1% | 10ms | 10 Mbps |
| Satélite-1 ↔ Satélite-3 | 50ms | 1% | 10ms | 10 Mbps |
| Satélite-2 ↔ Satélite-3 | 50ms | 1% | 10ms | 10 Mbps |
| Satélite-1 ↔ Rover-1 | 100ms | 5% | 15ms | 5 Mbps |
| Satélite-2 ↔ Rover-2 | 100ms | 5% | 15ms | 5 Mbps |
| Satélite-2 ↔ Rover-3 | 100ms | 5% | 15ms | 5 Mbps |
| Satélite-3 ↔ Rover-4 | 100ms | 5% | 15ms | 5 Mbps |

**Nota:** Atualmente temos 4 rovers configurados na topologia (Rover-1, Rover-2, Rover-3, Rover-4).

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
