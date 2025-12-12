#!/bin/bash
#
# Menu Interativo de Testes - CC TP2
# Permite escolher qual teste executar
#

clear
echo "=========================================="
echo "       CC TP2 - Menu de Testes"
echo "=========================================="
echo ""
echo "Escolha um teste para executar:"
echo ""
echo "  1) Bateria Baixa          (~10s)"
echo "  2) Retransmissões UDP     (~30s + observação)"
echo "  3) Telemetria Dinâmica    (~1-2 min)"
echo ""
echo "  0) Sair"
echo ""
echo -n "Opção: "
read option

case $option in
    1)
        echo ""
        echo "Iniciando: Teste Bateria Baixa..."
        sleep 1
        ./tests/test_low_battery.sh
        ;;
    2)
        echo ""
        echo "Iniciando: Teste Retransmissões UDP..."
        sleep 1
        ./tests/test_retransmission.sh
        ;;
    3)
        echo ""
        echo "Iniciando: Teste Telemetria Dinâmica..."
        sleep 1
        ./tests/test_telemetry.sh
        ;;
    0)
        echo ""
        echo "Saindo..."
        exit 0
        ;;
    *)
        echo ""
        echo "Opção inválida!"
        exit 1
        ;;
esac
