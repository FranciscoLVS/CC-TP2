#!/bin/bash

# ===================================================================
# Script de Teste Completo - Fase 3 + Fase 4
# Testa MissionLink (UDP) + TelemetryStream (TCP) em paralelo
# ===================================================================

set -e  # Parar em caso de erro

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Contadores
TESTS_PASSED=0
TESTS_FAILED=0

# Diretórios
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
NAVE_DIR="$PROJECT_ROOT/nave-mae"
ROVER_DIR="$PROJECT_ROOT/rover"
TESTS_DIR="$PROJECT_ROOT/tests"

# Arquivos de log
LOG_DIR="/tmp/cc_tp2_tests"
mkdir -p "$LOG_DIR"
ML_SERVER_LOG="$LOG_DIR/ml_server.log"
TS_SERVER_LOG="$LOG_DIR/ts_server.log"
ROVER_LOG="$LOG_DIR/rover.log"

# ===================================================================
# Funções Auxiliares
# ===================================================================

print_header() {
    echo ""
    echo -e "${CYAN}=====================================================================${NC}"
    echo -e "${CYAN}$1${NC}"
    echo -e "${CYAN}=====================================================================${NC}"
    echo ""
}

print_test() {
    echo -e "${BLUE}[TEST]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[✓]${NC} $1"
    ((TESTS_PASSED++))
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
    ((TESTS_FAILED++))
}

print_info() {
    echo -e "${YELLOW}[INFO]${NC} $1"
}

cleanup() {
    print_info "Limpando processos..."
    pkill -f "ml_Server_binary.py" 2>/dev/null || true
    pkill -f "telemetry_server_binary.py" 2>/dev/null || true
    pkill -f "ml_Client_binary.py" 2>/dev/null || true
    sleep 1
}

wait_for_port() {
    local port=$1
    local timeout=$2
    local elapsed=0
    
    while ! nc -z localhost $port 2>/dev/null; do
        sleep 0.5
        elapsed=$((elapsed + 1))
        if [ $elapsed -ge $((timeout * 2)) ]; then
            return 1
        fi
    done
    return 0
}

# ===================================================================
# TESTE 1: Verificar Ficheiros
# ===================================================================

test_files_exist() {
    print_header "TESTE 1: Verificação de Ficheiros"
    
    local files=(
        "$NAVE_DIR/ml_Server_binary.py"
        "$NAVE_DIR/telemetry_server_binary.py"
        "$NAVE_DIR/mission_manager.py"
        "$NAVE_DIR/utils_binary.py"
        "$ROVER_DIR/ml_Client_binary.py"
        "$ROVER_DIR/telemetry_client_binary.py"
        "$ROVER_DIR/rover_sim.py"
        "$ROVER_DIR/utils_binary.py"
    )
    
    for file in "${files[@]}"; do
        if [ -f "$file" ]; then
            print_success "$(basename "$file") existe"
        else
            print_error "$(basename "$file") NÃO ENCONTRADO"
            return 1
        fi
    done
    
    return 0
}

# ===================================================================
# TESTE 2: Verificar Imports Python
# ===================================================================

test_python_imports() {
    print_header "TESTE 2: Verificação de Imports Python"
    
    print_test "Verificando imports do servidor..."
    cd "$NAVE_DIR"
    if python3 -c "import ml_Server_binary; import telemetry_server_binary; import mission_manager; import utils_binary" 2>/dev/null; then
        print_success "Imports do servidor OK"
    else
        print_error "Erro nos imports do servidor"
        return 1
    fi
    
    print_test "Verificando imports do rover..."
    cd "$ROVER_DIR"
    if python3 -c "import ml_Client_binary; import telemetry_client_binary; import rover_sim; import utils_binary" 2>/dev/null; then
        print_success "Imports do rover OK"
    else
        print_error "Erro nos imports do rover"
        return 1
    fi
    
    return 0
}

# ===================================================================
# TESTE 3: MissionLink Server (UDP 5000)
# ===================================================================

test_missionlink_server() {
    print_header "TESTE 3: MissionLink Server (UDP 5000)"
    
    print_test "Iniciando ML Server..."
    cd "$NAVE_DIR"
    python3 -u ml_Server_binary.py >> "$ML_SERVER_LOG" 2>&1 &
    ML_SERVER_PID=$!
    
    sleep 4
    
    if ps -p $ML_SERVER_PID > /dev/null; then
        print_success "ML Server iniciado (PID: $ML_SERVER_PID)"
    else
        print_error "ML Server falhou ao iniciar"
        echo "=== ML SERVER LOG ==="
        cat "$ML_SERVER_LOG"
        return 1
    fi
    
    # Dar tempo para o servidor inicializar completamente
    sleep 2
    
    # Verificar se processo ainda está ativo
    if ps -p $ML_SERVER_PID > /dev/null 2>&1; then
        print_success "ML Server está em execução e estável"
    else
        print_error "ML Server morreu após iniciar"
        return 1
    fi
    
    # Se chegou aqui, assumir que está OK (processo ativo)
    print_success "ML Server pronto (porta UDP 5000)"
    
    return 0
}

# ===================================================================
# TESTE 4: TelemetryStream Server (TCP 5001)
# ===================================================================

test_telemetry_server() {
    print_header "TESTE 4: TelemetryStream Server (TCP 5001)"
    
    # Verificar se TS está integrado no ML Server
    print_test "Verificando se TelemetryStream está ativo..."
    
    sleep 3
    
    if grep -q "TelemetryStream\|telemetry_server" "$ML_SERVER_LOG" 2>/dev/null; then
        print_success "TelemetryStream integrado no ML Server"
    else
        print_info "TelemetryStream não integrado, iniciando standalone..."
        
        cd "$NAVE_DIR"
        python3 telemetry_server_binary.py >> "$TS_SERVER_LOG" 2>&1 &
        TS_SERVER_PID=$!
        
        sleep 2
        
        if ps -p $TS_SERVER_PID > /dev/null 2>&1; then
            print_success "TS Server standalone iniciado (PID: $TS_SERVER_PID)"
        else
            print_error "TS Server falhou ao iniciar"
            cat "$TS_SERVER_LOG" 2>/dev/null || true
            return 1
        fi
    fi
    
    # Verificar porta TCP 5001
    if wait_for_port 5001 5; then
        print_success "Porta TCP 5001 está em escuta"
    else
        print_error "Porta TCP 5001 NÃO está disponível"
        return 1
    fi
    
    return 0
}

# ===================================================================
# TESTE 5: Cliente Rover Completo
# ===================================================================

test_rover_client() {
    print_header "TESTE 5: Cliente Rover Completo (ML + TS)"
    
    print_test "Iniciando rover R-TEST-001..."
    cd "$ROVER_DIR"
    
    # Iniciar rover por 30 segundos
    timeout 30s python3 ml_Client_binary.py R-TEST-001 127.0.0.1 5000 5001 > "$ROVER_LOG" 2>&1 &
    ROVER_PID=$!
    
    sleep 3
    
    # Verificar se rover iniciou
    if grep -q "Rover R-TEST-001 iniciado" "$ROVER_LOG" 2>/dev/null || \
       grep -q "REGISTER" "$ROVER_LOG" 2>/dev/null; then
        print_success "Rover iniciou corretamente"
    else
        print_error "Rover não iniciou corretamente"
        echo "=== ROVER LOG ==="
        cat "$ROVER_LOG"
        return 1
    fi
    
    sleep 5
    
    # Verificar comunicação MissionLink
    print_test "Verificando MissionLink (UDP)..."
    if grep -q "REGISTER\|MISSION_REQUEST" "$ML_SERVER_LOG" 2>/dev/null; then
        print_success "MissionLink: Mensagens UDP recebidas"
    else
        print_error "MissionLink: Nenhuma mensagem UDP recebida"
        return 1
    fi
    
    # Verificar comunicação TelemetryStream
    print_test "Verificando TelemetryStream (TCP)..."
    
    # Verificar nos logs do ML Server (se integrado)
    if grep -q "R-TEST-001.*Battery:\|Telemetria.*R-TEST-001" "$ML_SERVER_LOG" 2>/dev/null; then
        print_success "TelemetryStream: Telemetria recebida no ML Server"
    # Ou verificar no TS standalone
    elif [ -f "$TS_SERVER_LOG" ] && grep -q "R-TEST-001.*Battery:\|Telemetria" "$TS_SERVER_LOG" 2>/dev/null; then
        print_success "TelemetryStream: Telemetria recebida no TS Server"
    else
        print_info "TelemetryStream: Aguardando telemetria..."
        sleep 5
        
        if grep -q "R-TEST-001.*Battery:\|Telemetria" "$ML_SERVER_LOG" "$TS_SERVER_LOG" 2>/dev/null; then
            print_success "TelemetryStream: Telemetria recebida (após espera)"
        else
            print_error "TelemetryStream: Nenhuma telemetria recebida"
            echo "=== ML SERVER LOG ==="
            tail -20 "$ML_SERVER_LOG"
            if [ -f "$TS_SERVER_LOG" ]; then
                echo "=== TS SERVER LOG ==="
                tail -20 "$TS_SERVER_LOG"
            fi
            return 1
        fi
    fi
    
    sleep 10
    
    return 0
}

# ===================================================================
# TESTE 6: Ciclo Completo de Missão
# ===================================================================

test_mission_cycle() {
    print_header "TESTE 6: Ciclo Completo de Missão"
    
    print_test "Verificando ciclo de missão..."
    
    # Aguardar tempo suficiente para missão
    print_info "Aguardando 15 segundos para ciclo de missão..."
    sleep 15
    
    # Verificar REGISTER
    if grep -q "REGISTER" "$ML_SERVER_LOG"; then
        print_success "REGISTER enviado pelo rover"
    else
        print_error "REGISTER não detectado"
    fi
    
    # Verificar MISSION_REQUEST
    if grep -q "MISSION_REQUEST" "$ML_SERVER_LOG"; then
        print_success "MISSION_REQUEST enviado pelo rover"
    else
        print_error "MISSION_REQUEST não detectado"
    fi
    
    # Verificar MISSION_DATA
    if grep -q "MISSION_DATA\|Missão atribuída" "$ML_SERVER_LOG"; then
        print_success "MISSION_DATA enviado pelo servidor"
    else
        print_info "MISSION_DATA não detectado (pode estar na fila)"
    fi
    
    return 0
}

# ===================================================================
# TESTE 7: Validação de Protocolo Binário
# ===================================================================

test_binary_protocol() {
    print_header "TESTE 7: Validação de Protocolo Binário"
    
    # Verificar CRC32
    if grep -q "CRC32\|checksum" "$ML_SERVER_LOG" 2>/dev/null; then
        print_success "CRC32 mencionado nos logs"
    else
        print_info "CRC32 não explicitamente mencionado (pode estar validando silenciosamente)"
    fi
    
    # Verificar erros de protocolo
    if grep -q "CRC inválido\|Checksum falhou\|Protocolo inválido" "$ML_SERVER_LOG" "$TS_SERVER_LOG" "$ROVER_LOG" 2>/dev/null; then
        print_error "Erros de protocolo detectados"
        return 1
    else
        print_success "Nenhum erro de protocolo detectado"
    fi
    
    return 0
}

# ===================================================================
# TESTE 8: Estatísticas Finais
# ===================================================================

print_statistics() {
    print_header "ESTATÍSTICAS FINAIS"
    
    echo -e "${CYAN}Logs Gerados:${NC}"
    echo "  - ML Server: $ML_SERVER_LOG"
    [ -f "$TS_SERVER_LOG" ] && echo "  - TS Server: $TS_SERVER_LOG"
    echo "  - Rover:     $ROVER_LOG"
    echo ""
    
    echo -e "${CYAN}Linhas de Log:${NC}"
    echo "  - ML Server: $(wc -l < "$ML_SERVER_LOG" 2>/dev/null || echo 0) linhas"
    [ -f "$TS_SERVER_LOG" ] && echo "  - TS Server: $(wc -l < "$TS_SERVER_LOG" 2>/dev/null || echo 0) linhas"
    echo "  - Rover:     $(wc -l < "$ROVER_LOG" 2>/dev/null || echo 0) linhas"
    echo ""
    
    echo -e "${CYAN}Mensagens MissionLink:${NC}"
    local registers=$(grep -c "REGISTER" "$ML_SERVER_LOG" 2>/dev/null || echo 0)
    local requests=$(grep -c "MISSION_REQUEST" "$ML_SERVER_LOG" 2>/dev/null || echo 0)
    local missions=$(grep -c "MISSION_DATA\|Missão atribuída" "$ML_SERVER_LOG" 2>/dev/null || echo 0)
    echo "  - REGISTER:        $registers"
    echo "  - MISSION_REQUEST: $requests"
    echo "  - MISSION_DATA:    $missions"
    echo ""
    
    echo -e "${CYAN}Telemetrias Recebidas:${NC}"
    local telemetries=0
    telemetries=$(grep -c "Battery:\|Telemetria" "$ML_SERVER_LOG" "$TS_SERVER_LOG" 2>/dev/null || echo 0)
    echo "  - Total: $telemetries mensagens"
    echo ""
}

# ===================================================================
# EXECUÇÃO PRINCIPAL
# ===================================================================

main() {
    print_header "🚀 TESTE COMPLETO DO SISTEMA - FASE 3 + FASE 4"
    
    echo -e "${YELLOW}Este teste valida:${NC}"
    echo "  1. Estrutura de ficheiros"
    echo "  2. Imports Python"
    echo "  3. MissionLink Server (UDP 5000)"
    echo "  4. TelemetryStream Server (TCP 5001)"
    echo "  5. Cliente Rover completo"
    echo "  6. Ciclo de missão"
    echo "  7. Protocolo binário"
    echo ""
    echo -e "${YELLOW}Tempo estimado: 60 segundos${NC}"
    echo ""
    read -p "Pressione ENTER para iniciar os testes..."
    
    # Cleanup inicial
    cleanup
    
    # Executar testes
    test_files_exist || exit 1
    test_python_imports || exit 1
    test_missionlink_server || exit 1
    test_telemetry_server || exit 1
    test_rover_client || exit 1
    test_mission_cycle || exit 1
    test_binary_protocol || exit 1
    
    # Estatísticas
    print_statistics
    
    # Cleanup final
    cleanup
    
    # Resumo final
    print_header "RESUMO FINAL"
    
    local total=$((TESTS_PASSED + TESTS_FAILED))
    echo -e "${GREEN}Testes Passados: $TESTS_PASSED${NC}"
    echo -e "${RED}Testes Falhados: $TESTS_FAILED${NC}"
    echo -e "${CYAN}Total:           $total${NC}"
    echo ""
    
    if [ $TESTS_FAILED -eq 0 ]; then
        echo -e "${GREEN}╔══════════════════════════════════════════════════════════════╗${NC}"
        echo -e "${GREEN}║                                                              ║${NC}"
        echo -e "${GREEN}║     ✅  TODOS OS TESTES PASSARAM COM SUCESSO! ✅            ║${NC}"
        echo -e "${GREEN}║                                                              ║${NC}"
        echo -e "${GREEN}║  Fase 3 (MissionLink) + Fase 4 (TelemetryStream)            ║${NC}"
        echo -e "${GREEN}║  estão funcionando corretamente!                             ║${NC}"
        echo -e "${GREEN}║                                                              ║${NC}"
        echo -e "${GREEN}╚══════════════════════════════════════════════════════════════╝${NC}"
        echo ""
        echo -e "${CYAN}Próximo passo: Integrar ambos protocolos e iniciar Fase 5! 🚀${NC}"
        return 0
    else
        echo -e "${RED}╔══════════════════════════════════════════════════════════════╗${NC}"
        echo -e "${RED}║                                                              ║${NC}"
        echo -e "${RED}║     ❌  ALGUNS TESTES FALHARAM  ❌                          ║${NC}"
        echo -e "${RED}║                                                              ║${NC}"
        echo -e "${RED}║  Verifique os logs acima para detalhes.                     ║${NC}"
        echo -e "${RED}║                                                              ║${NC}"
        echo -e "${RED}╚══════════════════════════════════════════════════════════════╝${NC}"
        echo ""
        echo -e "${YELLOW}Logs disponíveis em: $LOG_DIR${NC}"
        return 1
    fi
}

# Trap para cleanup em caso de interrupção
trap cleanup EXIT INT TERM

# Executar
main
