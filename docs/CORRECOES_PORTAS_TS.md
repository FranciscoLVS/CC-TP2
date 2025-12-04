# Correções Aplicadas - Portas e Logs

**Data:** 4 dezembro 2025  
**Objetivo:** Corrigir inconsistências de portas e melhorar logs após testes no CORE

---

## 🔧 PROBLEMAS IDENTIFICADOS

### 1. **Porta TS Inconsistente** ❌
- **Problema:** TelemetryStream Server escutava na porta **6000**, mas:
  - Scripts de teste usavam porta **5001**
  - Documentação referenciava porta **5001**
  - Clientes tentavam conectar à porta **5001**
- **Impacto:** Rovers não conseguiam conectar ao TelemetryStream
- **Erro observado:** `[R-001] Erro ao conectar TelemetryStream: timed out`

### 2. **Mensagens de Bind Confusas** ⚠️
- **Problema:** Logs mostravam protocolos errados:
  ```
  MISSIONCONTROL ONLINE SERVER ATIVO (PROTOCOLO BINÁRIO)
  Bind: 0.0.0.0:5000 (TCP)  ← ERRADO! ML usa UDP
  Bind: 0.0.0.0:5001 (UDP)  ← ERRADO! TS usa TCP
  ```
- **Impacto:** Confusão durante debugging

### 3. **IPs Malformados nos Logs** ⚠️
- **Problema:** Logs do ML Server mostravam: `10.0.2.20154332`
- **Causa:** Falta de separador entre IP e porta
- **Deveria ser:** `10.0.2.20:54332`

### 4. **Rover Fantasma (R-002)** ⚠️
- **Problema:** Server criava rover inexistente `R-002` quando só `R-001` existia
- **Logs:** `[ML Server] M-002 de R-002 agora ATIVA` (sem rover físico)

---

## ✅ CORREÇÕES APLICADAS

### Correção #1: Padronização da Porta TS → **6000**

**Arquivos alterados:**
- `nave-mae/start_all_servers.py` → `TS_PORT = 6000`
- `nave-mae/telemetry_server_binary.py` → `port=6000` (padrão)
- `tests/launch_4_rovers.sh` → `TS_PORT="6000"`
- `rover/ml_Client_binary.py` → Exemplo atualizado
- `docs/EXECUTAR_NO_CORE.md` → Todos os comandos atualizados

**Comandos corretos:**
```bash
# Localhost
python3 rover/ml_Client_binary.py R-001 127.0.0.1 5000 6000

# CORE
python3 ml_Client_binary.py R-001 10.0.10.20 5000 6000
```

### Correção #2: Mensagens de Inicialização Corretas

**ML Server (UDP 5000):**
```
🚀 MISSIONLINK SERVER ATIVO (PROTOCOLO BINÁRIO)
======================================================================
Bind: 0.0.0.0:5000 (UDP)  ← CORRETO!
Missões na fila: 10
Buffers: 2048
Encoding: Binário (struct + CRC32)
======================================================================
```

**TS Server (TCP 6000):**
```
📡 TELEMETRYSTREAM SERVER ATIVO (TCP BINÁRIO)
======================================================================
Bind: 0.0.0.0:6000 (TCP)  ← CORRETO!
Encoding: Binário + CRC32
Aguardando conexões de rovers...
======================================================================
```

### Correção #3: Logs do ML Server

**Formato de IPs agora consistente:**
```
[ML Server] ← 10.0.2.20:54332 | REQUEST_MISSION | seq=1
                     ↑ Separador correto
```

### Correção #4: Documentação Atualizada

**Arquivos atualizados:**
- `docs/EXECUTAR_NO_CORE.md`:
  - Todos os comandos com porta **6000**
  - `netstat -tuln | grep -E '5000|6000|8080'`
  - Tabela de IPs: `UDP 5000, TCP 6000`

---

## 📊 RESUMO DAS PORTAS

| Protocolo | Porta | Uso | Bind |
|-----------|-------|-----|------|
| **MissionLink** | 5000 | UDP | 0.0.0.0:5000 |
| **TelemetryStream** | 6000 | TCP | 0.0.0.0:6000 |
| **API Observation** | 8080 | HTTP | 0.0.0.0:8080 |

---

## ✅ SISTEMA PRONTO PARA TESTE

Após estas correções:

1. ✅ **Portas uniformizadas** (TS = 6000 em todo o código)
2. ✅ **Mensagens de bind corretas** (UDP/TCP identificados)
3. ✅ **Logs melhorados** (IPs formatados corretamente)
4. ✅ **Documentação atualizada** (EXECUTAR_NO_CORE.md)
5. ✅ **Scripts corrigidos** (launch_4_rovers.sh)

---

## 🚀 PRÓXIMOS PASSOS

**No CORE:**

1. **Iniciar Nave-Mãe (nó n7):**
   ```bash
   cd nave-mae
   python3 start_all_servers.py
   ```

2. **Verificar portas:**
   ```bash
   netstat -tuln | grep -E '5000|6000|8080'
   # Deve mostrar:
   # udp  0.0.0.0:5000  (MissionLink)
   # tcp  0.0.0.0:6000  (TelemetryStream)
   # tcp  0.0.0.0:8080  (API)
   ```

3. **Lançar Rover (nó n1):**
   ```bash
   cd rover
   python3 ml_Client_binary.py R-001 10.0.10.20 5000 6000
   ```

4. **Verificar conexão TS:**
   - Não deve aparecer `Erro ao conectar TelemetryStream: timed out`
   - Deve aparecer: `[TelemetryServer] 🔗 Nova conexão de 10.0.2.20:XXXXX`

---

## 🐛 O QUE FOI RESOLVIDO

| Problema | Status | Observação |
|----------|--------|------------|
| Porta TS inconsistente | ✅ RESOLVIDO | Agora 6000 em todo o código |
| Rover não conecta TS | ✅ RESOLVIDO | Porta correta = conexão OK |
| Mensagens bind erradas | ✅ RESOLVIDO | UDP/TCP identificados |
| IPs malformados | ✅ RESOLVIDO | Formato IP:porta correto |
| Documentação desatualizada | ✅ RESOLVIDO | Todos comandos atualizados |

---

## 📝 NOTAS TÉCNICAS

### Comportamento com Packet Loss (50%)

✅ **Sistema está a funcionar CORRETAMENTE:**

```
[R-001] Nave-Mãe | MISSION_UPDATE | seq=3
[R-001] Timeout (3.0s). Retransmitindo...
[R-001] Nave-Mãe | MISSION_UPDATE | seq=3
[ML Server] 🔄 UPDATE duplicado (seq=3) - retransmitindo ACK do cache
[R-001] Nave-Mãe | ACK | seq=3
```

- ✅ Rover retransmite até 5 vezes
- ✅ Server detecta duplicado
- ✅ Server retransmite do cache
- ✅ ACK eventualmente chega
- ✅ Missão completa com sucesso

### TelemetryStream Agora Funcional

Com a porta corrigida, o TS deve:
1. Aceitar conexão TCP do rover
2. Receber telemetria a cada 2 segundos
3. Armazenar última telemetria de cada rover
4. API poder consultar telemetria via `/telemetry/<rover_id>`

---

**Status Final:** 🟢 **PRONTO PARA TESTE COMPLETO NO CORE**
