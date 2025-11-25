#!/bin/bash
#
# test_shutdown.sh
# Testar shutdown limpo do start_all_servers.py
#

echo "════════════════════════════════════════════════════════════════"
echo "  🧪 TESTE DE SHUTDOWN LIMPO"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Limpar processos antigos
echo "1. Limpando processos antigos..."
pkill -9 -f "start_all_servers" 2>/dev/null || true
sleep 2

# Iniciar servidores
echo "2. Iniciando servidores..."
cd "$(dirname "$0")/../nave-mae"
python3 start_all_servers.py > /tmp/test_shutdown.log 2>&1 &
SERVER_PID=$!
echo "   PID: $SERVER_PID"

# Aguardar inicialização
echo "3. Aguardando inicialização (5 segundos)..."
sleep 5

# Verificar se está rodando
if ps -p $SERVER_PID > /dev/null; then
    echo "   ✓ Servidores iniciados"
else
    echo "   ✗ Falha ao iniciar"
    cat /tmp/test_shutdown.log
    exit 1
fi

# Enviar SIGINT (Ctrl+C)
echo "4. Enviando SIGINT (Ctrl+C)..."
kill -2 $SERVER_PID

# Aguardar shutdown
echo "5. Aguardando shutdown (máximo 5 segundos)..."
for i in {1..10}; do
    if ps -p $SERVER_PID > /dev/null; then
        echo -n "."
        sleep 0.5
    else
        echo ""
        echo "   ✓ Processo terminou limpo após $(echo "$i * 0.5" | bc)s"
        break
    fi
done

# Verificar se ainda está rodando
if ps -p $SERVER_PID > /dev/null; then
    echo "   ✗ Processo ainda em execução, forçando kill..."
    kill -9 $SERVER_PID
    echo "   ⚠ Shutdown não foi limpo!"
    RESULT=1
else
    echo "   ✓ Shutdown completado com sucesso!"
    RESULT=0
fi

# Mostrar últimas linhas do log
echo ""
echo "6. Últimas 20 linhas do log:"
echo "────────────────────────────────────────────────────────────────"
tail -20 /tmp/test_shutdown.log

echo ""
echo "════════════════════════════════════════════════════════════════"
if [ $RESULT -eq 0 ]; then
    echo "  ✅ TESTE PASSOU - Shutdown limpo!"
else
    echo "  ❌ TESTE FALHOU - Verificar logs"
fi
echo "════════════════════════════════════════════════════════════════"

exit $RESULT
