#!/bin/bash

# ===================================================================
# DEMONSTRAÇÃO VISUAL: MissionLink (UDP) + TelemetryStream (TCP)
# ===================================================================

GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${CYAN}╔══════════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║                                                              ║${NC}"
echo -e "${CYAN}║     DEMONSTRAÇÃO: MissionLink + TelemetryStream             ║${NC}"
echo -e "${CYAN}║                                                              ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════════════╝${NC}"
echo ""

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo -e "${YELLOW}📋 INSTRUÇÕES:${NC}"
echo ""
echo "Este script vai iniciar:"
echo "  1. MissionLink Server (UDP 5000)"
echo "  2. TelemetryStream Server (TCP 5001)"
echo "  3. 1 Rover conectado a AMBOS"
echo ""
echo "Você verá:"
echo "  ✅ MissionLink: REQUEST_MISSION → MISSION_DATA → Execução"
echo "  ✅ TelemetryStream: Telemetria a cada 2 segundos"
echo ""
read -p "Pressione ENTER para iniciar..."

# Cleanup
echo ""
echo -e "${YELLOW}🧹 Limpando processos anteriores...${NC}"
pkill -f "ml_Server_binary.py" 2>/dev/null || true
pkill -f "telemetry_server_binary.py" 2>/dev/null || true
pkill -f "ml_Client_binary.py" 2>/dev/null || true
sleep 2

# Criar arquivos de log
LOG_DIR="/tmp/cc_demo"
mkdir -p "$LOG_DIR"
ML_LOG="$LOG_DIR/ml_server.log"
TS_LOG="$LOG_DIR/ts_server.log"
ROVER_LOG="$LOG_DIR/rover.log"

# Iniciar ML Server
echo -e "${YELLOW}[1/3]${NC} Iniciando MissionLink Server (UDP 5000)..."
cd "$PROJECT_ROOT/nave-mae"
python3 -u ml_Server_binary.py > "$ML_LOG" 2>&1 &
ML_PID=$!
sleep 4

if ps -p $ML_PID > /dev/null; then
    echo -e "${GREEN}      ✓ ML Server rodando (PID: $ML_PID)${NC}"
else
    echo -e "${RED}      ✗ ML Server falhou!${NC}"
    exit 1
fi

# Iniciar TS Server
echo -e "${YELLOW}[2/3]${NC} Iniciando TelemetryStream Server (TCP 5001)..."
cd "$PROJECT_ROOT/nave-mae"
python3 -u telemetry_server_binary.py > "$TS_LOG" 2>&1 &
TS_PID=$!
sleep 3

if ps -p $TS_PID > /dev/null; then
    echo -e "${GREEN}      ✓ TS Server rodando (PID: $TS_PID)${NC}"
else
    echo -e "${RED}      ✗ TS Server falhou!${NC}"
    pkill -f "ml_Server_binary.py"
    exit 1
fi

# Iniciar Rover
echo -e "${YELLOW}[3/3]${NC} Iniciando Rover R-DEMO..."
cd "$PROJECT_ROOT/rover"
python3 -u ml_Client_binary.py R-DEMO 127.0.0.1 5000 5001 > "$ROVER_LOG" 2>&1 &
ROVER_PID=$!
sleep 3

if ps -p $ROVER_PID > /dev/null; then
    echo -e "${GREEN}      ✓ Rover rodando (PID: $ROVER_PID)${NC}"
else
    echo -e "${RED}      ✗ Rover falhou!${NC}"
    pkill -f "ml_Server_binary.py"
    pkill -f "telemetry_server_binary.py"
    exit 1
fi

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║                 SISTEMA ATIVO!                               ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${GREEN}✅ MissionLink Server:${NC} UDP porta 5000 (PID: $ML_PID)"
echo -e "${GREEN}✅ TelemetryStream Server:${NC} TCP porta 5001 (PID: $TS_PID)"
echo -e "${GREEN}✅ Rover R-DEMO:${NC} Conectado (PID: $ROVER_PID)"
echo ""
echo -e "${YELLOW}📊 Monitorando por 60 segundos (garantir pelo menos 1 missão completa)...${NC}"
echo ""

# Monitorar logs em tempo real
for i in {1..60}; do
    echo -e "${CYAN}━━━━━━━━━━━━━━━━━━━ Segundo $i/60 ━━━━━━━━━━━━━━━━━━━${NC}"
    
    # Últimas linhas do ML Server
    if [ -s "$ML_LOG" ]; then
        echo -e "${YELLOW}[ML Server]${NC}"
        tail -3 "$ML_LOG" 2>/dev/null | grep -v "^$" || echo "  (aguardando mensagens...)"
    fi
    
    # Últimas linhas do TS Server
    if [ -s "$TS_LOG" ]; then
        echo -e "${YELLOW}[TS Server]${NC}"
        tail -2 "$TS_LOG" 2>/dev/null | grep -v "^$" || echo "  (aguardando telemetria...)"
    fi
    
    # Últimas linhas do Rover
    if [ -s "$ROVER_LOG" ]; then
        echo -e "${YELLOW}[Rover]${NC}"
        tail -2 "$ROVER_LOG" 2>/dev/null | grep -v "^$" || echo "  (inicializando...)"
    fi
    
    echo ""
    sleep 1
done

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║                    ESTATÍSTICAS                              ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Contar mensagens ML
ML_REQUESTS=$(grep -c "REQUEST_MISSION" "$ML_LOG" 2>/dev/null || echo 0)
ML_ASSIGNMENTS=$(grep -c "\[ML Server\] ✓ M-.*→" "$ML_LOG" 2>/dev/null || echo 0)
ML_COMPLETES=$(grep -c "🏁 MISSION_COMPLETE" "$ML_LOG" 2>/dev/null || echo 0)

echo -e "${GREEN}MissionLink (UDP):${NC}"
echo "  └─ REQUEST_MISSION: $ML_REQUESTS"
echo "  └─ MISSION_ASSIGNMENT: $ML_ASSIGNMENTS"
echo "  └─ MISSION_COMPLETE: $ML_COMPLETES"
echo ""

# Contar telemetrias
TS_COUNT=$(grep -c "Battery:\|Telemetria\|📊" "$TS_LOG" 2>/dev/null || echo 0)

echo -e "${GREEN}TelemetryStream (TCP):${NC}"
echo "  └─ Telemetrias recebidas: $TS_COUNT"
echo ""

# Verificar processos ainda ativos
STILL_RUNNING=0
[ ps -p $ML_PID > /dev/null 2>&1 ] && ((STILL_RUNNING++))
[ ps -p $TS_PID > /dev/null 2>&1 ] && ((STILL_RUNNING++))
[ ps -p $ROVER_PID > /dev/null 2>&1 ] && ((STILL_RUNNING++))

echo -e "${GREEN}Processos ativos:${NC} $STILL_RUNNING/3"
echo ""

# Resultado final
if [ $ML_REQUESTS -gt 0 ] && [ $TS_COUNT -gt 0 ]; then
    echo -e "${GREEN}╔══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║                                                              ║${NC}"
    echo -e "${GREEN}║     ✅ SUCESSO! ML + TS FUNCIONANDO PERFEITAMENTE! ✅       ║${NC}"
    echo -e "${GREEN}║                                                              ║${NC}"
    echo -e "${GREEN}╚══════════════════════════════════════════════════════════════╝${NC}"
    RESULT=0
elif [ $ML_REQUESTS -gt 0 ]; then
    echo -e "${YELLOW}╔══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${YELLOW}║                                                              ║${NC}"
    echo -e "${YELLOW}║     ⚠️  ML funciona, mas TS não recebeu telemetria          ║${NC}"
    echo -e "${YELLOW}║                                                              ║${NC}"
    echo -e "${YELLOW}╚══════════════════════════════════════════════════════════════╝${NC}"
    RESULT=1
else
    echo -e "${RED}╔══════════════════════════════════════════════════════════════╗${NC}"
    echo -e "${RED}║                                                              ║${NC}"
    echo -e "${RED}║     ❌ Nenhuma comunicação detectada                        ║${NC}"
    echo -e "${RED}║                                                              ║${NC}"
    echo -e "${RED}╚══════════════════════════════════════════════════════════════╝${NC}"
    RESULT=1
fi

echo ""
echo -e "${YELLOW}📁 Logs salvos em:${NC}"
echo "   $LOG_DIR/"
echo ""

# Cleanup
echo -e "${YELLOW}🧹 Parando processos...${NC}"
pkill -f "ml_Server_binary.py" 2>/dev/null || true
pkill -f "telemetry_server_binary.py" 2>/dev/null || true
pkill -f "ml_Client_binary.py" 2>/dev/null || true

echo ""
echo -e "${CYAN}Demonstração concluída!${NC}"
echo ""

exit $RESULT
