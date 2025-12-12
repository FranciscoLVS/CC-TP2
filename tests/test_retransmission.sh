#!/bin/bash
#
# Test: Retransmissões UDP
# Verifica fiabilidade do protocolo MissionLink com packet loss
# Requer configurar packet loss no CORE manualmente
#

echo "=========================================="
echo "TEST: Retransmissões UDP"
echo "=========================================="
echo ""
echo "Passos:"
echo "  1. Iniciar este script (vai criar 1 rover)"
echo "  2. No CORE: right-click no link Rover->Switch"
echo "  3. Configure -> Loss = 50%"
echo "  4. Observar logs do rover"
echo ""
echo "O que verificar:"
echo "  - Mensagens 'Tentativa X/5' nos logs"
echo "  - Rover continua a funcionar apesar do packet loss"
echo "  - Missões completadas com sucesso"
echo "  - ACKs eventualmente recebidos"
echo ""
echo "Pressione ENTER para iniciar o teste..."
read

# Navegar para a raiz do projeto
cd "$(dirname "$0")/.." || exit 1

echo ""
echo "Rover iniciado. Configure packet loss no CORE agora."
echo "Pressione Ctrl+C para terminar."
echo ""

python3 rover/ml_Client_binary.py R-TEST 10.0.10.20 5000 6000
