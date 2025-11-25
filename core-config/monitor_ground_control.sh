#!/bin/bash
#
# monitor_ground_control.sh
# Script de monitoramento contínuo para Ground Control
#
# Executar no nó Ground Control do CORE
#

# Configurar TERM para ambientes sem terminal completo (CORE)
export TERM=${TERM:-xterm}

CODE_DIR="/tmp/cc-trabalho"
NAVE_MAE_IP="10.0.5.21"  # Interface eth2 da nave-mãe ligada ao Ground Control
UPDATE_INTERVAL=10

# Exportar API_HOST para que gc_client_http.py use automaticamente
export API_HOST="$NAVE_MAE_IP"

# Verificar se código está disponível
if [ ! -f "$CODE_DIR/ground-control/gc_client_http.py" ]; then
    echo "❌ Código não encontrado em $CODE_DIR"
    echo "Execute deploy_to_core.sh primeiro!"
    exit 1
fi

cd "$CODE_DIR/ground-control"

echo "════════════════════════════════════════════════════════════════"
echo "  🛰️  GROUND CONTROL - MONITORAMENTO CONTÍNUO"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "  Nave-Mãe: $NAVE_MAE_IP"
echo "  Atualização: a cada $UPDATE_INTERVAL segundos"
echo "  Pressione Ctrl+C para sair"
echo ""
echo "════════════════════════════════════════════════════════════════"
echo ""
sleep 2

while true; do
    clear
    
    echo "════════════════════════════════════════════════════════════════"
    echo "  🛰️  GROUND CONTROL - $(date '+%H:%M:%S')"
    echo "════════════════════════════════════════════════════════════════"
    echo ""
    
    # Status do Sistema
    echo "📊 ESTADO DO SISTEMA"
    echo "────────────────────────────────────────────────────────────────"
    python3 gc_client_http.py --status 2>/dev/null || echo "❌ API não acessível"
    echo ""
    
    # Rovers Ativos
    echo "🤖 ROVERS ATIVOS"
    echo "────────────────────────────────────────────────────────────────"
    python3 gc_client_http.py --rovers 2>/dev/null || echo "❌ Falha ao obter rovers"
    echo ""
    
    # Missões
    echo "📋 MISSÕES"
    echo "────────────────────────────────────────────────────────────────"
    python3 gc_client_http.py --missions 2>/dev/null || echo "❌ Falha ao obter missões"
    echo ""
    
    echo "════════════════════════════════════════════════════════════════"
    echo "  Próxima atualização em $UPDATE_INTERVAL segundos..."
    echo "  Pressione Ctrl+C para sair"
    echo "════════════════════════════════════════════════════════════════"
    
    sleep $UPDATE_INTERVAL
done
