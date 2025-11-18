# Teste Multi-Rover (4 Rovers em Paralelo)

## 🎯 Objetivo

Testar o comportamento do sistema com **4 rovers concorrentes** competindo pelas mesmas 10 missões:
- Gestão de concorrência pelo servidor
- Distribuição de missões entre rovers
- Estados independentes (bateria, charging)
- Esgotamento da fila com múltiplos clientes

---

## 📋 Método 1: Manual (Recomendado para Primeira Vez)

### Passo 1: Iniciar Nave-Mãe

```bash
cd ~/uni/5semestre/CC/Trabalho/nave-mae
python3 ml_Server_binary.py
```

Aguarda ver:
```
[MissionManager] ✓ 10 missões na fila
🚀 MISSIONLINK SERVER ATIVO (PROTOCOLO BINÁRIO)
```

### Passo 2: Abrir 4 Terminais para Rovers

Abre **4 terminais separados** (Ctrl+Shift+T no mesmo terminal 4 vezes)

> **📝 NOTA - Testes no CORE:**  
> Os comandos abaixo usam `127.0.0.1` para **testes locais**.  
> Para testar na **topologia CORE**, substitui por `10.0.10.20` (IP da Mother-ship no CORE).

**Terminal 1 (R-001):**
```bash
cd ~/uni/5semestre/CC/Trabalho/rover
python3 ml_Client_binary.py R-001 127.0.0.1 5000    # Local
# python3 ml_Client_binary.py R-001 10.0.10.20 5000  # CORE
```

**Terminal 2 (R-002):**
```bash
cd ~/uni/5semestre/CC/Trabalho/rover
python3 ml_Client_binary.py R-002 127.0.0.1 5000    # Local
# python3 ml_Client_binary.py R-002 10.0.10.20 5000  # CORE
```

**Terminal 3 (R-003):**
```bash
cd ~/uni/5semestre/CC/Trabalho/rover
python3 ml_Client_binary.py R-003 127.0.0.1 5000    # Local
# python3 ml_Client_binary.py R-003 10.0.10.20 5000  # CORE
```

**Terminal 4 (R-004):**
```bash
cd ~/uni/5semestre/CC/Trabalho/rover
python3 ml_Client_binary.py R-004 127.0.0.1 5000    # Local
# python3 ml_Client_binary.py R-004 10.0.10.20 5000  # CORE
```

### Passo 3: Observar Comportamento

**No terminal da Nave-Mãe**, vais ver mensagens intercaladas:

```
[ML Server] 📥 REQUEST_MISSION de R-001
[ML Server] ✓ M-001 → R-001
[ML Server] 📥 REQUEST_MISSION de R-002
[ML Server] ✓ M-002 → R-002
[ML Server] 📥 REQUEST_MISSION de R-003
[ML Server] ✓ M-003 → R-003
[ML Server] 📥 REQUEST_MISSION de R-004
[ML Server] ✓ M-004 → R-004
...
[MissionManager] Missão M-010 atribuída (fila: 0)
...
[ML Server] ⚠️ ERRO: Sem missões disponíveis!
[ML Server] → NACK | seq=X | reason=NO_MISSIONS
```

**Em cada terminal de rover**, vais ver:
- Missões atribuídas, updates, completadas
- Alguns rovers vão abortar por bateria baixa
- Alguns rovers vão recarregar (CHARGING)
- Eventualmente todos recebem `NACK: NO_MISSIONS`

### Passo 4: Parar o Teste

Quando todos receberem `NO_MISSIONS` (ou quando quiseres parar):
- Ctrl+C em cada terminal de rover
- Ctrl+C no terminal da Nave-Mãe

---

## 📋 Método 2: Script Automático (Terminais Separados)

Se usas GNOME Terminal:

```bash
cd ~/uni/5semestre/CC/Trabalho/tests
./launch_4_rovers.sh
```

Este script abre 4 janelas de terminal automaticamente, uma para cada rover.

⚠️ **Certifica-te que a Nave-Mãe está a correr ANTES de executar o script!**

> **📝 NOTA - Testes no CORE:**  
> O script `launch_4_rovers.sh` usa `NAVE_HOST="127.0.0.1"` por padrão (linha 9).  
> Para testar no CORE, **edita o ficheiro** e altera para `NAVE_HOST="10.0.10.20"` antes de executar.

---

## 📋 Método 3: Script com Logs Unificados

Para um teste automatizado com logs em ficheiros:

```bash
cd ~/uni/5semestre/CC/Trabalho/tests
./test_multi_rover.sh
```

Este script:
- Verifica se a Nave-Mãe está ativa
- Lança 4 rovers em background
- Guarda logs individuais em `/tmp/cc_multi_rover_test_*/`
- Mostra resumo no final (missões completadas, abortadas, etc.)

Para parar: **Ctrl+C** (para todos os rovers automaticamente)

> **📝 NOTA - Testes no CORE:**  
> O script `test_multi_rover.sh` usa `NAVE_HOST="127.0.0.1"` por padrão (linha 12).  
> Para testar no CORE, **edita o ficheiro** e altera para `NAVE_HOST="10.0.10.20"` antes de executar.


---

## 🔍 O Que Observar

### Comportamento Esperado:

1. **Concorrência:**
   - Os 4 rovers pedem missões quase simultaneamente
   - Servidor atribui 1 missão por pedido (não há duplicação)
   - Fila diminui: 10 → 9 → 8 → ... → 0

2. **Distribuição de Missões:**
   - As 10 missões são distribuídas entre os 4 rovers
   - Não há padrão fixo (depende de timing e duração de missões)
   - Exemplo possível: R-001 completa 3, R-002 completa 2, R-003 completa 3, R-004 completa 2

3. **Bateria Independente:**
   - Cada rover tem bateria independente (todos começam a 100%)
   - Alguns rovers vão abortar missões por bateria baixa
   - Rovers entram em CHARGING em momentos diferentes
   - Enquanto um carrega, outros continuam a trabalhar

4. **Esgotamento da Fila:**
   - Depois de M-010 completada, fila fica vazia
   - Próximo REQUEST_MISSION recebe `NACK: NO_MISSIONS`
   - Todos os rovers eventualmente recebem NO_MISSIONS

5. **Gestão de Estado:**
   - Servidor mantém estado separado para cada rover
   - `active_missions` tem até 4 entradas simultâneas
   - Não há colisões ou race conditions

### Comportamento Incorreto (bugs a reportar):

❌ Dois rovers recebem a mesma missão
❌ Servidor crasham com múltiplos clientes
❌ Rover fica bloqueado indefinidamente
❌ NACK: ROVER_BUSY quando rover está IDLE
❌ Missões duplicadas ou perdidas

---

## 📊 Exemplo de Output Esperado

### Nave-Mãe (resumo):

```
[MissionManager] ✓ 10 missões na fila
...
[ML Server] ✓ M-001 → R-001
[ML Server] ✓ M-002 → R-002
[ML Server] ✓ M-003 → R-003
[ML Server] ✓ M-004 → R-004
[ML Server] ✓ M-005 → R-001
[ML Server] ✓ M-006 → R-002
[ML Server] ✓ M-007 → R-003
[ML Server] ✓ M-008 → R-004
[ML Server] ✓ M-009 → R-001
[ML Server] ✓ M-010 → R-002
...
[ML Server] ⚠️ ERRO: Sem missões disponíveis!
```

### Rovers (cada um individualmente):

```
[R-001] ✅ Missão M-001 COMPLETA!
[R-001] ✅ Missão M-005 COMPLETA!
[R-001] ⚠️ Missão M-009 ABORTADA (bateria baixa)!
[R-001] 🔋 Carregando bateria: 19% → 100%
[R-001] ❌ NACK recebido: NO_MISSIONS
```

---

## ⏱️ Tempo Estimado

Com configuração de teste (missões 30-60s, bateria acelerada):
- **Duração total: ~2-3 minutos**
  - 10 missões divididas por 4 rovers = ~2-3 missões/rover
  - Missões de 30-60s cada
  - Alguns ciclos de charging (~16s cada)

Com configuração de produção (missões 30-60min):
- **Duração total: ~2-4 horas**

---

## 🐛 Troubleshooting

### "NACK: ROVER_BUSY" logo após recharge
➡️ **Causa:** Rover não enviou MISSION_COMPLETE ao rejeitar missão
➡️ **Solução:** Já foi corrigido na versão atual

### Servidor não responde
➡️ **Causa:** Porta 5000 ocupada ou firewall
➡️ **Verificar:** `netstat -tulpn | grep 5000`

### Rovers não recebem missões
➡️ **Causa:** Nave-Mãe não está a correr
➡️ **Verificar:** Ver se terminal da Nave-Mãe mostra "ATIVO"

### Script launch_4_rovers.sh não abre terminais
➡️ **Causa:** Não estás a usar GNOME Terminal
➡️ **Solução:** Usa Método 1 (manual) ou adapta script para teu terminal

---

## ✅ Critérios de Sucesso

O teste é bem-sucedido se:

- ✅ Todos os 4 rovers conseguem pedir e executar missões
- ✅ As 10 missões são completadas/abortadas sem duplicação
- ✅ Servidor mantém estado correto de cada rover
- ✅ Não há crashes ou deadlocks
- ✅ Todos os rovers recebem `NO_MISSIONS` no final
- ✅ Bateria e charging funcionam independentemente para cada rover

---

## 📝 Análise de Resultados

Depois do teste, podes analisar:

### Quantitativo:
- Quantas missões cada rover completou?
- Quantas missões foram abortadas por bateria?
- Quantos ciclos de charging cada rover fez?
- Qual rover foi mais eficiente?

### Qualitativo:
- Houve colisões ou race conditions?
- O servidor distribuiu missões equitativamente?
- A fila esgotou como esperado?
- Os estados foram mantidos corretamente?

---

## 🚀 Próximos Passos

Após validar o teste multi-rover:

1. **Restaurar configuração de produção** (se necessário)
2. **Avançar para Fase 4:** TelemetryStream (TCP)
3. **Documentar resultados** do teste multi-rover
4. **Criar relatório final** da Fase 3 (MissionLink)
