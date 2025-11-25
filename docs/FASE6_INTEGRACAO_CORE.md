# Fase 6: Integração e Testes no CORE

## ✅ Objetivo

Integrar todo o sistema desenvolvido (Fases 3-5) com a topologia CORE e realizar testes em diferentes cenários de rede.

---

## 📋 Estado Atual

### Ambiente de Desenvolvimento
- **Portátil Ubuntu**: Desenvolvimento e documentação
- **Desktop VM (xUbuntu)**: CORE instalado com topologia configurada
- **GitHub**: Repositório CC-TP2 para sincronização

### Componentes Prontos (Fases 3-5)
- ✅ **MissionLink (UDP)**: Protocolo binário para missões
- ✅ **TelemetryStream (TCP)**: Protocolo binário para telemetria
- ✅ **API Server (HTTP)**: REST API para observação
- ✅ **Ground Control (HTTP)**: Cliente CLI para monitorização
- ✅ **Rover Simulator**: Cliente completo com simulação

---

## 🎯 Plano de Execução

### Passo 1: Preparar VM CORE (Desktop)

#### 1.1 Clonar Repositório na VM
```bash
# Na VM xUbuntu com CORE
cd ~
git clone https://github.com/FranciscoLVS/CC-TP2.git
cd CC-TP2/CC/Trabalho
```

#### 1.2 Instalar Dependências
```bash
# Verificar Python 3
python3 --version

# Instalar biblioteca requests (para Ground Control)
pip3 install requests

# Verificar instalação
python3 -c "import requests; print('Requests OK')"
```

#### 1.3 Testar Localmente Antes do CORE
```bash
# Terminal 1: Iniciar servidores
cd nave-mae
python3 start_all_servers.py

# Terminal 2: Iniciar rover
cd rover
python3 ml_Client_binary.py R-TEST 127.0.0.1 5000 5001

# Terminal 3: Testar Ground Control
cd ground-control
python3 gc_client_http.py --status
python3 gc_client_http.py --rovers
python3 gc_client_http.py --missions
```

Se tudo funcionar localmente, está pronto para CORE! ✅

---

### Passo 2: Abrir e Configurar Topologia CORE

#### 2.1 Abrir CORE
```bash
# Na VM
sudo core-gui
```

#### 2.2 Carregar Topologia
```
File → Open → ~/CC-TP2/CC/Trabalho/core-config/topologia.imn
```

#### 2.3 Verificar Topologia
A topologia deve ter (no mínimo):
- **1 nó Nave-Mãe** (servidor ML, TS, API)
- **2+ nós Rovers** (clientes ML e TS)
- **1+ nós Satélites** (routers intermediários)
- **1 nó Ground Control** (cliente API)

#### 2.4 Configurar IPs (confirmar na topologia)
IPs conforme topologia CORE fornecida:
```
Nave-Mãe (Mother-ship):  10.0.10.20  (interface eth0 - Switch)
                           10.0.5.21   (interface eth2 - Ground Control)
Ground-Control:            10.0.5.20   (ligação direta à Nave-Mãe)
Rover-1 (rover1):          10.0.2.20   (via Satellite1)
Rover-2 (rover2):          10.0.3.20   (via Satellite2)
Rover-3 (rover3):          10.0.4.20   (via Satellite2)
Rover-4 (rover4):          10.0.9.20   (via Satelite3)
Satellite1:                10.0.10.1   (Switch) + 10.0.2.1 + 10.0.6.1
Satellite2:                10.0.10.2   (Switch) + 10.0.3.1 + 10.0.4.1 + 10.0.6.2 + 10.0.8.2
Satelite3:                 10.0.10.3   (Switch) + 10.0.8.1 + 10.0.9.1
```

---

### Passo 3: Copiar Código para os Nós CORE

#### 3.1 Iniciar Sessão CORE
```
Clicar no botão "Start" (▶️) no CORE
```

#### 3.2 Método 1: Copiar Via Diretório Compartilhado
```bash
# O CORE monta /tmp automaticamente
# Copiar código para /tmp
cp -r ~/CC-TP2/CC/Trabalho /tmp/cc-trabalho

# Em cada nó CORE, o código estará em /tmp/cc-trabalho
```

#### 3.3 Método 2: Usar core-manage (Recomendado)
```bash
# Criar script de deploy
cat > deploy_core.sh << 'EOF'
#!/bin/bash
# Deploy do código para nós CORE

# Diretório fonte
SRC="/home/usuario/CC-TP2/CC/Trabalho"

# Copiar para diretório acessível
sudo cp -r $SRC /tmp/cc-trabalho
sudo chmod -R 755 /tmp/cc-trabalho

echo "✓ Código copiado para /tmp/cc-trabalho"
echo "  Acessível em todos os nós CORE"
EOF

chmod +x deploy_core.sh
./deploy_core.sh
```

---

### Passo 4: Executar Componentes nos Nós CORE

#### 4.1 Nó Nave-Mãe
```bash
# Clicar duplo no nó Nave-Mãe → Terminal
cd /tmp/cc-trabalho/nave-mae
python3 start_all_servers.py

# Deve aparecer:
# [ML] Servidor UDP iniciado na porta 5000
# [TS] Servidor TCP iniciado na porta 5001
# [API] HTTP REST Server iniciado na porta 8080
```

#### 4.2 Nós Rovers
```bash
# Para cada nó Rover → Terminal
cd /tmp/cc-trabalho/rover

# Rover 1 (IP: 10.0.2.20)
python3 ml_Client_binary.py R-001 10.0.10.20 5000 5001

# Rover 2 (IP: 10.0.3.20)
python3 ml_Client_binary.py R-002 10.0.10.20 5000 5001

# Rover 3 (IP: 10.0.4.20)
python3 ml_Client_binary.py R-003 10.0.10.20 5000 5001

# Rover 4 (IP: 10.0.9.20)
python3 ml_Client_binary.py R-004 10.0.10.20 5000 5001

# Cada rover deve conectar e começar a enviar telemetria
```

#### 4.3 Nó Ground Control
```bash
# No nó Ground Control → Terminal
cd /tmp/cc-trabalho/ground-control

# Testar comandos
python3 gc_client_http.py --status
python3 gc_client_http.py --rovers
python3 gc_client_http.py --telemetry R-001
python3 gc_client_http.py --missions

# Monitoramento contínuo (criar script)
cat > monitor.sh << 'EOF'
#!/bin/bash
while true; do
    clear
    echo "═══════════════════════════════════════════"
    echo "  GROUND CONTROL - MONITORAMENTO"
    echo "═══════════════════════════════════════════"
    echo ""
    python3 gc_client_http.py --status
    echo ""
    python3 gc_client_http.py --rovers
    echo ""
    python3 gc_client_http.py --missions
    echo ""
    echo "Próxima atualização em 10 segundos..."
    sleep 10
done
EOF

chmod +x monitor.sh
./monitor.sh
```

---

### Passo 5: Cenários de Teste

#### 5.1 Teste Básico (Rede Ideal)
**Objetivo**: Validar funcionamento sem interferências

**Configuração**:
- Latência: 0ms
- Perda: 0%
- Bandwidth: ilimitado

**Testes**:
1. Iniciar 2 rovers
2. Verificar conexão MissionLink e TelemetryStream
3. Observar atribuição de missões
4. Monitorar telemetria em tempo real
5. Verificar Ground Control recebe dados

**Resultado esperado**: ✅ Sistema 100% funcional

---

#### 5.2 Teste com Latência (Rede Espacial Realista)
**Objetivo**: Simular atrasos de comunicação espacial

**Configuração**:
```bash
# Em cada link da topologia (clicar duplo no link)
Delay: 50ms (ida e volta = 100ms RTT)
Jitter: 10ms
```

**Testes**:
1. Medir tempo de resposta MissionLink (REQUEST → ASSIGN)
2. Verificar retransmissões UDP funcionam
3. Observar impacto na frequência de telemetria
4. Confirmar API HTTP continua funcional

**Métricas**:
- RTT médio: ~100ms
- Taxa de retransmissão: < 5%
- Missões completadas: 100%

---

#### 5.3 Teste com Perda de Pacotes
**Objetivo**: Validar robustez do protocolo UDP

**Configuração**:
```bash
# Nos links
Loss: 5%
Delay: 20ms
```

**Testes**:
1. Enviar 10 missões
2. Contar retransmissões UDP
3. Verificar que todas as missões são entregues
4. Confirmar telemetria TCP não perde dados

**Métricas**:
- Missões entregues: 10/10 (100%)
- Retransmissões: > 0 (mecanismo ativo)
- Telemetria TCP: sem perda

---

#### 5.4 Teste com Múltiplos Rovers
**Objetivo**: Validar escalabilidade

**Configuração**:
- 4 rovers simultâneos
- Latência: 30ms
- Perda: 2%

**Testes**:
1. Iniciar 4 rovers
2. Atribuir missões a todos
3. Monitorar telemetria de todos
4. Verificar não há colisões ou conflitos

**Métricas**:
- Rovers conectados: 4/4
- Missões ativas simultâneas: até 4
- CPU Nave-Mãe: < 50%
- Bandwidth: medir com `iftop`

---

#### 5.5 Teste de Reconexão
**Objetivo**: Validar recuperação após falhas

**Testes**:
1. Iniciar rover
2. Matar processo rover (`kill`)
3. Reiniciar rover
4. Verificar reconexão automática
5. Confirmar estado consistente

**Resultado esperado**: ✅ Rover reconecta e retoma operação

---

### Passo 6: Recolher Métricas e Logs

#### 6.1 Capturar Tráfego com Wireshark
```bash
# No nó Nave-Mãe
sudo tcpdump -i eth0 -w /tmp/capture_test1.pcap

# Ou usar Wireshark GUI
# Right-click em link → Start Wireshark
```

#### 6.2 Logs dos Componentes
```bash
# Redirecionar saída para ficheiros
cd /tmp/cc-trabalho/nave-mae
python3 start_all_servers.py > /tmp/nave-mae.log 2>&1 &

cd /tmp/cc-trabalho/rover
python3 ml_Client_binary.py R-001 10.0.10.20 5000 5001 > /tmp/rover-001.log 2>&1 &
```

#### 6.3 Métricas de Rede
```bash
# No CORE, ver estatísticas
# Session → Show Session Information

# Ou usar ferramentas dentro dos nós
netstat -s  # Estatísticas de protocolos
ss -s       # Resumo de sockets
ping 10.0.10.20 -c 100  # Latência e perda (de um rover para nave-mãe)
```

---

### Passo 7: Documentar Resultados

#### 7.1 Screenshots a Capturar
- [ ] Topologia CORE completa
- [ ] Terminais com servidores a correr
- [ ] Output do Ground Control
- [ ] Wireshark com tráfego ML (UDP) e TS (TCP)
- [ ] Logs mostrando missões atribuídas
- [ ] Telemetria em tempo real

#### 7.2 Dados a Incluir no Relatório
```markdown
### Teste 1: Rede Ideal
- **Configuração**: Sem latência/perda
- **Rovers**: 2
- **Duração**: 5 minutos
- **Resultados**:
  - Missões completadas: 8/8 (100%)
  - Telemetrias enviadas: 150
  - Erros: 0
  - Screenshot: test1_screenshot.png

### Teste 2: Com Latência 50ms
- **Configuração**: Delay 50ms, Jitter 10ms
- **Rovers**: 2
- **Resultados**:
  - RTT médio: 102ms
  - Retransmissões UDP: 3 (2% dos pacotes)
  - Impacto na performance: mínimo
  - Screenshot: test2_latency.png
```

---

## 🔧 Scripts Úteis

### Script de Teste Automatizado
```bash
# test_core_complete.sh
#!/bin/bash
# Teste completo na topologia CORE

NAVE_IP="10.0.10.20"  # IP da nave-mãe no Switch
ROVERS=("R-001" "R-002" "R-003" "R-004")

echo "═══════════════════════════════════════════"
echo "  TESTE COMPLETO - CORE TOPOLOGY"
echo "═══════════════════════════════════════════"

# 1. Testar conectividade
echo "1. Testando conectividade..."
ping -c 3 10.0.2.20 && echo "✓ Rover 1 alcançável" || echo "✗ Rover 1 inacessível"
ping -c 3 10.0.3.20 && echo "✓ Rover 2 alcançável" || echo "✗ Rover 2 inacessível"
ping -c 3 10.0.4.20 && echo "✓ Rover 3 alcançável" || echo "✗ Rover 3 inacessível"
ping -c 3 10.0.9.20 && echo "✓ Rover 4 alcançável" || echo "✗ Rover 4 inacessível"

# 2. Testar API
echo "2. Testando API HTTP..."
curl -s http://$NAVE_IP:8080/status > /dev/null && echo "✓ API OK" || echo "✗ API falhou"

# 3. Testar Ground Control
echo "3. Testando Ground Control..."
cd /tmp/cc-trabalho/ground-control
python3 gc_client_http.py --status | grep "mission_link" && echo "✓ GC funcional"

echo ""
echo "Teste concluído!"
```

### Script de Limpeza
```bash
# cleanup_core.sh
#!/bin/bash
# Limpar processos antigos

pkill -f "start_all_servers"
pkill -f "ml_Client_binary"
pkill -f "gc_client_http"

echo "✓ Processos limpos"
```

---

## 📊 Checklist de Testes

- [ ] Sistema funciona em localhost (pré-CORE)
- [ ] Topologia CORE carregada
- [ ] IPs configurados
- [ ] Código copiado para nós CORE
- [ ] Nave-Mãe inicia todos os servidores
- [ ] Rovers conectam via ML e TS
- [ ] Ground Control acede API
- [ ] Teste 1: Rede ideal (0ms, 0% perda)
- [ ] Teste 2: Com latência (50ms)
- [ ] Teste 3: Com perda (5%)
- [ ] Teste 4: 4 rovers simultâneos
- [ ] Teste 5: Reconexão após falha
- [ ] Capturas Wireshark realizadas
- [ ] Logs guardados
- [ ] Screenshots capturados
- [ ] Métricas documentadas

---

## 🚨 Troubleshooting

### Problema: "Connection refused" ao conectar rovers
**Solução**:
```bash
# Verificar se servidores estão a correr
netstat -tuln | grep 5000
netstat -tuln | grep 5001
netstat -tuln | grep 8080

# Verificar firewall
sudo iptables -L

# Testar conectividade (de um rover)
ping 10.0.10.20
```

### Problema: Código não está nos nós CORE
**Solução**:
```bash
# Copiar para /tmp (acessível em todos os nós)
cp -r ~/CC-TP2/CC/Trabalho /tmp/cc-trabalho

# Verificar em cada nó
ls /tmp/cc-trabalho
```

### Problema: "Import Error: No module named requests"
**Solução**:
```bash
# Instalar em cada nó que precisa
pip3 install requests

# Ou criar script de instalação
cat > /tmp/install_deps.sh << 'EOF'
#!/bin/bash
pip3 install requests
EOF
chmod +x /tmp/install_deps.sh

# Executar em cada nó
/tmp/install_deps.sh
```

### Problema: Perda de pacotes muito alta (>10%)
**Solução**:
- Reduzir perda nos links do CORE
- Aumentar timeout de retransmissão UDP
- Verificar se é sobrecarga de CPU

---

## 📚 Próximos Passos

Após completar Fase 6:
1. ✅ Consolidar todos os logs e métricas
2. ✅ Criar tabelas comparativas dos testes
3. ✅ Analisar capturas Wireshark
4. ✅ Escrever secção de resultados no relatório
5. ✅ Preparar apresentação (se necessário)

---

## 📖 Documentação Relacionada

- **Topologia**: `docs/topologia.md`
- **IPs**: `docs/ips.txt`
- **Fase 3**: `docs/FASE3_COMPLETA.md`
- **Fase 4**: `docs/FASE4_COMPLETA.md`
- **Fase 5**: `docs/FASE5_API_OBSERVACAO.md`

---

**Estado**: 🔄 Em Progresso  
**Data de início**: [Adicionar data]  
**Conclusão esperada**: [Adicionar data]
