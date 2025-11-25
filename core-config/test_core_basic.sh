#!/bin/bash
#
# test_core_basic.sh
# Teste básico de conectividade e funcionamento no CORE
#
# Executar DENTRO de um nó CORE após iniciar a sessão
#

# Configurar TERM para ambientes sem terminal completo (CORE)
export TERM=${TERM:-xterm}

# Cores
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

# IPs da topologia (conforme topologia CORE fornecida)
NAVE_MAE_IP="10.0.10.20"       # Nave-mãe no Switch
GROUND_CONTROL_IP="10.0.5.20"  # Ground Control
ROVER1_IP="10.0.2.20"          # Rover 1
ROVER2_IP="10.0.3.20"          # Rover 2
ROVER3_IP="10.0.4.20"          # Rover 3
ROVER4_IP="10.0.9.20"          # Rover 4

# Portas
ML_PORT=5000
TS_PORT=5001
API_PORT=8080

echo "════════════════════════════════════════════════════════════════"
echo "  🧪 TESTE BÁSICO - TOPOLOGIA CORE"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Função auxiliar
test_ping() {
    local name=$1
    local ip=$2
    
    if ping -c 2 -W 2 $ip > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC} $name ($ip) alcançável"
        return 0
    else
        echo -e "${RED}✗${NC} $name ($ip) não alcançável"
        return 1
    fi
}

test_port() {
    local name=$1
    local ip=$2
    local port=$3
    
    if nc -zv -w 2 $ip $port 2>&1 | grep -q succeeded; then
        echo -e "${GREEN}✓${NC} $name porta $port aberta"
        return 0
    else
        echo -e "${RED}✗${NC} $name porta $port fechada"
        return 1
    fi
}

# 1. Teste de Conectividade
echo -e "${YELLOW}[1/4] Testando Conectividade de Rede${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

test_ping "Nave-Mãe" $NAVE_MAE_IP
test_ping "Ground Control" $GROUND_CONTROL_IP
test_ping "Rover 1" $ROVER1_IP
test_ping "Rover 2" $ROVER2_IP

echo ""

# 2. Teste de Portas
echo -e "${YELLOW}[2/4] Testando Portas dos Servidores${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Verificar se netcat está disponível
if ! command -v nc &> /dev/null; then
    echo -e "${YELLOW}⚠${NC} netcat não instalado, pulando teste de portas"
    echo "   Instale com: apt-get install netcat"
else
    test_port "MissionLink (UDP)" $NAVE_MAE_IP $ML_PORT
    test_port "TelemetryStream (TCP)" $NAVE_MAE_IP $TS_PORT
    test_port "API Server (HTTP)" $NAVE_MAE_IP $API_PORT
fi

echo ""

# 3. Teste de API HTTP
echo -e "${YELLOW}[3/4] Testando API HTTP${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if command -v curl &> /dev/null; then
    if curl -s --connect-timeout 5 "http://$NAVE_MAE_IP:$API_PORT/status" > /dev/null; then
        echo -e "${GREEN}✓${NC} API /status respondendo"
    else
        echo -e "${RED}✗${NC} API /status não respondeu"
    fi
    
    if curl -s --connect-timeout 5 "http://$NAVE_MAE_IP:$API_PORT/rovers" > /dev/null; then
        echo -e "${GREEN}✓${NC} API /rovers respondendo"
    else
        echo -e "${RED}✗${NC} API /rovers não respondeu"
    fi
else
    echo -e "${YELLOW}⚠${NC} curl não instalado, pulando teste de API"
    echo "   Instale com: apt-get install curl"
fi

echo ""

# 4. Verificar Código Disponível
echo -e "${YELLOW}[4/4] Verificando Código${NC}"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

CODE_DIR="/tmp/cc-trabalho"

if [ -d "$CODE_DIR" ]; then
    echo -e "${GREEN}✓${NC} Código disponível em $CODE_DIR"
    
    # Verificar ficheiros principais
    [ -f "$CODE_DIR/nave-mae/start_all_servers.py" ] && echo -e "  ${GREEN}✓${NC} start_all_servers.py" || echo -e "  ${RED}✗${NC} start_all_servers.py"
    [ -f "$CODE_DIR/rover/ml_Client_binary.py" ] && echo -e "  ${GREEN}✓${NC} ml_Client_binary.py" || echo -e "  ${RED}✗${NC} ml_Client_binary.py"
    [ -f "$CODE_DIR/ground-control/gc_client_http.py" ] && echo -e "  ${GREEN}✓${NC} gc_client_http.py" || echo -e "  ${RED}✗${NC} gc_client_http.py"
else
    echo -e "${RED}✗${NC} Código não encontrado em $CODE_DIR"
    echo "   Execute primeiro: ./deploy_to_core.sh"
fi

echo ""
echo "════════════════════════════════════════════════════════════════"
echo "  Teste Concluído!"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "Próximos passos:"
echo "  1. Se portas fechadas: iniciar servidores na Nave-Mãe"
echo "  2. Se rovers não conectam: verificar IPs e logs"
echo "  3. Para monitoramento: usar Ground Control"
echo ""
