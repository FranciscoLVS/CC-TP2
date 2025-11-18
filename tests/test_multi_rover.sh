#!/bin/bash

# ============================================================================
# Script de Teste Multi-Rover
# ============================================================================
# Lança 4 rovers em paralelo para testar comportamento concorrente
# Cada rover compete pelas 10 missões disponíveis
# ============================================================================

set -e

NAVE_HOST="127.0.0.1"
NAVE_PORT="5000"
ROVER_DIR="/home/francisco0504/uni/5semestre/CC/Trabalho/rover"

echo "========================================================================"
echo "🚀 TESTE MULTI-ROVER (4 ROVERS EM PARALELO)"
echo "========================================================================"
echo "Nave-Mãe: ${NAVE_HOST}:${NAVE_PORT}"
echo "Rovers: R-001, R-002, R-003, R-004"
echo "Missões disponíveis: 10"
echo "Comportamento esperado:"
echo "  - 10 missões distribuídas entre 4 rovers"
echo "  - Concorrência gerida pelo servidor"
echo "  - Termina quando fila esgota (NACK: NO_MISSIONS)"
echo "========================================================================"
echo ""

# Verifica se o servidor está a correr
echo "🔍 A verificar se Nave-Mãe está ativa..."
if ! nc -z ${NAVE_HOST} ${NAVE_PORT} 2>/dev/null; then
    echo "❌ ERRO: Nave-Mãe não está a responder em ${NAVE_HOST}:${NAVE_PORT}"
    echo "   Execute primeiro: cd nave-mae && python3 ml_Server_binary.py"
    exit 1
fi
echo "✅ Nave-Mãe ativa em ${NAVE_HOST}:${NAVE_PORT}"
echo ""

# Criar diretório para logs
LOG_DIR="/tmp/cc_multi_rover_test_$(date +%Y%m%d_%H%M%S)"
mkdir -p ${LOG_DIR}
echo "📁 Logs em: ${LOG_DIR}"
echo ""

# Função para lançar rover
launch_rover() {
    local rover_id=$1
    local log_file="${LOG_DIR}/${rover_id}.log"
    
    echo "🤖 Lançando ${rover_id}..."
    cd ${ROVER_DIR}
    python3 ml_Client_binary.py ${rover_id} ${NAVE_HOST} ${NAVE_PORT} > ${log_file} 2>&1 &
    local pid=$!
    echo "   PID: ${pid} | Log: ${log_file}"
    echo ${pid} >> ${LOG_DIR}/pids.txt
}

# Lançar os 4 rovers
echo "🚀 A lançar rovers..."
launch_rover "R-001"
sleep 0.5  # Pequeno delay para evitar colisão inicial
launch_rover "R-002"
sleep 0.5
launch_rover "R-003"
sleep 0.5
launch_rover "R-004"
echo ""

echo "✅ 4 rovers ativos!"
echo ""
echo "========================================================================"
echo "📊 MONITORIZAÇÃO EM TEMPO REAL"
echo "========================================================================"
echo "Pressione Ctrl+C para parar todos os rovers"
echo ""

# Função para parar todos os rovers
cleanup() {
    echo ""
    echo "🛑 A parar rovers..."
    if [ -f ${LOG_DIR}/pids.txt ]; then
        while read pid; do
            kill ${pid} 2>/dev/null || true
        done < ${LOG_DIR}/pids.txt
    fi
    echo ""
    echo "========================================================================"
    echo "📊 RESUMO DO TESTE"
    echo "========================================================================"
    
    for rover in R-001 R-002 R-003 R-004; do
        log_file="${LOG_DIR}/${rover}.log"
        if [ -f ${log_file} ]; then
            completed=$(grep -c "✅ Missão .* COMPLETA!" ${log_file} 2>/dev/null || echo 0)
            aborted=$(grep -c "⚠️ Missão .* ABORTADA" ${log_file} 2>/dev/null || echo 0)
            rejected=$(grep -c "❌ Rejeitando missão" ${log_file} 2>/dev/null || echo 0)
            charging=$(grep -c "🔋 Carregando bateria" ${log_file} 2>/dev/null || echo 0)
            no_missions=$(grep -c "NACK recebido: NO_MISSIONS" ${log_file} 2>/dev/null || echo 0)
            
            echo ""
            echo "${rover}:"
            echo "  ✅ Completadas: ${completed}"
            echo "  ⚠️ Abortadas: ${aborted}"
            echo "  ❌ Rejeitadas: ${rejected}"
            echo "  🔋 Ciclos de carga: $((charging > 0 ? 1 : 0))"
            echo "  🚫 NACK NO_MISSIONS: ${no_missions}"
        fi
    done
    
    echo ""
    echo "========================================================================"
    echo "📁 Logs completos em: ${LOG_DIR}"
    echo "========================================================================"
    exit 0
}

trap cleanup SIGINT SIGTERM

# Monitorizar logs em tempo real (tail dos 4 rovers)
echo "Mostrando eventos-chave de todos os rovers..."
echo "(eventos: missões atribuídas, completas, abortadas, NACK)"
echo ""

# Monitorizar até todos os rovers receberem NO_MISSIONS
while true; do
    sleep 2
    
    # Verificar se todos os rovers receberam NO_MISSIONS
    all_done=true
    for rover in R-001 R-002 R-003 R-004; do
        log_file="${LOG_DIR}/${rover}.log"
        if [ -f ${log_file} ]; then
            if ! grep -q "NACK recebido: NO_MISSIONS" ${log_file} 2>/dev/null; then
                all_done=false
                break
            fi
        fi
    done
    
    if [ "$all_done" = true ]; then
        echo ""
        echo "🎉 TESTE COMPLETO! Todos os rovers receberam NO_MISSIONS"
        sleep 2
        cleanup
    fi
    
    # Mostrar progresso
    for rover in R-001 R-002 R-003 R-004; do
        log_file="${LOG_DIR}/${rover}.log"
        if [ -f ${log_file} ]; then
            # Mostrar últimas linhas relevantes (novas desde último check)
            tail -n 3 ${log_file} | grep -E "(🚀 Missão iniciada|✅ Missão.*COMPLETA|⚠️ Missão.*ABORTADA|❌ NACK|🔋 Bateria recarregada)" || true
        fi
    done 2>/dev/null
done
