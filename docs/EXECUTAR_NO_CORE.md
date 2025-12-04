# 🚀 Como Executar no CORE - Guia Rápido

**Trabalho Prático 2 - Comunicações por Computador**  
**Data:** Dezembro 2025

---

## ⚠️ Diferenças entre Localhost e CORE

### Localhost (Testes Locais):
- Todos os componentes no mesmo computador
- Nave-Mãe: `127.0.0.1` (localhost)
- Portas: ML=5000 (UDP), TS=6000 (TCP), API=8080 (HTTP)

### CORE (Simulação de Rede):
- Componentes em nós diferentes (VMs virtuais)
- Nave-Mãe: `10.0.5.21` ou `10.0.10.20` (IPs reais da topologia)
- Ground Control: `10.0.5.20`
- Rovers: `10.0.2.20`, `10.0.3.20`, `10.0.4.20`, `10.0.9.20`

---

## 📡 IPs da Topologia CORE

```
┌─────────────────────────────────────────────────────────────┐
│  Ground Control (n8)                                        │
│  IP: 10.0.5.20                                              │
│  Ligação direta à Nave-Mãe via 10.0.5.21                   │
└─────────────────────────────────────────────────────────────┘
                            │
                     [eth2: 10.0.5.21]
                            │
┌─────────────────────────────────────────────────────────────┐
│  Nave-Mãe / Mother-ship (n7)                                │
│  - eth0: 10.0.10.20 (para rovers via switch)               │
│  - eth2: 10.0.5.21  (para Ground Control - DIRETO)         │
│                                                             │
│  Serviços:                                                  │
│  - MissionLink (UDP): porta 5000                            │
│  - TelemetryStream (TCP): porta 6000                        │
│  - API HTTP: porta 8080                                     │
└─────────────────────────────────────────────────────────────┘
                     [eth0: 10.0.10.20]
                            │
                        [Switch n10]
                     /      |      \
            [Sat1] [Sat2] [Sat3]
               |      |      |
         [Rover1] [Rover2-3] [Rover4]
        10.0.2.20  10.0.3/4.20  10.0.9.20
```

---

## 🎯 Comandos para Executar no CORE

### 1️⃣ Iniciar Servidores na Nave-Mãe

**Clicar duas vezes no nó `Mother-ship (n7)` no CORE** para abrir terminal, depois:

```bash
# Navegar para o diretório do projeto
cd /path/to/CC/Trabalho/nave-mae

# Iniciar todos os servidores (ML + TS + API)
python3 start_all_servers.py

# Ou iniciar servidores individualmente:
python3 ml_Server_binary.py &
python3 telemetry_server_binary.py &
python3 api_server_http.py &
```

**Verificar que servidores estão a escutar:**
```bash
netstat -tuln | grep -E '5000|5001|8080'
# Deve mostrar:
# udp  0.0.0.0:5000  (MissionLink)
# tcp  0.0.0.0:6000  (TelemetryStream)
# tcp  0.0.0.0:8080  (API HTTP)
```

---

### 2️⃣ Iniciar Rovers

**Clicar duas vezes no nó `rover1 (n1)` no CORE**, depois:

```bash
cd /path/to/CC/Trabalho/rover

# Rover1 conecta à Nave-Mãe via 10.0.10.20
python3 ml_Client_binary.py R-001 10.0.10.20 5000 6000
```

**Para os outros rovers:**

```bash
# No nó rover2 (n2):
python3 ml_Client_binary.py R-002 10.0.10.20 5000 6000

# No nó rover3 (n3):
python3 ml_Client_binary.py R-003 10.0.10.20 5000 6000

# No nó rover4 (n4):
python3 ml_Client_binary.py R-004 10.0.10.20 5000 6000
```

---

### 3️⃣ Ground Control - Consultar API

**Clicar duas vezes no nó `Ground-Control (n8)` no CORE**, depois:

```bash
cd /path/to/CC/Trabalho/ground-control

# ⚠️ IMPORTANTE: Usar IP 10.0.5.21 (ligação direta Ground ↔ Nave-Mãe)
export API_HOST=10.0.5.21

# Ou passar diretamente com --host:
python3 gc_client_http.py --host 10.0.5.21 --status
python3 gc_client_http.py --host 10.0.5.21 --rovers
python3 gc_client_http.py --host 10.0.5.21 --telemetry R-001
python3 gc_client_http.py --host 10.0.5.21 --missions
```

**Alternativa: Definir variável de ambiente permanente:**
```bash
# Adicionar ao ~/.bashrc do nó Ground Control no CORE
echo 'export API_HOST=10.0.5.21' >> ~/.bashrc
source ~/.bashrc

# Agora pode usar sem --host:
python3 gc_client_http.py --status
python3 gc_client_http.py --rovers
```

---

## 🔍 Verificação de Conectividade

### Antes de Executar - Testar Rede

**No nó Ground Control (n8):**
```bash
# Ping à Nave-Mãe (deve funcionar - ligação direta)
ping -c 3 10.0.5.21

# Testar porta API HTTP
curl http://10.0.5.21:8080/status
# Deve retornar JSON com estado do sistema
```

**Num rover (ex: rover1):**
```bash
# Ping à Nave-Mãe (através de satélites)
ping -c 3 10.0.10.20

# Testar conectividade UDP (MissionLink)
nc -u -v 10.0.10.20 5000
# Deve mostrar: Connection succeeded

# Testar conectividade TCP (TelemetryStream)
nc -v 10.0.10.20 6000
# Deve mostrar: Connection succeeded
```

---

## ❌ Erros Comuns e Soluções

### Erro 1: `Connection refused` ao executar Ground Control

**Sintoma:**
```
HTTPConnectionPool(host='127.0.0.1', port=8080): Connection refused
```

**Causa:** Ground Control está a usar `127.0.0.1` (localhost) em vez do IP real da Nave-Mãe no CORE.

**Solução:**
```bash
# Opção 1: Usar --host
python3 gc_client_http.py --host 10.0.5.21 --status

# Opção 2: Definir variável de ambiente
export API_HOST=10.0.5.21
python3 gc_client_http.py --status
```

---

### Erro 2: Rover não conecta ao MissionLink

**Sintoma:**
```
[R-001] ❌ Falha após 5 tentativas
```

**Causa:** IP errado da Nave-Mãe ou servidores não estão a correr.

**Solução:**
```bash
# 1. Verificar IP correto (rovers usam 10.0.10.20, NÃO 10.0.5.21)
python3 ml_Client_binary.py R-001 10.0.10.20 5000 6000

# 2. Verificar se servidores estão ativos na Nave-Mãe
# (executar no nó Mother-ship)
ps aux | grep python
netstat -tuln | grep -E '5000|6000|8080'
```

---

### Erro 3: `No route to host` ou timeouts

**Causa:** Routing OSPF não convergiu ou link está em baixo.

**Solução:**
```bash
# Verificar rotas no rover
ip route show

# Deve mostrar rota default via satélite, ex:
# default via 10.0.2.1 dev eth0

# Verificar se satélite está alcançável
ping -c 3 10.0.2.1

# Verificar logs OSPF nos satélites (se necessário)
# (clicar no nó Satellite1/2/3)
vtysh -c "show ip ospf neighbor"
```

---

## 📊 Resumo - IPs a Usar

| Componente | Nó CORE | IP para Conectar | Portas |
|------------|---------|------------------|--------|
| **Nave-Mãe (Rovers)** | n7 | `10.0.10.20` | UDP 5000, TCP 6000 |
| **Nave-Mãe (Ground)** | n7 | `10.0.5.21` | HTTP 8080 |
| **Ground Control** | n8 | `10.0.5.20` | - |
| **Rover1** | n1 | `10.0.2.20` | - |
| **Rover2** | n2 | `10.0.3.20` | - |
| **Rover3** | n3 | `10.0.4.20` | - |
| **Rover4** | n4 | `10.0.9.20` | - |

---

## ✅ Checklist de Execução no CORE

- [ ] 1. Abrir topologia `CC_TP2.imn` no CORE
- [ ] 2. Iniciar simulação (botão Play ▶️)
- [ ] 3. Aguardar 10s para OSPF convergir
- [ ] 4. Abrir terminal da Nave-Mãe (n7)
- [ ] 5. Iniciar servidores: `python3 start_all_servers.py`
- [ ] 6. Verificar portas abertas: `netstat -tuln`
- [ ] 7. Abrir terminais dos rovers (n1, n2, n3, n4)
- [ ] 8. Iniciar rovers com IP `10.0.10.20`
- [ ] 9. Abrir terminal do Ground Control (n8)
- [ ] 10. Executar `gc_client_http.py --host 10.0.5.21 --status`
- [ ] 11. Verificar que rovers aparecem em `--rovers`
- [ ] 12. Consultar telemetria com `--telemetry R-001`

---

## 🎓 Notas Adicionais

### Diferença entre 10.0.10.20 e 10.0.5.21

A Nave-Mãe tem **2 interfaces de rede**:

1. **`eth0 → 10.0.10.20`**: Ligada ao switch (n10)
   - Usada pelos **rovers** para ML/TS
   - Comunicação via satélites (latência 150ms-200ms)
   - Sujeita a perda de pacotes

2. **`eth2 → 10.0.5.21`**: Ligação direta ao Ground Control
   - Usada pelo **Ground Control** para API HTTP
   - Sem intermediários (baixa latência ~5ms)
   - Ligação estável

### Porque não usar 127.0.0.1 no CORE?

No CORE, cada nó é uma **VM/namespace separado**. O `127.0.0.1` refere-se apenas ao próprio nó, não aos outros nós da topologia. Por isso, o Ground Control precisa do IP **real** da Nave-Mãe (`10.0.5.21`).

---

**Dúvidas?** Consultar:
- `docs/specs/TOPOLOGIA_REDE.md` - Especificação completa da topologia
- `RELATORIO_FINAL.md` - Documentação técnica do projeto
