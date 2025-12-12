#!/bin/bash
#
# Test: Diferentes Tipos de Missão
# Verifica drenagem de bateria diferente por tipo
#

echo "=========================================="
echo "TEST: Tipos de Missão"
echo "=========================================="
echo ""
echo "Tipos de missão e drenagem:"
echo "  CAPTURE_IMAGE:      1.0%/s (30s = 30% bateria)"
echo "  COLLECT_SAMPLE:     1.2%/s (40s = 48% bateria)"
echo "  MEASURE_RADIATION:  0.8%/s (50s = 40% bateria)"
echo "  PATROL_AREA:        1.5%/s (60s = 90% bateria)"
echo ""
echo "Como verificar:"
echo "  1. Observar bateria inicial (100%)"
echo "  2. Durante missão, ver bateria a descer"
echo "  3. Após missão, verificar drenagem total"
echo "  4. Missões mais longas/pesadas drenam mais"
echo ""
echo "Missões são atribuídas automaticamente pelo Mission Manager."
echo ""
echo "Pressione ENTER para iniciar o teste..."
read

# Navegar para a raiz do projeto
cd "$(dirname "$0")/.." || exit 1

python3 rover/ml_Client_binary.py R-TEST 10.0.10.20 5000 6000
