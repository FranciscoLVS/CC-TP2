# 🧪 Guia de Testes - Sistema Completo

**Atualizado:** 19 de Novembro de 2025  
**Fase:** Fase 3 + Fase 4 (MissionLink + TelemetryStream)

---

## 🚀 Teste Completo Automatizado (RECOMENDADO)

### Script Principal: `test_complete_system.sh`

Este script testa **TUDO** automaticamente em 60 segundos!

```bash
cd tests
./test_complete_system.sh
```

### O Que o Script Testa:

✅ **Teste 1:** Verificação de ficheiros (8 ficheiros Python)  
✅ **Teste 2:** Imports Python (servidor + rover)  
✅ **Teste 3:** MissionLink Server (UDP 5000)  
✅ **Teste 4:** TelemetryStream Server (TCP 5001)  
✅ **Teste 5:** Cliente Rover completo (ML + TS)  
✅ **Teste 6:** Ciclo completo de missão  
✅ **Teste 7:** Validação de protocolo binário (CRC32)

### Output Esperado:

```
🚀 TESTE COMPLETO DO SISTEMA - FASE 3 + FASE 4
=====================================================================

[✓] ml_Server_binary.py existe
[✓] telemetry_server_binary.py existe
[✓] ML Server iniciado (PID: 12345)
[✓] Porta UDP 5000 está em escuta
[✓] Porta TCP 5001 está em escuta
[✓] Rover iniciou corretamente
[✓] MissionLink: Mensagens UDP recebidas
[✓] TelemetryStream: Telemetria recebida
[✓] REGISTER enviado pelo rover
[✓] MISSION_REQUEST enviado pelo rover

╔══════════════════════════════════════════════════════════════╗
║     ✅  TODOS OS TESTES PASSARAM COM SUCESSO! ✅            ║
║  Fase 3 (MissionLink) + Fase 4 (TelemetryStream)            ║
║  estão funcionando corretamente!                             ║
╚══════════════════════════════════════════════════════════════╝

Testes Passados: 15
Testes Falhados: 0
```

### Logs Gerados:

Todos os logs ficam em `/tmp/cc_tp2_tests/`:
- `ml_server.log` - Log do servidor MissionLink
- `ts_server.log` - Log do servidor TelemetryStream (se standalone)
- `rover.log` - Log do rover cliente

---

## 🔧 Testes Manuais Individuais

### 1. Testar Apenas TelemetryStream

**Terminal 1 - Servidor:**
```bash
cd tests
python3 test_server_binary.py
```

**Terminal 2 - Cliente:**
```bash
cd tests
python3 test_client_binary.py
```

**Esperado:**
- 6 mensagens enviadas
- 0 erros
- Telemetria com status IDLE → IN_MISSION

---

### 2. Testar Apenas MissionLink

**Terminal 1 - Servidor:**
```bash
cd nave-mae
python3 ml_Server_binary.py
```

**Terminal 2 - Rover:**
```bash
cd rover
python3 ml_Client_binary.py R-TEST 127.0.0.1 5000 5001
```

**Esperado:**
- REGISTER → MISSION_REQUEST → MISSION_DATA
- Missão executada e completada
- Bateria consumida e recarregada

---

### 3. Testar Sistema Completo Manualmente

**Terminal 1 - Servidor (ML + TS integrados):**
```bash
cd nave-mae
python3 ml_Server_binary.py
```

**Terminal 2 - Rover 1:**
```bash
cd rover
python3 ml_Client_binary.py R-001 127.0.0.1 5000 5001
```

**Terminal 3 - Rover 2 (opcional):**
```bash
cd rover
python3 ml_Client_binary.py R-002 127.0.0.1 5000 5001
```

**Esperado:**
- Ambos rovers conectam simultaneamente
- MissionLink: Mensagens UDP (REGISTER, MISSION_REQUEST, MISSION_DATA)
- TelemetryStream: Telemetria TCP a cada 2 segundos
- Missões atribuídas e executadas

---

## 🐛 Troubleshooting

### Problema: "Porta já em uso"

```bash
# Matar processos anteriores
pkill -f "ml_Server_binary.py"
pkill -f "telemetry_server_binary.py"
pkill -f "ml_Client_binary.py"

# Verificar portas
netstat -tuln | grep -E "5000|5001"
```

### Problema: "nc: command not found"

```bash
# Instalar netcat
sudo apt-get install netcat  # Ubuntu/Debian
sudo yum install nc          # CentOS/RHEL
```

### Problema: Script não executa

```bash
# Dar permissão de execução
chmod +x tests/test_complete_system.sh

# Executar com bash explicitamente
bash tests/test_complete_system.sh
```

### Problema: "Import error"

```bash
# Verificar Python 3
python3 --version  # Deve ser 3.8+

# Verificar se está no diretório correto
pwd  # Deve estar em CC/Trabalho/tests

# Testar imports manualmente
cd nave-mae
python3 -c "import utils_binary"
```

---

## 📊 Interpretando os Resultados

### ✅ Sucesso Total
```
Testes Passados: 15
Testes Falhados: 0
```
**Significa:** Tudo funcionando! Pronto para Fase 5.

### ⚠️ Falhas Parciais
```
Testes Passados: 12
Testes Falhados: 3
```
**Ação:** Verificar logs em `/tmp/cc_tp2_tests/` para detalhes.

### ❌ Falha Crítica
```
[✗] ML Server falhou ao iniciar
```
**Ação:** 
1. Verificar `ml_server.log`
2. Confirmar portas livres
3. Verificar erros Python

---

## 🎯 Testes por Fase

### Fase 3 - MissionLink (UDP)
```bash
# Teste rápido ML
cd tests
python3 test_server_simple.py &  # Terminal 1
sleep 2
python3 test_client_simple.py    # Terminal 2
```

### Fase 4 - TelemetryStream (TCP)
```bash
# Teste rápido TS
cd tests
python3 test_server_binary.py &  # Terminal 1
sleep 2
python3 test_client_binary.py    # Terminal 2
```

### Fase 3 + 4 - Sistema Completo
```bash
# Teste completo automatizado
cd tests
./test_complete_system.sh
```

---

## 📝 Checklist de Validação

Antes de considerar Fase 3+4 completa, valide:

- [ ] `test_complete_system.sh` executa sem erros
- [ ] Todos os 15+ testes passam
- [ ] MissionLink: REGISTER → MISSION_REQUEST → MISSION_DATA
- [ ] TelemetryStream: Telemetria a cada 2 segundos
- [ ] Protocolo binário: CRC32 validado
- [ ] Múltiplos rovers conectam simultaneamente
- [ ] Logs não mostram erros de protocolo
- [ ] Bateria é consumida e recarregada
- [ ] Missões são completadas com sucesso

---

## 🚀 Próximos Passos

Após todos os testes passarem:

1. **Commit das mudanças:**
   ```bash
   git add .
   git commit -m "✅ Fase 4 completa - TelemetryStream binário validado"
   ```

2. **Testar em CORE:**
   - Copiar ficheiros para topologia CORE
   - Usar IPs reais (10.0.10.20)
   - Validar com 4 rovers simultâneos

3. **Iniciar Fase 5:**
   - API de Observação (HTTP/REST)
   - Ground Control (visualização)
   - Integração completa

---

## 📞 Suporte

Se encontrar problemas:

1. **Verificar logs:** `/tmp/cc_tp2_tests/*.log`
2. **Executar testes individuais** para isolar o problema
3. **Verificar documentação:** `docs/COMO_TESTAR.md`
4. **Validar portas:** `netstat -tuln | grep -E "5000|5001"`

---

**Estado:** ✅ Scripts de teste criados e validados  
**Recomendação:** Execute `./test_complete_system.sh` primeiro!
