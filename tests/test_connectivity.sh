# Script de Teste de Conectividade - Fase 1
# Executar este script dentro de cada nó do CORE para testar conectividade

#!/bin/bash

echo "========================================="
echo "Teste de Conectividade - Topologia CORE"
echo "========================================="
echo ""

# Definir IPs (ajustar conforme configuração real no CORE)
NAVE_MAE="10.0.0.1"
GROUND_CONTROL="10.0.0.2"
SAT1="10.0.1.1"
SAT2="10.0.1.2"
ROVER1="10.0.2.1"
ROVER2="10.0.2.2"
ROVER3="10.0.2.3"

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
echo "6) Satélite-1"
echo "7) Satélite-2"
echo "8) Teste Completo (todos os nós)"
echo ""
read -p "Opção: " opcao

case $opcao in
    1)
        echo "=== Testando a partir da Nave-Mãe ==="
        test_ping $GROUND_CONTROL "Ground Control"
        test_ping $SAT1 "Satélite-1"
        test_ping $SAT2 "Satélite-2"
        test_ping $ROVER1 "Rover-1"
        test_ping $ROVER2 "Rover-2"
        test_ping $ROVER3 "Rover-3"
        ;;
    2)
        echo "=== Testando a partir do Ground Control ==="
        test_ping $NAVE_MAE "Nave-Mãe"
        test_ping $ROVER1 "Rover-1"
        test_ping $ROVER2 "Rover-2"
        test_ping $ROVER3 "Rover-3"
        ;;
    3)
        echo "=== Testando a partir do Rover-1 ==="
        test_ping $NAVE_MAE "Nave-Mãe"
        test_ping $SAT1 "Satélite-1"
        test_ping $ROVER2 "Rover-2"
        test_ping $ROVER3 "Rover-3"
        ;;
    4)
        echo "=== Testando a partir do Rover-2 ==="
        test_ping $NAVE_MAE "Nave-Mãe"
        test_ping $SAT2 "Satélite-2"
        test_ping $ROVER1 "Rover-1"
        test_ping $ROVER3 "Rover-3"
        ;;
    5)
        echo "=== Testando a partir do Rover-3 ==="
        test_ping $NAVE_MAE "Nave-Mãe"
        test_ping $SAT2 "Satélite-2"
        test_ping $ROVER1 "Rover-1"
        test_ping $ROVER2 "Rover-2"
        ;;
    6)
        echo "=== Testando a partir do Satélite-1 ==="
        test_ping $NAVE_MAE "Nave-Mãe"
        test_ping $SAT2 "Satélite-2"
        test_ping $ROVER1 "Rover-1"
        ;;
    7)
        echo "=== Testando a partir do Satélite-2 ==="
        test_ping $NAVE_MAE "Nave-Mãe"
        test_ping $SAT1 "Satélite-1"
        test_ping $ROVER2 "Rover-2"
        test_ping $ROVER3 "Rover-3"
        ;;
    8)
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

if [ "$opcao" -ge 3 ] && [ "$opcao" -le 5 ]; then
    echo "Traceroute para Nave-Mãe:"
    traceroute -m 5 $NAVE_MAE
fi

echo ""
echo "Testes concluídos!"
