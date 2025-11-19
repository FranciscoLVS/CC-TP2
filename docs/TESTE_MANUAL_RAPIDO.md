# 🧪 Como Testar o Sistema - Guia Manual Rápido

## ✅ Teste Mais Simples e Confiável

### Passo 1: Abrir 3 Terminais

```
Terminal 1: Servidor (nave-mae)
Terminal 2: Rover 1
Terminal 3: Rover 2 (opcional)
```

---

### Terminal 1 - Servidor

```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/nave-mae
python3 ml_Server_binary.py
```

**Output esperado:**
```
[MissionManager] Inicializado
[MissionManager] Gerando 10 missões iniciais...
[ML Server] ✓ Iniciado em 0.0.0.0:5000

======================================================================
🚀 MISSIONLINK SERVER ATIVO (PROTOCOLO BINÁRIO)
======================================================================
Porta UDP: 5000
Missões na fila: 10
======================================================================

[ML Server] 👂 A aguardar mensagens...
```

✅ **Se vir esta mensagem, o servidor está OK!**

---

### Terminal 2 - Rover 1

```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/rover
python3 ml_Client_binary.py R-001 127.0.0.1 5000 5001
```

**Output esperado:**
```
[R-001] Simulador inicializado
[R-001] Cliente ML iniciado (BINÁRIO)

======================================================================
🤖 ROVER R-001 ATIVO (PROTOCOLO BINÁRIO)
======================================================================
Nave-Mãe: 127.0.0.1:5000
======================================================================

[R-001] 📤 Pedindo nova missão (status=IDLE)...
[R-001] → Nave-Mãe | REQUEST_MISSION | seq=1
```

✅ **Se vir REQUEST_MISSION, o rover está comunicando!**

---

### Verificar Comunicação

**No Terminal 1 (Servidor), você deve ver:**
```
[ML Server] 📥 MISSION_REQUEST de R-001
[ML Server] 📤 Enviando missão M-001 para R-001
```

**No Terminal 2 (Rover), você deve ver:**
```
[R-001] ✅ Recebido: MISSION_DATA | M-001 (PATROL_AREA)
[R-001] 🎯 Iniciando missão M-001
[R-001] 🔋 Bateria: 100.0% → 97.0% (-3.0%)
[R-001] 📍 Progresso: 10% / 100%
```

✅ **Se vir progresso de missão, está tudo funcionando!**

---

## 🔍 Checklist de Validação

Execute os comandos acima e marque:

- [ ] ML Server iniciou sem erros
- [ ] ML Server mostra "A aguardar mensagens..."
- [ ] Rover conectou e enviou REQUEST_MISSION
- [ ] Servidor recebeu REQUEST_MISSION
- [ ] Servidor enviou MISSION_DATA
- [ ] Rover iniciou execução da missão
- [ ] Bateria do rover está diminuindo
- [ ] Progresso da missão está aumentando

**Se TODOS os itens estão marcados: ✅ SISTEMA FUNCIONAL!**

---

## 🚀 Teste com TelemetryStream

Para incluir o TelemetryStream, use a porta 5001:

```bash
# Terminal 2 - Rover com TS
cd rover
python3 ml_Client_binary.py R-001 127.0.0.1 5000 5001
```

**Você deve ver:**
```
[R-001] 📡 TelemetryStream conectado: 127.0.0.1:5001
[R-001] 🚀 TelemetryStream iniciado (intervalo: 2.0s)
```

**No servidor, você verá (a cada 2 segundos):**
```
[TS] 📊 R-001 | IDLE | Battery: 100.0% | Pos: (0.0, 0.0)
[TS] 📊 R-001 | IN_MISSION | Battery: 95.0% | Pos: (10.5, 5.3)
```

✅ **Se vir telemetria a cada 2s: TELEMETRYSTREAM FUNCIONAL!**

---

## ❌ Troubleshooting

### Problema: "Address already in use"
```bash
# Matar processos anteriores
pkill -f ml_Server_binary
pkill -f ml_Client_binary
```

### Problema: "Connection refused"
- Verificar se o servidor está rodando
- Verificar se o IP está correto (127.0.0.1 para localhost)
- Verificar porta (5000 para ML, 5001 para TS)

### Problema: "No module named..."
```bash
# Verificar que está no diretório correto
pwd  # Deve estar em nave-mae/ ou rover/

# Os ficheiros utils_binary.py devem existir
ls -la *binary.py
```

### Problema: Rover não recebe missões
- Verificar que o servidor tem missões na fila (deve mostrar "10 missões")
- Verificar bateria do rover (deve estar > 20%)
- Aguardar alguns segundos (timeout de 3 segundos por tentativa)

---

##  Teste Automático (Alternativa)

Se preferir um teste automático rápido:

```bash
cd tests
./test_quick.sh
```

Este script:
1. Inicia ML Server
2. Inicia TS Server
3. Inicia 1 Rover
4. Aguarda 15 segundos
5. Verifica se tudo ainda está rodando

**Output esperado:**
```
✅ SUCESSO! Todos os componentes funcionando!

Componentes ativos:
  - MissionLink Server (UDP 5000)
  - TelemetryStream Server (TCP 5001)
  - Rover R-TEST
```

---

## 📊 Resumo de Sucesso

**Você saberá que está tudo funcionando se:**

1. ✅ Servidor inicia e mostra "A aguardar mensagens..."
2. ✅ Rover conecta e envia REQUEST_MISSION
3. ✅ Servidor responde com MISSION_DATA
4. ✅ Rover executa missão (progresso 0% → 100%)
5. ✅ Bateria diminui durante missão
6. ✅ Rover completa missão (MISSION_COMPLETE)
7. ✅ Telemetria é enviada a cada 2 segundos (se TS ativo)

**Se TODOS os passos ocorrem: 🎉 FASE 3 + FASE 4 COMPLETAS!**

---

## 🎯 Teste Rápido em 1 Minuto

```bash
# Terminal 1
cd nave-mae && python3 ml_Server_binary.py &

# Aguardar 3 segundos
sleep 3

# Terminal 2 (ou mesmo terminal)
cd rover && timeout 30s python3 ml_Client_binary.py R-TEST 127.0.0.1 5000 5001

# Observar output - deve ver:
# - REQUEST_MISSION
# - MISSION_DATA
# - Execução de missão
# - Telemetria (se porta 5001 usada)
```

Se tudo isso aparecer: **✅ SISTEMA FUNCIONANDO!**

---

**Última Atualização:** 19 de Novembro de 2025  
**Status:** Fase 3 + Fase 4 implementadas e prontas para teste
