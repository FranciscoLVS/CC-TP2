# Como Testar os Mecanismos de Fiabilidade UDP

## ✅ VERIFICAÇÃO: Todos os 5 mecanismos estão implementados

### 1️⃣ CRC32 Checksum
**Onde:** `common/header.py` (linha 17-29)
```python
def calculate_checksum(data):
    return zlib.crc32(data) & 0xFFFFFFFF
```
- ✅ Usado em TODOS os pacotes (encoding + decoding)
- ✅ Validação obrigatória em `common/decoding.py` (linha 45)

### 2️⃣ Números de Sequência
**Onde:** Todos os pacotes
- ✅ Cliente incrementa: `ml_Client_binary.py` linha 85-87
- ✅ Servidor rastreia: `ml_Server_binary.py` linha 56 (self.received_seq)
- ✅ Usado para detectar duplicados

### 3️⃣ ACK/NACK System
**Onde:** `ml_Server_binary.py`
- ✅ 5 tipos de NACK implementados (common/constants.py):
  * INVALID_CHECKSUM
  * MALFORMED_MESSAGE
  * ROVER_BUSY
  * UNKNOWN_MISSION
  * NO_MISSIONS
- ✅ Funções: `_send_ack()` (linha 90) e `_send_nack()` (linha 95)

### 4️⃣ Timeout + Retry
**Onde:** `rover/ml_Client_binary.py`
- ✅ Configuração (linhas 32-33):
  * ML_TIMEOUT = 3.0 segundos
  * ML_MAX_RETRIES = 5 tentativas
- ✅ Implementado em 3 funções:
  * request_mission() - linha 143-158
  * send_update() - linha 272-284
  * send_complete() - linha 319-331

### 5️⃣ Response Cache
**Onde:** `ml_Server_binary.py`
- ✅ Cache declarado: linha 61
- ✅ Guardar resposta: linha 181
- ✅ Reenviar do cache: linha 293-296
- ✅ Previne reprocessamento de duplicados

---

## 🧪 Como Testar

⚠️ **IMPORTANTE: Executa SEMPRE da raiz do projeto** (`/home/francisco0504/uni/5semestre/CC/Trabalho`)  
Os scripts usam `sys.path.insert` para encontrar o módulo `common` e só funcionam corretamente se executados desta forma.

### Método 1: Script Automático (Recomendado)

**Terminal 1 - Iniciar TODOS os Servidores:**
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho
python3 nave-mae/start_all_servers.py
```
Isto inicia: ML Server (UDP:5000) + TS Server (TCP:5001) + API Server (HTTP:8080)

**Terminal 2 - Executar Testes:**
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho
python3 tests/test_reliability_mechanisms.py
```

**O script testa:**
- ✅ Checksum inválido (deve ser rejeitado)
- ✅ Mensagens duplicadas (mesmo seq_num)
- ✅ ACK/NACK responses
- ✅ Response cache (retransmissão)
- ✅ Timeout/retry (verificação de código)

---

### Método 2: Teste Manual Completo

**Terminal 1 - Servidores (ML + TS + API):**
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho
python3 nave-mae/start_all_servers.py
```

**Terminal 2 - Cliente (1 Rover):**
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho
python3 rover/ml_Client_binary.py R-001 127.0.0.1 5000 5001
```
Sintaxe: `<rover_id> <nave_ip> <ml_port_udp> <ts_port_tcp>`

**Observar nos logs:**

1. **Checksum**: Qualquer erro de "Checksum inválido" mostra que está a funcionar
2. **Seq Numbers**: Ver `seq=X` em todas as mensagens
3. **ACK/NACK**: Ver mensagens tipo `→ ACK | seq=X` ou `→ NACK | reason=...`
4. **Retry**: Desligar servidor temporariamente → ver "⚠️ Sem resposta, retransmitindo..."
5. **Cache**: Ver "⚠️ REQUEST duplicado" + "🔄 Reenviando MISSION_ASSIGNMENT"

⚠️ **NÃO FAÇAS:**
```bash
cd rover  # ❌ ERRADO - vai dar erro "ModuleNotFoundError: No module named 'common'"
python3 ml_Client_binary.py R-001 127.0.0.1 5000 5001
```

---

### Método 3: Teste de Stress (4 Rovers)

```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho
./tests/launch_4_rovers.sh
```

Este teste valida:
- ✅ Múltiplos clientes simultâneos
- ✅ Seq numbers únicos por rover
- ✅ Cache funciona com múltiplos rovers
- ✅ ACK/NACK para cada cliente

---

## 📊 Verificação Visual

Execute o servidor e observe os logs. Procura por:

```
[ML Server] ← 127.0.0.1:XXXXX | REQUEST_MISSION | seq=1
[ML Server] ✓ M-20241203-001 (EXPLORE) → R-001
[ML Server] ← 127.0.0.1:XXXXX | REQUEST_MISSION | seq=1    ← DUPLICADO!
[ML Server] ⚠️ REQUEST duplicado (seq=1)                    ← DETECTADO!
[ML Server] 🔄 Reenviando MISSION_ASSIGNMENT                ← CACHE!
```

---

## 🔍 Pontos de Verificação no Código

Se quiseres confirmar manualmente:

```bash
# 1. Checksum
grep -n "calculate_checksum" common/*.py

# 2. Seq Numbers
grep -n "seq_num" rover/ml_Client_binary.py nave-mae/ml_Server_binary.py

# 3. ACK/NACK
grep -n "_send_ack\|_send_nack" nave-mae/ml_Server_binary.py

# 4. Retry
grep -n "ML_MAX_RETRIES\|range(1," rover/ml_Client_binary.py

# 5. Cache
grep -n "response_cache" nave-mae/ml_Server_binary.py
```

---

## ✅ Conclusão

**TODOS os 5 mecanismos estão implementados e funcionais:**

| Mecanismo | Estado | Ficheiro | Linha |
|-----------|--------|----------|-------|
| 1. CRC32 Checksum | ✅ | common/header.py | 17 |
| 2. Seq Numbers | ✅ | ml_Client/Server_binary.py | Múltiplas |
| 3. ACK/NACK | ✅ | ml_Server_binary.py | 90, 95 |
| 4. Timeout+Retry | ✅ | ml_Client_binary.py | 143, 272, 319 |
| 5. Response Cache | ✅ | ml_Server_binary.py | 61, 181, 293 |

**Para testar rapidamente:**
```bash
# Sempre executar da RAIZ do projeto
cd /home/francisco0504/uni/5semestre/CC/Trabalho

# Terminal 1 - Servidores completos
python3 nave-mae/start_all_servers.py

# Terminal 2 - Testes de fiabilidade
python3 tests/test_reliability_mechanisms.py
```

**Notas:**
- ✅ O `start_all_servers.py` inicia os 3 servidores (ML+TS+API) automaticamente
- ⚠️ **Executa SEMPRE da raiz** (`/home/francisco0504/uni/5semestre/CC/Trabalho`)
- ❌ **NÃO entres nas pastas** `nave-mae/`, `rover/` ou `tests/` antes de executar

**Para o CORE:**
```bash
# Rover conecta ao IP eth0 da Nave-Mãe (10.0.10.20)
python3 rover/ml_Client_binary.py R-001 10.0.10.20 5000 5001

# Ground Control conecta ao IP eth2 da Nave-Mãe (10.0.5.21)
cd ground-control
python3 gc_client_http.py --host 10.0.5.21 --rovers
```
