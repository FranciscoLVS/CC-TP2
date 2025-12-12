#!/bin/bash
#
# Test: Bateria Baixa
# Verifica comportamento do rover com bateria inicial de 30%
# Deve entrar em CHARGING e recarregar até 50% antes de aceitar missões
#

echo "=========================================="
echo "TEST: Bateria Baixa"
echo "=========================================="
echo ""
echo "O que verificar:"
echo "  1. Rover inicia com bateria a 30%"
echo "  2. Status muda para CHARGING automaticamente"
echo "  3. Bateria recarrega a 5%/s até atingir 50%"
echo "  4. Depois de ~4 segundos, volta a IDLE"
echo "  5. Pode aceitar missões novamente"
echo ""
echo "Pressione ENTER para iniciar o teste..."
read

# Navegar para a raiz do projeto
cd "$(dirname "$0")/.." || exit 1

python3 rover/ml_Client_binary.py R-TEST 10.0.10.20 5000 6000 --test-low-battery
