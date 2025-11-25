# Mudança de Última Hora: API HTTP/JSON

**Data:** 25 Novembro 2025  
**Mudança:** Ground Control → Nave-Mãe agora usa **HTTP REST + JSON** (anteriormente TCP binário)

---

## 📋 Resumo das Alterações

### ✅ Ficheiros CRIADOS

1. **`nave-mae/api_server_http.py`** (novo)
   - Servidor HTTP REST com `http.server.HTTPServer`
   - 5 endpoints GET: `/status`, `/rovers`, `/telemetry/<id>`, `/history/<id>`, `/missions`
   - Responde com JSON
   - Porta 8080

2. **`ground-control/gc_client_http.py`** (novo)
   - Cliente HTTP com biblioteca `requests`
   - Comandos CLI: `--status`, `--rovers`, `--telemetry`, `--history`, `--missions`
   - Parsing e formatação de JSON

3. **`docs/FASE5_API_OBSERVACAO.md`** (reescrito)
   - Documentação completa da API HTTP/JSON
   - Exemplos de requests/responses
   - Guia de uso do cliente

### 🔧 Ficheiros MODIFICADOS

1. **`nave-mae/start_all_servers.py`**
   - Import mudou de `api_server_binary` para `api_server_http`
   - Comentário atualizado: "HTTP REST/JSON, porta 8080"

2. **`tests/test_phase5_complete.sh`**
   - Todos os comandos `gc_client_binary.py` → `gc_client_http.py`
   - Atualização de mensagens: "GET /status" em vez de "GET_STATUS (0x14)"
   - Padrões grep adaptados para output JSON/HTTP

3. **`docs/GUIA_COMANDOS.md`**
   - Seção Ground Control reescrita
   - Exemplos de comandos HTTP
   - Adicionada dependência: `pip3 install requests`
   - Saídas esperadas atualizadas

### 📦 Ficheiros MANTIDOS (sem mudanças)

- ✅ `nave-mae/ml_Server_binary.py` (MissionLink UDP binário)
- ✅ `nave-mae/telemetry_server_binary.py` (TelemetryStream TCP binário)
- ✅ `rover/ml_Client_binary.py` (rover cliente)
- ✅ `rover/telemetry_client_binary.py` (rover telemetria)
- ✅ Todos os ficheiros `utils_binary.py`, `mission_manager.py`, etc.

### 🗑️ Ficheiros OBSOLETOS (podem ser removidos)

- ❌ `nave-mae/api_server_binary.py` (substituído por `api_server_http.py`)
- ❌ `nave-mae/utils_api_binary.py` (não mais necessário)
- ❌ `ground-control/gc_client_binary.py` (substituído por `gc_client_http.py`)
- ⚠️  `docs/FASE5_API_OBSERVACAO_BINARY_OLD.md` (backup do documento binário)

---

## 🔄 O Que Mudou?

### ANTES (TCP Binário)
```python
# Ground Control → API Server
socket.send(struct.pack('>IHHI5s', magic, cmd_type, size, crc32, padding))
response = socket.recv(4096)
data = struct.unpack('>...', response)
```

### AGORA (HTTP REST/JSON)
```python
# Ground Control → API Server
response = requests.get('http://127.0.0.1:8080/rovers')
data = response.json()
```

---

## 🎯 Por Que HTTP/JSON?

| Vantagem | Descrição |
|----------|-----------|
| **Debugging** | `curl`, browser, Postman funcionam diretamente |
| **Interoperabilidade** | Qualquer linguagem/ferramenta com HTTP |
| **Extensibilidade** | Adicionar campos sem quebrar clientes antigos |
| **Legibilidade** | JSON human-readable vs binário hex dump |
| **Padrão Web** | HTTP/REST é padrão da indústria |

**Trade-off**: ~2-3x mais overhead de rede vs binário, mas aceitável para API de observação.

---

## 🧪 Como Testar

### 1. Instalar Dependência
```bash
pip3 install requests
```

### 2. Iniciar Sistema
```bash
cd nave-mae
python3 start_all_servers.py
```

### 3. Iniciar Rover
```bash
cd rover
python3 ml_Client_binary.py R-TEST 127.0.0.1 5000 5001
```

### 4. Testar API HTTP

**Opção A - Cliente Python:**
```bash
cd ground-control
python3 gc_client_http.py --status
python3 gc_client_http.py --rovers
python3 gc_client_http.py --telemetry R-TEST
```

**Opção B - curl:**
```bash
curl http://127.0.0.1:8080/status
curl http://127.0.0.1:8080/rovers
curl http://127.0.0.1:8080/telemetry/R-TEST
curl http://127.0.0.1:8080/missions
```

**Opção C - Browser:**
```
http://127.0.0.1:8080/status
http://127.0.0.1:8080/rovers
```

### 5. Teste Automatizado
```bash
cd tests
./test_phase5_complete.sh
```

**Resultado esperado:**
```
✓ GET /status funcional
✓ GET /rovers funcional
✓ Rover R-TEST-001 detectado na lista
✓ GET /telemetry/<id> funcional
✓ GET /history/<id> funcional
✓ GET /missions funcional

╔════════════════════════════════════════════════════╗
║  ✅ TODOS OS TESTES PASSARAM! SISTEMA 100% FUNCIONAL ║
╚════════════════════════════════════════════════════╝
```

---

## 📊 Comparação de Protocolos

### Comunicação Rover ↔ Nave-Mãe (MANTIDA BINÁRIA)

- **MissionLink (UDP)**: Binário ✅
- **TelemetryStream (TCP)**: Binário ✅
- **Razão**: Comunicação crítica, baixa latência, eficiência

### Comunicação Ground Control ↔ Nave-Mãe (MUDADA PARA HTTP)

- **API Observation**: HTTP/JSON ✅
- **Razão**: Observação, debug, interoperabilidade, extensibilidade

---

## 🚀 Próximos Passos

1. ✅ **Testar `test_phase5_complete.sh`** (deve passar 100%)
2. 🔄 **Fase 6**: Integração com CORE
3. 📊 **Opcional**: Dashboard web (HTML/JS) consumindo a API HTTP

---

## 💡 Notas Finais

- **Rovers NÃO foram afetados**: continuam usando protocolos binários UDP/TCP
- **Backward compatibility**: ficheiros binários antigos mantidos (podem ser removidos depois)
- **Zero impacto** em Fases 1-4 (MissionLink + TelemetryStream)
- **Fase 5 melhorada** com HTTP/JSON mais adequado para observação
