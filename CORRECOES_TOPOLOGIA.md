# Correções de Inconsistências - Topologia Switch

**Data:** 11 de Novembro de 2025

## Resumo das Alterações

Foram identificadas e corrigidas todas as inconsistências relacionadas com a nova topologia baseada em switch central.

---

## 1. ✅ docs/topologia.md

### Alterações:
- **Diagrama atualizado** (secção 1.1): Agora mostra corretamente **4 rovers** (R-1, R-2, R-3, R-4) com IPs 10.0.2.11-14
- **Malha de satélites visível**: Adicionado diagrama ASCII mostrando ligações Sat-1↔Sat-2, Sat-1↔Sat-3, Sat-2↔Sat-3
- **Tabela 2.1 (Hosts)**: IPs atualizados para 10.0.2.11-14, adicionada coluna "Satélite Associado"
- **Tabela 2.2 (Routers)**: Satélites agora mostram IPs no switch (10.0.1.11-13) e interfaces de malha
- **Tabela 3.1 (Links)**: Adicionados links do switch e ligações da malha satélite

---

## 2. ✅ tests/test_connectivity.sh

### Alterações:
- **IPs corrigidos**:
  - SAT1: 10.0.1.1 → **10.0.1.11**
  - SAT2: 10.0.1.2 → **10.0.1.12**
  - SAT3: **(novo)** → **10.0.1.13**
  - ROVER1: 10.0.2.1 → **10.0.2.11**
  - ROVER2: 10.0.2.2 → **10.0.2.12**
  - ROVER3: 10.0.2.3 → **10.0.2.13**
  - ROVER4: **(novo)** → **10.0.2.14**

- **Menu atualizado**: Agora inclui opções 6 (Rover-4), 7-9 (Satélite 1-3), 10 (Teste completo)
- **Testes atualizados**: Cada nó testa agora todos os vizinhos corretos incluindo o 4º rover e 3º satélite

---

## 3. ✅ docs/fase1/FASE1_CHECKLIST.md

### Alterações:
- Linha 6: "2 Satélites, 3 Rovers" → **"3 Satélites, 4 Rovers"**

---

## 4. ✅ core-config/CC_TP2.imn (REESCRITO)

### Nova Topologia CORE:
- **Switch Central** (n10, tipo hub): Interconecta nave-mãe e satélites
- **4 Rovers** (n1-n4): IPs 10.0.2.11-14
  - Rover-1 e Rover-4 conectados a Satelite-1
  - Rover-2 conectado a Satelite-2  
  - Rover-3 conectado a Satelite-3
- **3 Satélites** (n7-n9, tipo router): IPs 10.0.1.11-13 no switch
  - Malha completa: links l10 (Sat1↔Sat2), l11 (Sat1↔Sat3), l12 (Sat2↔Sat3)
  - Parâmetros: 50ms delay, 8ms jitter, 1% loss, 20Mbps
- **Nave-Mãe** (n6): 2 interfaces
  - eth0: 10.0.0.1/24 (Ground Control)
  - eth1: 10.0.1.1/24 (Switch Central)
- **Ground Control** (n5): 10.0.0.2/24

### Links Configurados:
| Link | Delay | Jitter | Loss | Bandwidth |
|------|-------|--------|------|-----------|
| Ground↔Nave | 30ms | 5ms | 0.5% | 100Mbps |
| Nave↔Switch | 10ms | 2ms | 0.1% | 1000Mbps |
| Switch↔Sat (×3) | 150ms | 10ms | 3% | 50Mbps |
| Sat↔Sat (×3 malha) | 50ms | 8ms | 1% | 20Mbps |
| Sat↔Rover (×4) | 100ms | 15ms | 5% | 10Mbps |

**Ficheiro antigo:** Guardado como `CC_TP2_old.imn`

---

## 5. ✅ README.md

### Verificação:
- ✅ Linha 169: Menciona corretamente "3 Satélites (routers em malha)"
- ✅ Linha 172: Lista "4 Rovers (clientes)"
- ✅ Nenhuma inconsistência encontrada

---

## Ficheiros Não Modificados (OK)

### Código Python:
- ✅ `nave-mae/ml_Server.py`: Já aceita HOST/PORT via CLI (modificado anteriormente)
- ✅ `mission_manager.py`, `utils.py`: Usam "R-001", "R-002" apenas em exemplos/testes
- ✅ `ml_Client.py`: Aceita qualquer rover_id como argumento
- ✅ Scripts de teste: Usam "R-001" como exemplo mas funcionam com qualquer ID

---

## Validação Final

### Topologia Confirmada:
- ✅ 1 Nave-Mãe (2 IPs: 10.0.0.1 + 10.0.1.1)
- ✅ 1 Ground Control (10.0.0.2)
- ✅ 1 Switch Central (hub)
- ✅ 3 Satélites em malha (10.0.1.11-13)
- ✅ 4 Rovers (10.0.2.11-14)
- ✅ Constraint: Cada rover liga a no máximo 1 satélite

### Comandos para Iniciar Servidor:
```bash
# Opção 1: Bind em todas as interfaces (desenvolvimento)
python3 ml_Server.py

# Opção 2: Bind no IP do switch (produção CORE)
python3 ml_Server.py 10.0.1.1 5000

# Opção 3: Bind apenas na porta custom
python3 ml_Server.py 5001
```

---

## Próximos Passos

1. **Testar no CORE**:
   ```bash
   # Abrir CORE
   sudo core-gui
   
   # Carregar: File → Open → core-config/CC_TP2.imn
   # Iniciar sessão: Botão "Start"
   ```

2. **Validar conectividade**:
   ```bash
   # Em cada nó CORE, executar:
   bash /home/francisco0504/uni/5semestre/CC/Trabalho/tests/test_connectivity.sh
   ```

3. **Executar testes completos** com 4 rovers simultâneos

---

**Status:** ✅ Todas as inconsistências corrigidas  
**Última atualização:** 11 de Novembro de 2025
