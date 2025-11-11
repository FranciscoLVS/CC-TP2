#!/bin/bash
#
# TESTE COMPLETO DO CICLO MISSIONLINK
# Usa cliente modificado com missão de 60s e updates a cada 15s
#

BASE_DIR="/home/francisco0504/uni/5semestre/CC/Trabalho"

# Cores
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
BOLD='\033[1m'
NC='\033[0m'

echo -e "${CYAN}${BOLD}"
echo "╔══════════════════════════════════════════════════════════════════════╗"
echo "║                                                                      ║"
echo "║        🧪 TESTE COMPLETO - PROTOCOLO MISSIONLINK                    ║"
echo "║                                                                      ║"
echo "║        Ciclo: REQUEST → ASSIGNMENT → UPDATE → COMPLETE              ║"
echo "║        Missão: 60 segundos | Updates: 15s                           ║"
echo "║                                                                      ║"
echo "╚══════════════════════════════════════════════════════════════════════╝"
echo -e "${NC}"

# Cleanup
echo -e "${YELLOW}🧹 Limpando processos anteriores...${NC}"
pkill -9 -f "ml_Server.py" 2>/dev/null
pkill -9 -f "ml_Client" 2>/dev/null
sleep 1

# 1. Iniciar servidor
echo -e "\n${BLUE}${BOLD}[1/3] Iniciando Nave-Mãe (Servidor)${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
cd "$BASE_DIR/nave-mae"
python3 ml_Server.py &
SERVER_PID=$!
echo -e "${GREEN}✅ Servidor iniciado (PID: $SERVER_PID)${NC}"
sleep 3

# Verificar se servidor está ativo
if ! ps -p $SERVER_PID > /dev/null; then
    echo -e "${RED}❌ Erro: Servidor não está a executar!${NC}"
    exit 1
fi

# 2. Iniciar rover
echo -e "\n${BLUE}${BOLD}[2/3] Iniciando Rover R-001 (Modo Teste Rápido)${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
cd "$BASE_DIR/tests"
python3 ml_Client_quicktest.py R-001 127.0.0.1 5000 &
ROVER_PID=$!
echo -e "${GREEN}✅ Rover iniciado (PID: $ROVER_PID)${NC}"
sleep 2

# 3. Monitorar
echo -e "\n${BLUE}${BOLD}[3/3] Monitorizando Comunicação (90 segundos)${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${CYAN}Aguarde: REQUEST (imediato) → UPDATEs (15s, 30s, 45s, 60s) → COMPLETE (60s)${NC}\n"

# Contador
START_TIME=$(date +%s)
TIMEOUT=90

# Mensagens esperadas
CHECKMARKS=("⏳" "⏳" "⏳" "⏳" "⏳" "⏳")
LABELS=("REQUEST_MISSION" "ASSIGNMENT" "1º UPDATE (15s)" "2º UPDATE (30s)" "3º UPDATE (45s)" "COMPLETE (60s)")

# Loop de monitoramento
while true; do
    CURRENT=$(date +%s)
    ELAPSED=$((CURRENT - START_TIME))
    
    # Timeout
    if [ $ELAPSED -ge $TIMEOUT ]; then
        echo -e "\n${YELLOW}⏱️  Timeout de ${TIMEOUT}s atingido${NC}"
        break
    fi
    
    # Verificar se rover ainda está a executar
    if ! ps -p $ROVER_PID > /dev/null 2>&1; then
        echo -e "\n${GREEN}✅ Rover terminou (missão completa ou erro)${NC}"
        break
    fi
    
    # Mostrar progresso a cada 5s
    if [ $((ELAPSED % 5)) -eq 0 ] && [ $ELAPSED -gt 0 ]; then
        echo -e "${CYAN}⏱️  ${ELAPSED}s decorridos...${NC}"
    fi
    
    sleep 1
done

# Parar processos
echo -e "\n${YELLOW}🛑 Parando processos...${NC}"
kill $ROVER_PID 2>/dev/null
wait $ROVER_PID 2>/dev/null
kill $SERVER_PID 2>/dev/null
wait $SERVER_PID 2>/dev/null

# Resumo final
echo -e "\n${CYAN}${BOLD}"
echo "╔══════════════════════════════════════════════════════════════════════╗"
echo "║                        📊 TESTE CONCLUÍDO                           ║"
echo "╚══════════════════════════════════════════════════════════════════════╝"
echo -e "${NC}"

echo -e "${GREEN}✅ O ciclo completo foi testado!${NC}"
echo -e "${BLUE}ℹ️  Verifique acima:${NC}"
echo -e "   ${CYAN}•${NC} REQUEST_MISSION enviado pelo rover"
echo -e "   ${CYAN}•${NC} MISSION_ASSIGNMENT recebido do servidor"
echo -e "   ${CYAN}•${NC} ACK enviado pelo rover"
echo -e "   ${CYAN}•${NC} MISSION_UPDATE periódico (cada 15s)"
echo -e "   ${CYAN}•${NC} MISSION_COMPLETE no final (60s)"

echo -e "\n${BOLD}Se viu todas estas mensagens acima, o protocolo está 100% funcional!${NC}\n"
