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
echo "  4) Tipos de Missão        (variável)"
echo "  5) Sem TelemetryStream    (~30s)"
echo ""
echo "  6) Teste Completo (4 rovers, todas features)"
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
    4)
        echo ""
        echo "Iniciando: Teste Tipos de Missão..."
        sleep 1
        ./tests/test_mission_types.sh
        ;;
    5)
        echo ""
        echo "Iniciando: Teste Sem TelemetryStream..."
        sleep 1
        ./tests/test_no_telemetry.sh
        ;;
    6)
        echo ""
        echo "=========================================="
        echo "Teste Completo - 4 Rovers"
        echo "=========================================="
        echo ""
        echo "Este teste requer 5 terminais:"
        echo "  Terminal 1: Servidores"
        echo "  Terminal 2-5: Rovers R-001 a R-004"
        echo ""
        echo "Comandos:"
        echo ""
        echo "# Terminal 1 (Servidores):"
        echo "cd /tmp/cc-trabalho"
        echo "python3 nave-mae/start_all_servers.py"
        echo ""
        echo "# Terminais 2-5 (Rovers):"
        echo "cd /tmp/cc-trabalho"
        echo "python3 rover/ml_Client_binary.py R-001 10.0.10.20 5000 6000"
        echo "python3 rover/ml_Client_binary.py R-002 10.0.10.20 5000 6000"
        echo "python3 rover/ml_Client_binary.py R-003 10.0.10.20 5000 6000"
        echo "python3 rover/ml_Client_binary.py R-004 10.0.10.20 5000 6000"
        echo ""
        echo "# Terminal 6 (Monitorização - opcional):"
        echo "cd /tmp/cc-trabalho"
        echo "while true; do"
        echo "  python3 ground-control/gc_client_http.py --host 10.0.10.20 --status"
        echo "  sleep 5"
        echo "done"
        echo ""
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
