# ✅ CHECKLIST PRÉ-TESTE - CORE Deployment

**Data:** 4 dezembro 2025  
**Versão:** Pós-correção portas TS

---

## 🎯 ESTADO ATUAL DO SISTEMA

### ✅ Correções Aplicadas (Última Sessão)

- [x] **Porta TS padronizada:** 5001 → **6000** (em todo o código)
- [x] **Mensagens de bind corrigidas:** UDP/TCP identificados corretamente
- [x] **Logs de IPs formatados:** `10.0.2.20:54332` (formato correto)
- [x] **Documentação atualizada:** EXECUTAR_NO_CORE.md com porta 6000
- [x] **Scripts atualizados:** launch_4_rovers.sh com TS_PORT="6000"
- [x] **Exemplos no código:** ml_Client_binary.py com porta 6000

---

## 🔍 VERIFICAÇÕES PRÉ-TESTE

### 1. ✅ Código-Fonte

- [x] ML Server usa UDP porta 5000
- [x] TS Server usa TCP porta **6000** (não 5001!)
- [x] API Server usa HTTP porta 8080
- [x] Cliente aceita 4 argumentos: `<rover_id> <ip> <ml_port> <ts_port>`
- [x] Mecanismos de fiabilidade implementados (CRC32, seq_num, ACK/NACK, retry, cache)
- [x] Bug de packet loss corrigido (_is_duplicate + _mark_as_received)

### 2. ✅ Documentação

- [x] EXECUTAR_NO_CORE.md atualizado com porta 6000
- [x] README.md com instruções corretas
- [x] ANALISE_PRE_CORE.md validou sistema completo
- [x] CORRECAO_PACKET_LOSS.md documenta fix crítico
- [x] CORRECOES_PORTAS_TS.md documenta correções de hoje

### 3. ✅ Scripts de Teste

- [x] `launch_4_rovers.sh` com `TS_PORT="6000"`
- [x] `start_all_servers.py` com `TS_PORT = 6000`
- [x] Exemplos de uso no código atualizados

### 4. ✅ Topologia CORE

**IPs Configurados:**
- [x] Rovers (n1-n4): `10.0.2.20` (eth0 - rede rovers)
- [x] Nave-Mãe interface rovers (n7): `10.0.10.20` (eth0)
- [x] Nave-Mãe interface GC (n7): `10.0.5.21` (eth2)
- [x] Ground Control (n8): `10.0.5.20` (eth0)
- [x] Satellites (n5, n6, n9): OSPF configurado

**Conectividade:**
```
Rovers → 10.0.10.20 (porta 5000 UDP, 6000 TCP)
Ground Control → 10.0.5.21 (porta 8080 HTTP)
```

---

## 🚀 COMANDOS PARA EXECUTAR

### No CORE - Nave-Mãe (nó n7)

```bash
# 1. Navegar para diretório
cd /path/to/CC/Trabalho/nave-mae

# 2. Iniciar todos os servidores
python3 start_all_servers.py

# 3. Verificar portas (em outro terminal)
netstat -tuln | grep -E '5000|6000|8080'
```

**Esperado:**
```
udp  0.0.0.0:5000  LISTEN  (MissionLink)
tcp  0.0.0.0:6000  LISTEN  (TelemetryStream)
tcp  0.0.0.0:8080  LISTEN  (API)
```

### No CORE - Rover (nó n1)

```bash
# 1. Navegar para diretório
cd /path/to/CC/Trabalho/rover

# 2. Lançar rover com AMBOS os portos
python3 ml_Client_binary.py R-001 10.0.10.20 5000 6000
                                              ↑    ↑
                                             ML   TS
```

**Esperado (NÃO deve aparecer):**
```
❌ [R-001] Erro ao conectar TelemetryStream: timed out
```

**Esperado (DEVE aparecer):**
```
✅ [R-001] Iniciando Cliente Binário...
✅ [R-001] Endereço do Servidor: 10.0.10.20:5000 (UDP), 10.0.10.20:6000 (TCP)
✅ [R-001] TelemetryStream conectado!
✅ ROVER R-001 ATIVO (PROTOCOLO BINÁRIO)
```

### No CORE - Ground Control (nó n8)

```bash
# 1. Navegar para diretório
cd /path/to/CC/Trabalho/ground-control

# 2. Verificar status geral
python3 gc_client_http.py --host 10.0.5.21 --status

# 3. Listar rovers ativos
python3 gc_client_http.py --host 10.0.5.21 --rovers

# 4. Ver telemetria de R-001
python3 gc_client_http.py --host 10.0.5.21 --telemetry R-001

# 5. Ver missões
python3 gc_client_http.py --host 10.0.5.21 --mission
```

---

## 📊 VALIDAÇÕES DURANTE TESTE

### ✅ MissionLink (UDP 5000)

**Verificar logs nave-mãe:**
```
✅ [ML Server] ← 10.0.2.20:XXXXX | REQUEST_MISSION | seq=1
✅ [ML Server] ✓ M-001 (MEASURE_RADIATION) → R-001
✅ [ML Server] ← 10.0.2.20:XXXXX | MISSION_UPDATE | seq=2
✅ [ML Server] → 10.0.2.20:XXXXX | ACK | seq=2
```

**Verificar logs rover:**
```
✅ [R-001] Nave-Mãe | REQUEST_MISSION | seq=1 | tentativa=1
✅ [R-001] Nave-Mãe | MISSION_ASSIGNMENT | seq=1
✅ [R-001] Missão iniciada: M-001
✅ [R-001] Nave-Mãe | MISSION_UPDATE | seq=2
✅ [R-001] Nave-Mãe | ACK | seq=2
```

### ✅ TelemetryStream (TCP 6000)

**Verificar logs nave-mãe:**
```
✅ [TelemetryServer] 🔗 Nova conexão de 10.0.2.20:XXXXX
✅ [TelemetryServer] R-001 | Battery: 95.0% | Pos: (10.5, 20.3) | Temp: 23.5°C
✅ [TelemetryServer] R-001 | Battery: 90.0% | Pos: (15.2, 25.8) | Temp: 24.1°C
```

**Verificar logs rover:**
```
✅ [R-001] TelemetryStream conectado!
✅ [TelemetryClient] Conectado a 10.0.10.20:6000
✅ [TelemetryClient] Enviando telemetria a cada 2.0s...
```

### ✅ API Observation (HTTP 8080)

**Via Ground Control:**
```bash
python3 gc_client_http.py --host 10.0.5.21 --rovers
```

**Esperado:**
```json
{
  "rovers": [
    {
      "rover_id": "R-001",
      "status": "IN_MISSION",
      "last_seen": "2025-12-04T...",
      "mission": {
        "mission_id": "M-001",
        "type": "MEASURE_RADIATION",
        "progress": 45.0
      }
    }
  ]
}
```

---

## 🐛 COMPORTAMENTO COM PACKET LOSS

### ✅ Retransmissões (ESPERADAS e CORRETAS)

**Cenário:** Packet loss de 50% na rede

**Logs normais (não são erros!):**
```
[R-001] Nave-Mãe | MISSION_UPDATE | seq=3
[R-001] Timeout (3.0s). Retransmitindo...
[R-001] Nave-Mãe | MISSION_UPDATE | seq=3
[R-001] Timeout (3.0s). Retransmitindo...
[R-001] Nave-Mãe | MISSION_UPDATE | seq=3
[ML Server] 🔄 UPDATE duplicado (seq=3) - retransmitindo ACK do cache
[R-001] Nave-Mãe | ACK | seq=3
```

**Análise:**
- ✅ Rover retransmite (máx 5 tentativas)
- ✅ Server detecta duplicado
- ✅ Server retransmite ACK do cache
- ✅ Comunicação completa com sucesso
- ✅ Probabilidade de sucesso: 96.875%

### ❌ Comportamento ANORMAL (reportar se ocorrer)

```
❌ [R-001] Falha após 5 tentativas  (se repetir infinitamente)
❌ [ML Server] NACK | reason=ROVER_BUSY  (loop infinito)
❌ Rover desconecta ou trava
❌ Server crashea ou para de responder
```

---

## 📈 MÉTRICAS DE SUCESSO

### ✅ Teste PASSOU se:

1. ✅ Rover conecta **AMBOS** os protocolos (ML + TS)
2. ✅ Missões são atribuídas e completadas
3. ✅ Updates periódicos chegam ao servidor
4. ✅ Retransmissões funcionam corretamente
5. ✅ Telemetria é recebida continuamente
6. ✅ API responde com dados atualizados
7. ✅ Sistema resiste a 50% packet loss
8. ✅ Não há crashes ou loops infinitos

### ❌ Teste FALHOU se:

- ❌ Rover não conecta TelemetryStream (timeout)
- ❌ Missões não completam (loop infinito)
- ❌ Retransmissões causam duplicados sem fim
- ❌ Telemetria não aparece na API
- ❌ Server ou client crashea
- ❌ Packet loss causa deadlock

---

## 🎯 ÚLTIMA VERIFICAÇÃO

### Arquivos Críticos (verificar se existem e estão corretos)

```bash
# Nave-Mãe
✅ nave-mae/start_all_servers.py        (TS_PORT = 6000)
✅ nave-mae/ml_Server_binary.py         (porta 5000 UDP)
✅ nave-mae/telemetry_server_binary.py  (porta 6000 TCP)
✅ nave-mae/api_server_http.py          (porta 8080 HTTP)

# Rover
✅ rover/ml_Client_binary.py            (exemplo: 10.0.10.20 5000 6000)
✅ rover/telemetry_client_binary.py     (conecta porta 6000)

# Scripts
✅ tests/launch_4_rovers.sh             (TS_PORT="6000")

# Documentação
✅ docs/EXECUTAR_NO_CORE.md             (comandos com porta 6000)
✅ docs/CORRECOES_PORTAS_TS.md          (este documento)
```

---

## 🚀 ESTADO FINAL

### Sistema está pronto? ✅ **SIM!**

- [x] **Código corrigido** (porta TS = 6000)
- [x] **Logs melhorados** (bind messages + IP formatting)
- [x] **Documentação atualizada** (todos os comandos)
- [x] **Scripts ajustados** (launch_4_rovers.sh)
- [x] **Mecanismos de fiabilidade validados** (análise completa feita)
- [x] **Bug crítico corrigido** (packet loss infinite loop)
- [x] **Sistema testável no CORE** (pronto para 50% packet loss)

### Próxima Ação: 🎬 **TESTAR NO CORE**

```bash
# 1. Iniciar nave-mãe (n7)
cd nave-mae && python3 start_all_servers.py

# 2. Verificar portas
netstat -tuln | grep -E '5000|6000|8080'

# 3. Lançar rover (n1)
cd rover && python3 ml_Client_binary.py R-001 10.0.10.20 5000 6000

# 4. Observar logs e confirmar:
#    - Rover conecta ML (UDP 5000) ✓
#    - Rover conecta TS (TCP 6000) ✓  ← AGORA DEVE FUNCIONAR!
#    - Missões executam com sucesso ✓
#    - Telemetria flui continuamente ✓
```

---

**Status:** 🟢 **SISTEMA APROVADO PARA TESTE COMPLETO**

**Confiança:** 🔥 **ALTA** - Todas as correções aplicadas e validadas

**Boa sorte no teste! 🚀**
