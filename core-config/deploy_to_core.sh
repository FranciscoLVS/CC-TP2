#!/bin/bash
#
# deploy_to_core.sh
# Script para copiar código para ambiente CORE
#
# Uso: ./deploy_to_core.sh
# qualquer dúvida manual de utilização

set -e

# Configurar TERM para ambientes sem terminal completo (CORE)
export TERM=${TERM:-xterm}

# Cores
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "================================================================"
echo "  DEPLOY CODIGO PARA CORE"
echo "================================================================"
echo ""

# Diretório atual
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Destino (/tmp é compartilhado com todos os nós CORE)
DEST_DIR="/tmp/cc-trabalho"

echo -e "${YELLOW}[1/3]${NC} Limpando destino anterior..."
rm -rf "$DEST_DIR"

echo -e "${YELLOW}[2/3]${NC} Copiando código..."
mkdir -p "$DEST_DIR"
cp -r "$PROJECT_ROOT"/* "$DEST_DIR/"

# Dar permissões de execução
chmod -R 755 "$DEST_DIR"
chmod +x "$DEST_DIR"/tests/*.sh 2>/dev/null || true
chmod +x "$DEST_DIR"/core-config/*.sh 2>/dev/null || true

echo -e "${YELLOW}[3/3]${NC} Verificando estrutura..."
ls -la "$DEST_DIR"

echo ""
echo -e "${GREEN}Deploy concluido!${NC}"
echo ""
echo "Código disponível em: $DEST_DIR"
echo ""
echo "Próximos passos no CORE:"
echo "  1. Abrir CORE: sudo core-gui"
echo "  2. Carregar topologia: core-config/topologia.imn"
echo "  3. Clicar 'Start'"
echo "  4. Em cada nó, o código está em /tmp/cc-trabalho"
echo ""
echo "Comandos nos nós:"
echo "  Nave-Mãe:  cd /tmp/cc-trabalho/nave-mae && python3 start_all_servers.py"
echo "  Rover:     cd /tmp/cc-trabalho/rover && python3 ml_Client_binary.py R-001 10.0.10.20 5000 6000"
echo "  GC:        cd /tmp/cc-trabalho/ground-control && python3 gc_client_http.py --status"
echo ""
echo "================================================================"
