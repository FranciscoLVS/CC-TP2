# 🚀 Início Rápido - Fase 3

**Como começar a implementação do MissionLink**

---

## 📖 Passo 1: Ler Documentação (5 min)

```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/docs
```

**Ler nesta ordem:**
1. `fase2_protocolos.md` - Entender como funciona o protocolo
2. `fase2_exemplos_codigo.md` - Ver o código completo

---

## ✅ Passo 2: Testar Funções Auxiliares (2 min)

**Nave-Mãe:**
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/nave-mae
python3 utils.py
```

**Rover:**
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/rover
python3 utils.py
```

**Resultado esperado:**
```
🧪 Testando funções auxiliares...

✅ Mensagem criada:
   {
     "type": "REQUEST_MISSION",
     "rover_id": "R-001",
     ...
   }

✅ Checksum válido: True
❌ Checksum inválido (esperado): True

✅ Testes concluídos!
```

---

## 💻 Passo 3: Criar Ficheiros de Implementação

### Opção A: Copiar código base completo

**Abrir `docs/fase2_exemplos_codigo.md` e copiar:**

1. **Código do servidor** → criar `nave-mae/ml_server.py`
2. **Código do cliente** → criar `rover/ml_client.py`

### Opção B: Pedir ao Copilot

```
"Cria o ficheiro nave-mae/ml_server.py com o código
do servidor MissionLink que está em fase2_exemplos_codigo.md"
```

```
"Cria o ficheiro rover/ml_client.py com o código
do cliente MissionLink que está em fase2_exemplos_codigo.md"
```

---

## 🧪 Passo 4: Testar Localmente

### Terminal 1 - Servidor (Nave-Mãe):
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/nave-mae
python3 ml_server.py
```

**Deves ver:**
```
[ML Server] Iniciado em 0.0.0.0:5000
[ML Server] Missão adicionada: M-001
[ML Server] Missão adicionada: M-002
[ML Server] A aguardar mensagens...
```

### Terminal 2 - Cliente (Rover):
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/rover
python3 ml_client.py
```

**Deves ver:**
```
[ML] Cliente iniciado: R-001 → 127.0.0.1
[ML] Enviado: REQUEST_MISSION (seq=1)
[ML] Recebido: MISSION_ASSIGNMENT (seq=1)
[ML] Enviado: ACK (seq=1)
[ML] Missão recebida: M-001

🎯 Missão: CAPTURE_IMAGE
   Área: {'x1': 100.0, 'y1': 200.0, ...}
   Duração: 1800s
```

---

## ✅ Passo 5: Validar Funcionamento

**Coisas a verificar:**

- [ ] Servidor recebe REQUEST_MISSION
- [ ] Servidor envia MISSION_ASSIGNMENT
- [ ] Cliente recebe missão e envia ACK
- [ ] Cliente envia MISSION_UPDATE periodicamente
- [ ] Servidor envia ACK para cada update
- [ ] Cliente envia MISSION_COMPLETE
- [ ] Servidor confirma com ACK final

---

## 🛰️ Passo 6: Testar no CORE (Opcional nesta fase)

**Apenas quando funcionamento local estiver OK!**

1. Abrir CORE e carregar topologia
2. Iniciar sessão
3. Copiar ficheiros para nós:
   ```bash
   # No terminal do nó Nave-Mãe no CORE
   python3 ml_server.py
   
   # No terminal do nó Rover no CORE
   python3 ml_client.py
   ```

---

## 🐛 Resolução de Problemas

### "Connection refused"
- Verificar se servidor está a correr
- Verificar IP correto (localhost = 127.0.0.1)
- Verificar porta (5000)

### "Timeout ao aguardar resposta"
- Servidor não está a responder
- Firewall a bloquear?
- IP/porta incorretos

### "Checksum inválido"
- Mensagem corrompida na rede
- Bug no cálculo do checksum
- Testar funções em `utils.py`

### "NACK recebido: ROVER_BUSY"
- Rover já tem missão ativa
- Aguardar conclusão ou reiniciar cliente

---

## 📚 Documentação de Apoio

| Preciso de... | Ver ficheiro... |
|--------------|-----------------|
| Estrutura das mensagens | `docs/fase2_protocolos.md` |
| Código completo | `docs/fase2_exemplos_codigo.md` |
| Funções auxiliares | `nave-mae/utils.py` ou `rover/utils.py` |
| Tipos de missões | `docs/fase1_definicoes.md` |
| IPs da topologia | `docs/ips.txt` |

---

## 🎯 Resultado Final Esperado

Após completar a Fase 3, deves ter:

- ✅ `nave-mae/ml_server.py` funcional
- ✅ `rover/ml_client.py` funcional  
- ✅ Comunicação UDP a funcionar
- ✅ Retransmissões automáticas
- ✅ Deteção de duplicados
- ✅ Checksums validados
- ✅ Missões atribuídas e completadas com sucesso

---

**Boa sorte! 🚀**
