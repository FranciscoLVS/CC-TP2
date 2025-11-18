# 📁 Estrutura do Projeto CC-TP2

## 🎯 Projeto Limpo e Compacto

Esta é a estrutura final do projeto após limpeza completa (18/11/2025).

```
CC/Trabalho/
│
├── 📄 README.md                          # Documentação principal
├── 📄 Enunciado.md                       # Enunciado do trabalho
├── 📄 CC-Enunciado-TP2-25-26_v1.pdf     # PDF oficial
├── 📄 .gitignore                         # Ignorar caches e temporários
│
├── 📁 nave-mae/                          # Servidor (Mothership)
│   ├── ml_Server_binary.py              # Servidor UDP MissionLink (binário)
│   ├── utils_binary.py                  # Encoding/decoding binário
│   └── mission_manager.py               # Gestão de missões
│
├── 📁 rover/                             # Cliente (Rover)
│   ├── ml_Client_binary.py              # Cliente UDP MissionLink (binário)
│   ├── utils_binary.py                  # Encoding/decoding binário
│   └── rover_sim.py                     # Simulador de rover
│
├── 📁 docs/                              # Documentação técnica
│   ├── PROTOCOLO_BINARIO_COMPLETO.md    # Especificação do protocolo
│   ├── COMO_TESTAR.md                   # Guia de testes
│   ├── TESTE_MULTI_ROVER.md             # Testes com múltiplos rovers
│   └── VALIDACAO_BATERIA.md             # Sistema de validação de bateria
│
├── 📁 tests/                             # Scripts de teste
│   ├── test_validation.sh               # Validação de encoding/decoding
│   ├── test_multi_rover.sh              # Teste automatizado multi-rover
│   └── launch_4_rovers.sh               # Launcher de 4 rovers
│
├── 📁 core-config/                       # Configuração CORE (placeholder)
│   ├── CC_TP2.imn                       # Topologia CORE
│   └── CC_TP2_old.imn                   # Topologia antiga (backup)
│
└── 📁 ground-control/                    # Interface Ground Control (placeholder)
    └── (vazio - Fase 5)
```

---

## 📊 Ficheiros Ativos (Essenciais)

### **Python (6 ficheiros)**
1. `nave-mae/ml_Server_binary.py` (329 linhas)
2. `nave-mae/utils_binary.py` (616 linhas)
3. `nave-mae/mission_manager.py` (423 linhas)
4. `rover/ml_Client_binary.py` (434 linhas)
5. `rover/utils_binary.py` (616 linhas)
6. `rover/rover_sim.py` (370 linhas)

**Total: ~2,788 linhas de código Python**

### **Documentação (4 ficheiros)**
1. `docs/PROTOCOLO_BINARIO_COMPLETO.md`
2. `docs/COMO_TESTAR.md`
3. `docs/TESTE_MULTI_ROVER.md`
4. `docs/VALIDACAO_BATERIA.md`

### **Scripts de Teste (3 ficheiros)**
1. `tests/test_validation.sh`
2. `tests/test_multi_rover.sh`
3. `tests/launch_4_rovers.sh`

---

## 🗑️ Ficheiros Removidos

### **Python Obsoleto (6 ficheiros)**
- ❌ `nave-mae/ml_Server.py` (versão JSON)
- ❌ `nave-mae/ml_Server_json_backup.py`
- ❌ `nave-mae/utils.py` (versão JSON)
- ❌ `rover/ml_Client.py` (versão JSON)
- ❌ `rover/ml_Client_json_backup.py`
- ❌ `rover/utils.py` (versão JSON)

### **Documentação Obsoleta (14 ficheiros + 3 pastas)**
- ❌ `docs/BATERIA_INFO.md`
- ❌ `docs/CONTROLO_ERROS_UDP.md`
- ❌ `docs/CONVERSAO_JSON_BINARIO.md`
- ❌ `docs/ESTADO_ATUAL.md`
- ❌ `docs/GUIA_RAPIDO_BINARIO.md`
- ❌ `docs/ORGANIZACAO_PROJETO.md`
- ❌ `docs/PROTOCOLO_BINARIO.md` (versão antiga)
- ❌ `docs/fase1_definicoes.md`
- ❌ `docs/fase2_*.md` (3 ficheiros)
- ❌ `docs/funcionalidades_avancadas.md`
- ❌ `docs/ips.txt`
- ❌ `docs/topologia.md`
- ❌ `docs/fase1/`, `docs/fase2/`, `docs/fase3/` (pastas de rascunhos)

### **Scripts de Teste Obsoletos (5 ficheiros)**
- ❌ `tests/ml_Client_quicktest.py`
- ❌ `tests/run_full_test.sh`
- ❌ `tests/test_binary.sh`
- ❌ `tests/test_connectivity.sh`
- ❌ `tests/test_quick.sh`

### **Markdown Temporários Raiz (5 ficheiros)**
- ❌ `ANALISE_IPS_TOPOLOGIA.md`
- ❌ `CORRECOES_IPS_IMPLEMENTADOS.md`
- ❌ `CORRECOES_TOPOLOGIA.md`
- ❌ `TEMPERATURA_IMPLEMENTADA.md`
- ❌ `VELOCIDADE_IMPLEMENTADA.md`

### **Caches Python (2 pastas)**
- ❌ `nave-mae/__pycache__/`
- ❌ `rover/__pycache__/`

**Total Removido: ~33 ficheiros + 5 pastas**

---

## ✅ Estado Atual

### **Fase 3 - MissionLink (UDP) - COMPLETA**
- ✅ Protocolo binário implementado (struct + CRC32)
- ✅ Servidor UDP (porta 5000)
- ✅ Cliente UDP com reliability (ACK/NACK)
- ✅ Gestão de missões (10 iniciais, 4 tipos)
- ✅ Validação preventiva de bateria
- ✅ Suporte multi-rover (testado com 4)
- ✅ Documentação completa
- ✅ Scripts de teste automatizados

### **Próximas Fases (Placeholder)**
- ⏳ Fase 4: TelemetryStream (TCP) - não iniciada
- ⏳ Fase 5: Observation API + Ground Control - não iniciada
- ⏳ Fase 6: Integração CORE - core-config/ preparado
- ⏳ Fase 7: Testes finais e documentação

---

## 🎯 Benefícios da Limpeza

1. **Redução de Complexidade**
   - Menos ficheiros para manter
   - Mais fácil de navegar
   - Código focado apenas na solução final

2. **Clareza**
   - Apenas versão binária (a correta)
   - Documentação consolidada
   - Scripts essenciais

3. **Manutenibilidade**
   - Menos código para debugar
   - Estrutura clara e lógica
   - Fácil de entender para novos membros

4. **Performance Git**
   - Commits mais rápidos
   - Menos conflitos potenciais
   - Histórico mais limpo

---

## 📝 Notas

- **core-config/** mantido como placeholder para Fase 6 (integração CORE)
- **ground-control/** mantido como placeholder para Fase 5
- Todos os ficheiros Python compilados (`.pyc`, `__pycache__/`) são ignorados pelo `.gitignore`
- Versões JSON removidas completamente (projeto usa apenas binário)
- Documentação consolidada em 4 ficheiros principais

---

**Última atualização:** 18 de Novembro de 2025  
**Estado:** Projeto limpo e compacto, pronto para desenvolvimento das próximas fases
