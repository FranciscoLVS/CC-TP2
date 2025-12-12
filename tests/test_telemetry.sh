#!/bin/bash
#
# Test: Telemetria (Temperatura e Velocidade Dinâmica)
# Verifica variação de temperatura e velocidade durante missões
#

echo "=========================================="
echo "TEST: Telemetria Dinâmica"
echo "=========================================="
echo ""
echo "O que verificar:"
echo "  1. Temperatura aumenta durante missão (20°C -> ~50°C)"
echo "  2. Temperatura diminui quando IDLE (arrefecimento)"
echo "  3. Velocidade varia com terreno (±15% de 0.5 m/s)"
echo "  4. Velocidade = 0 quando rover está parado"
echo ""
echo "Como verificar:"
echo "  Terminal 1 (este): Rover"
echo "  Terminal 2: Ground Control loop"
echo "    while true; do"
echo "      python3 ground-control/gc_client_http.py --host 10.0.10.20 --telemetry R-TEST"
echo "      sleep 2"
echo "    done"
echo ""
echo "Pressione ENTER para iniciar o teste..."
read

# Navegar para a raiz do projeto
cd "$(dirname "$0")/.." || exit 1

python3 rover/ml_Client_binary.py R-TEST 10.0.10.20 5000 6000
