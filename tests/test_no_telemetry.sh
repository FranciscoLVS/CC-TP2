#!/bin/bash
#
# Test: Sem TelemetryStream
# Verifica que rover funciona apenas com MissionLink (UDP)
#

echo "=========================================="
echo "TEST: Sem TelemetryStream"
echo "=========================================="
echo ""
echo "O que verificar:"
echo "  1. Rover inicia sem TelemetryStream"
echo "  2. Só protocolo MissionLink (UDP) ativo"
echo "  3. Rover continua a aceitar e executar missões"
echo "  4. Sem envio de telemetria via TCP"
echo ""
echo "Nota: Este teste mostra que TelemetryStream é opcional."
echo "      O rover funciona só com MissionLink."
echo ""
echo "Pressione ENTER para iniciar o teste..."
read

# Navegar para a raiz do projeto
cd "$(dirname "$0")/.." || exit 1

python3 rover/ml_Client_binary.py R-TEST 10.0.10.20 5000 --test-no-ts
