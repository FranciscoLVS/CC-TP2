# Fase 1 - Checklist Final ✅

## Tarefas Concluídas

- [x] Estudo completo do enunciado
- [x] Decisão sobre topologia (1 Nave-Mãe, 1 Ground Control, 3 Satélites, 4 Rovers)
- [x] Criação da topologia no CORE
- [x] Configuração dos links (delay, loss, jitter, bandwidth)
- [x] Ligação entre satélites para redundância

## Tarefas Pendentes

### 1. Guardar Configuração do CORE
- [ ] No CORE: File → Save As feito
- [ ] Guardar como: `topologia.imn` feito
- [ ] Local: `/home/francisco0504/uni/5semestre/CC/Trabalho/core-config/topologia.imn` feito

### 2. Iniciar Sessão no CORE e Testar
- [ ] Clicar no botão "Start" no CORE
- [ ] Aguardar inicialização de todos os nós
- [ ] Anotar IPs atribuídos automaticamente

### 3. Testes de Conectividade (em cada nó)

**No Terminal de cada nó do CORE:**

```bash
# 1. Verificar IP do nó
ip addr

# 2. Testar ping para outros nós
ping -c 5 <IP_destino>

# 3. Verificar rota (traceroute)
traceroute <IP_destino>

# 4. Copiar script de teste para o nó
# (usar copy/paste no terminal do CORE)
```

**Ou executar o script automatizado:**
```bash
bash /home/francisco0504/uni/5semestre/CC/Trabalho/tests/test_connectivity.sh
```

### 4. Documentar Resultados dos Testes
- [ ] Atualizar `docs/ips.txt` com IPs reais
- [ ] Registar latências medidas
- [ ] Anotar qualquer problema encontrado

### 5. Preparar Ambiente de Desenvolvimento
- [ ] Instalar Python (se não instalado): `sudo apt install python3 python3-pip`
- [ ] Criar ambiente virtual: `python3 -m venv venv`
- [ ] Instalar bibliotecas básicas (próxima fase)

### 6. Documentação Final Fase 1
- [ ] Revisar `docs/topologia.md`
- [ ] Adicionar screenshots da topologia CORE (opcional)
- [ ] Criar diagrama visual mais detalhado (opcional)

---

## Comandos Rápidos para Testes

### A. Dentro do CORE (Terminal de cada nó):

```bash
# Nave-Mãe - testar alcance a todos
ping -c 3 10.0.0.2  # Ground Control
ping -c 3 10.0.2.1  # Rover-1
ping -c 3 10.0.2.2  # Rover-2
ping -c 3 10.0.2.3  # Rover-3

# Rover - testar caminho até Nave-Mãe
traceroute 10.0.0.1

# Verificar latência
ping -c 10 10.0.0.1 | tail -1
```

### B. Testar Perda de Pacotes:

```bash
# Enviar 100 pacotes e ver taxa de perda
ping -c 100 10.0.0.1 | grep "packet loss"
```

---

## Estrutura de Diretórios Criada

```
CC/Trabalho/
├── core-config/          # Guardar topologia.imn aqui
├── docs/                 # Documentação
│   ├── topologia.md     ✅
│   └── ips.txt          ✅
├── tests/                # Scripts de teste
│   └── test_connectivity.sh ✅
├── nave-mae/             # Código (Fase 3+)
├── rover/                # Código (Fase 3+)
├── ground-control/       # Código (Fase 3+)
├── Enunciado.md         ✅
└── prompt.txt           ✅
```

---

## Próximos Passos (Fase 2)

### Design dos Protocolos
1. Definir formato das mensagens MissionLink (ML)
2. Definir formato das mensagens TelemetryStream (TS)
3. Especificar mecanismos de controlo UDP:
   - Números de sequência
   - ACKs (confirmações)
   - Timeouts e retransmissão
   - Checksum/integridade
4. Criar diagramas de sequência
5. Definir API de Observação (endpoints REST ou WebSocket)

---

## Estado Atual

✅ **Fase 1: PRONTA PARA CONCLUSÃO**

Falta apenas:
1. Guardar topologia no CORE
2. Executar testes básicos de conectividade
3. Documentar IPs reais

**Tempo estimado:** 15-30 minutos

---

**Data:** 21 de Outubro de 2025  
**Próxima reunião de grupo:** [Definir data]
