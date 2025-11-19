#!/bin/bash

# Script de Teste Simplificado - Mais Robusto

set -e

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
NAVE_DIR="$PROJECT_ROOT/nave-mae"
ROVER_DIR="$PROJECT_ROOT/rover"

echo -e "${CYAN}========================================${NC}"
echo -e "${CYAN}  Teste Rápido do Sistema Completo${NC}"
echo -e "${CYAN}========================================${NC}"
echo ""

# Cleanup
pkill -f "ml_Server_binary.py" 2>/dev/null || true
pkill -f "telemetry_server_binary.py" 2>/dev/null || true
pkill -f "ml_Client_binary.py" 2>/dev/null || true
sleep 1

echo -e "${YELLOW}[1/5]${NC} Iniciando ML Server..."
cd "$NAVE_DIR"
python3 -u ml_Server_binary.py > /dev/null 2>&1 &
ML_PID=$!
sleep 5

if ps -p $ML_PID > /dev/null; then
    echo -e "${GREEN}✓${NC} ML Server rodando (PID: $ML_PID)"
else
    echo -e "${RED}✗${NC} ML Server falhou"
    exit 1
fi

echo -e "${YELLOW}[2/5]${NC} Iniciando TS Server..."
cd "$NAVE_DIR"
python3 -u telemetry_server_binary.py > /dev/null 2>&1 &
TS_PID=$!
sleep 3

if ps -p $TS_PID > /dev/null && nc -z localhost 5001 2>/dev/null; then
    echo -e "${GREEN}✓${NC} TS Server rodando (PID: $TS_PID)"
else
    echo -e "${RED}✗${NC} TS Server falhou"
    pkill -f "ml_Server_binary.py" 2>/dev/null || true
    exit 1
fi

echo -e "${YELLOW}[3/5]${NC} Iniciando Rover..."
cd "$ROVER_DIR"
timeout 30s python3 -u ml_Client_binary.py R-TEST 127.0.0.1 5000 5001 > /dev/null 2>&1 &
ROVER_PID=$!
sleep 3

if ps -p $ROVER_PID > /dev/null; then
    echo -e "${GREEN}✓${NC} Rover rodando (PID: $ROVER_PID)"
else
    echo -e "${RED}✗${NC} Rover falhou"
    pkill -f "ml_Server_binary.py" 2>/dev/null || true
    pkill -f "telemetry_server_binary.py" 2>/dev/null || true
    exit 1
fi

echo -e "${YELLOW}[4/5]${NC} Aguardando comunicação (15 segundos)..."
sleep 15

echo -e "${YELLOW}[5/5]${NC} Verificando processos..."
STILL_RUNNING=0

if ps -p $ML_PID > /dev/null; then
    echo -e "${GREEN}✓${NC} ML Server ainda ativo"
    ((STILL_RUNNING++))
fi

if ps -p $TS_PID > /dev/null; then
    echo -e "${GREEN}✓${NC} TS Server ainda ativo"
    ((STILL_RUNNING++))
fi

if ps -p $ROVER_PID > /dev/null; then
    echo -e "${GREEN}✓${NC} Rover ainda ativo"
    ((STILL_RUNNING++))
fi

echo ""
echo -e "${CYAN}========================================${NC}"

if [ $STILL_RUNNING -eq 3 ]; then
    echo -e "${GREEN}✅ SUCESSO! Todos os componentes funcionando!${NC}"
    echo ""
    echo "Componentes ativos:"
    echo "  - MissionLink Server (UDP 5000)"
    echo "  - TelemetryStream Server (TCP 5001)"
    echo "  - Rover R-TEST"
    echo ""
    echo "O sistema está operacional! ✅"
    RESULT=0
else
    echo -e "${RED}❌ FALHA! Alguns componentes pararam.${NC}"
    echo ""
    echo "Apenas $STILL_RUNNING/3 componentes ativos"
    RESULT=1
fi

echo -e "${CYAN}========================================${NC}"
echo ""

# Cleanup
echo -e "${YELLOW}Parando processos...${NC}"
pkill -f "ml_Server_binary.py" 2>/dev/null || true
pkill -f "telemetry_server_binary.py" 2>/dev/null || true
pkill -f "ml_Client_binary.py" 2>/dev/null || true

exit $RESULT
