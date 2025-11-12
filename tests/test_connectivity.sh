# Script de Teste de Conectividade - Fase 1
# Executar este script dentro de cada nó do CORE para testar conectividade

#!/bin/bash

echo "========================================="
echo "Teste de Conectividade - Topologia CORE"
echo "========================================="
echo ""

# Definir IPs (ajustar conforme configuração real no CORE)
NAVE_MAE="10.0.5.21"         # Interface para Ground Control
GROUND_CONTROL="10.0.5.20"   # Interface para Nave-Mãe
SAT1="10.0.10.1"             # Interface para Switch
SAT2="10.0.10.2"             # Interface para Switch
SAT3="10.0.10.3"             # Interface para Switch
ROVER1="10.0.2.20"           # Interface para Satélite-1
ROVER2="10.0.3.20"           # Interface para Satélite-2
ROVER3="10.0.4.20"           # Interface para Satélite-2
ROVER4="10.0.9.20"           # Interface para Satélite-3

# Função para testar ping
test_ping() {
    local dest=$1
    local name=$2
    
    echo "Testando conectividade com $name ($dest)..."
    
    if ping -c 3 -W 2 $dest > /dev/null 2>&1; then
        echo "✅ $name: OK"
        # Medir latência média
        avg_latency=$(ping -c 5 $dest | tail -1 | awk '{print $4}' | cut -d '/' -f 2)
        echo "   Latência média: ${avg_latency}ms"
    else
        echo "❌ $name: FALHOU"
    fi
    echo ""
}

# Identificar o nó atual
echo "Nó atual: $(hostname)"
echo "IP atual: $(hostname -I | awk '{print $1}')"
echo ""

# Menu de testes
echo "Selecione o nó de onde está executando:"
echo "1) Nave-Mãe"
echo "2) Ground Control"
echo "3) Rover-1"
echo "4) Rover-2"
echo "5) Rover-3"
echo "6) Rover-4"
echo "7) Satélite-1"
echo "8) Satélite-2"
echo "9) Satélite-3"
echo "10) Teste Completo (todos os nós)"
echo ""
read -p "Opção: " opcao

case $opcao in
    1)
        echo "=== Testando a partir da Nave-Mãe ==="
        test_ping $GROUND_CONTROL "Ground Control"
        test_ping $SAT1 "Satélite-1"
        test_ping $SAT2 "Satélite-2"
        test_ping $SAT3 "Satélite-3"
        test_ping $ROVER1 "Rover-1"
        test_ping $ROVER2 "Rover-2"
        test_ping $ROVER3 "Rover-3"
        test_ping $ROVER4 "Rover-4"
        ;;
    2)
        echo "=== Testando a partir do Ground Control ==="
        test_ping $NAVE_MAE "Nave-Mãe"
        test_ping $ROVER1 "Rover-1"
        test_ping $ROVER2 "Rover-2"
        test_ping $ROVER3 "Rover-3"
        test_ping $ROVER4 "Rover-4"
        ;;
    3)
        echo "=== Testando a partir do Rover-1 ==="
        test_ping $NAVE_MAE "Nave-Mãe"
        test_ping $SAT1 "Satélite-1"
        test_ping $ROVER2 "Rover-2"
        test_ping $ROVER3 "Rover-3"
        test_ping $ROVER4 "Rover-4"
        ;;
    4)
        echo "=== Testando a partir do Rover-2 ==="
        test_ping $NAVE_MAE "Nave-Mãe"
        test_ping $SAT2 "Satélite-2"
        test_ping $ROVER1 "Rover-1"
        test_ping $ROVER3 "Rover-3"
        test_ping $ROVER4 "Rover-4"
        ;;
    5)
        echo "=== Testando a partir do Rover-3 ==="
        test_ping $NAVE_MAE "Nave-Mãe"
        test_ping $SAT3 "Satélite-3"
        test_ping $ROVER1 "Rover-1"
        test_ping $ROVER2 "Rover-2"
        test_ping $ROVER4 "Rover-4"
        ;;
    6)
        echo "=== Testando a partir do Rover-4 ==="
        test_ping $NAVE_MAE "Nave-Mãe"
        test_ping $SAT1 "Satélite-1"
        test_ping $ROVER1 "Rover-1"
        test_ping $ROVER2 "Rover-2"
        test_ping $ROVER3 "Rover-3"
        ;;
    7)
        echo "=== Testando a partir do Satélite-1 ==="
        test_ping $NAVE_MAE "Nave-Mãe"
        test_ping $SAT2 "Satélite-2"
        test_ping $SAT3 "Satélite-3"
        test_ping $ROVER1 "Rover-1"
        test_ping $ROVER4 "Rover-4"
        ;;
    8)
        echo "=== Testando a partir do Satélite-2 ==="
        test_ping $NAVE_MAE "Nave-Mãe"
        test_ping $SAT1 "Satélite-1"
        test_ping $SAT3 "Satélite-3"
        test_ping $ROVER2 "Rover-2"
        ;;
    9)
        echo "=== Testando a partir do Satélite-3 ==="
        test_ping $NAVE_MAE "Nave-Mãe"
        test_ping $SAT1 "Satélite-1"
        test_ping $SAT2 "Satélite-2"
        test_ping $ROVER3 "Rover-3"
        ;;
    10)
        echo "=== Teste Completo ==="
        echo "Execute este script em cada nó individualmente"
        ;;
    *)
        echo "Opção inválida"
        ;;
esac

echo ""
echo "========================================="
echo "Teste de Traceroute"
echo "========================================="
echo ""

if [ "$opcao" -ge 3 ] && [ "$opcao" -le 6 ]; then
    echo "Traceroute para Nave-Mãe:"
    traceroute -m 5 $NAVE_MAE
fi

echo ""
echo "Testes concluídos!"
