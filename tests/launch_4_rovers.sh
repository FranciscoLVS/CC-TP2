#!/bin/bash

# ============================================================================
# Script Simplificado de Teste Multi-Rover
# ============================================================================
# Lança 4 rovers em paralelo em terminais separados
# ============================================================================

NAVE_HOST="127.0.0.1"
ML_PORT="5000"
TS_PORT="6000"

echo "========================================================================"
echo "🚀 TESTE MULTI-ROVER - LAUNCHER"
echo "========================================================================"
echo ""
echo "Este script vai abrir 4 terminais, cada um com um rover."
echo ""
echo "⚠️ IMPORTANTE:"
echo "   1. Certifica-te que a Nave-Mãe está a correr primeiro!"
echo "   2. Cada terminal mostra logs de um rover"
echo "   3. Para parar: Ctrl+C em cada terminal"
echo ""
echo "Pressione ENTER para continuar ou Ctrl+C para cancelar..."
read

# Mudar para diretório do rover
cd /home/francisco0504/uni/5semestre/CC/Trabalho/rover

echo "🚀 A lançar rovers..."
echo ""

# Lançar R-001
gnome-terminal --title="ROVER R-001" -- bash -c "
echo '========================================';
echo '🤖 ROVER R-001 (ML+TS)';
echo '========================================';
echo '';
python3 ml_Client_binary.py R-001 ${NAVE_HOST} ${ML_PORT} ${TS_PORT};
echo '';
echo 'Rover R-001 terminado. Pressione ENTER para fechar.';
read;
" &

sleep 0.5

# Lançar R-002
gnome-terminal --title="ROVER R-002" -- bash -c "
echo '========================================';
echo '🤖 ROVER R-002 (ML+TS)';
echo '========================================';
echo '';
python3 ml_Client_binary.py R-002 ${NAVE_HOST} ${ML_PORT} ${TS_PORT};
echo '';
echo 'Rover R-002 terminado. Pressione ENTER para fechar.';
read;
" &

sleep 0.5

# Lançar R-003
gnome-terminal --title="ROVER R-003" -- bash -c "
echo '========================================';
echo '🤖 ROVER R-003 (ML+TS)';
echo '========================================';
echo '';
python3 ml_Client_binary.py R-003 ${NAVE_HOST} ${ML_PORT} ${TS_PORT};
echo '';
echo 'Rover R-003 terminado. Pressione ENTER para fechar.';
read;
" &

sleep 0.5

# Lançar R-004
gnome-terminal --title="ROVER R-004" -- bash -c "
echo '========================================';
echo '🤖 ROVER R-004 (ML+TS)';
echo '========================================';
echo '';
python3 ml_Client_binary.py R-004 ${NAVE_HOST} ${ML_PORT} ${TS_PORT};
echo '';
echo 'Rover R-004 terminado. Pressione ENTER para fechar.';
read;
" &

echo "✅ 4 terminais abertos com rovers R-001, R-002, R-003, R-004"
echo ""
echo "📊 Monitoriza cada terminal para ver o comportamento"
echo "🛑 Para parar: Ctrl+C em cada terminal"
echo ""
