#!/bin/bash
#
# cleanup_project.sh
# Remove ficheiros obsoletos, duplicados e temporários
#

echo "🧹 Limpeza do Projeto CC-TP2"
echo "=============================="
echo ""

# Contadores
REMOVED_COUNT=0
KEPT_COUNT=0

# ========================
# FUNÇÃO AUXILIAR
# ========================

remove_file() {
    local file="$1"
    local reason="$2"
    
    if [ -f "$file" ]; then
        echo "🗑️  Removendo: $(basename "$file")"
        echo "   Razão: $reason"
        rm "$file"
        ((REMOVED_COUNT++))
    fi
}

remove_dir() {
    local dir="$1"
    local reason="$2"
    
    if [ -d "$dir" ]; then
        echo "🗑️  Removendo diretório: $(basename "$dir")"
        echo "   Razão: $reason"
        rm -rf "$dir"
        ((REMOVED_COUNT++))
    fi
}

# ========================
# 1. FICHEIROS __pycache__
# ========================

echo "1️⃣  Removendo ficheiros Python compilados (__pycache__/*.pyc)..."
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
find . -name "*.pyc" -delete 2>/dev/null
echo "   ✓ Ficheiros .pyc removidos"
echo ""

# ========================
# 2. DOCUMENTAÇÃO OBSOLETA
# ========================

echo "2️⃣  Verificando documentação obsoleta..."

# FASE4_VALIDACAO_FINAL.md - Substituído por FASE5_TESTE_VALIDACAO.md
if [ -f "docs/FASE4_VALIDACAO_FINAL.md" ]; then
    remove_file "docs/FASE4_VALIDACAO_FINAL.md" "Substituído por FASE5_TESTE_VALIDACAO.md (mais completo)"
fi

# LIMPEZA_FASE4.md - Informação histórica, pode remover
if [ -f "docs/LIMPEZA_FASE4.md" ]; then
    remove_file "docs/LIMPEZA_FASE4.md" "Documento histórico temporário"
fi

# TESTE_MANUAL_RAPIDO.md - Substituído por GUIA_COMANDOS.md
if [ -f "docs/TESTE_MANUAL_RAPIDO.md" ]; then
    remove_file "docs/TESTE_MANUAL_RAPIDO.md" "Substituído por GUIA_COMANDOS.md (mais completo)"
fi

# TESTE_MULTI_ROVER.md - Info incorporada em GUIA_COMANDOS.md
if [ -f "docs/TESTE_MULTI_ROVER.md" ]; then
    remove_file "docs/TESTE_MULTI_ROVER.md" "Informação incorporada em GUIA_COMANDOS.md"
fi

# COMO_TESTAR.md - Substituído por GUIA_TESTES.md
if [ -f "docs/COMO_TESTAR.md" ]; then
    remove_file "docs/COMO_TESTAR.md" "Substituído por GUIA_TESTES.md"
fi

# VALIDACAO_BATERIA.md - Informação específica, pode ser obsoleta
if [ -f "docs/VALIDACAO_BATERIA.md" ]; then
    remove_file "docs/VALIDACAO_BATERIA.md" "Teste específico já validado"
fi

echo ""

# ========================
# 3. SCRIPTS DE TESTE OBSOLETOS
# ========================

echo "3️⃣  Verificando scripts de teste obsoletos..."

# test_validation.sh - Substituído por test_phase5_complete.sh
if [ -f "tests/test_validation.sh" ]; then
    remove_file "tests/test_validation.sh" "Substituído por test_phase5_complete.sh"
fi

# test_complete_system.sh - Substituído por test_phase5_complete.sh
if [ -f "tests/test_complete_system.sh" ]; then
    remove_file "tests/test_complete_system.sh" "Substituído por test_phase5_complete.sh"
fi

# test_quick.sh - Substituído por demo_ml_ts.sh
if [ -f "tests/test_quick.sh" ]; then
    remove_file "tests/test_quick.sh" "Substituído por demo_ml_ts.sh"
fi

# test_multi_rover.sh - Exemplo simples, pode manter ou remover
# (Vou manter este pois pode ser útil para testes específicos)

echo ""

# ========================
# 4. SCRIPTS DE DEBUG/TESTE
# ========================

echo "4️⃣  Verificando scripts de debug temporários..."

# Scripts de teste standalone em ground-control
if [ -f "ground-control/test_api_debug.py" ]; then
    remove_file "ground-control/test_api_debug.py" "Script de debug temporário"
fi

if [ -f "ground-control/test_standalone.py" ]; then
    remove_file "ground-control/test_standalone.py" "Script de debug temporário"
fi

# Scripts de teste simples (versões antigas)
if [ -f "tests/test_client_simple.py" ]; then
    remove_file "tests/test_client_simple.py" "Versão antiga de teste"
fi

if [ -f "tests/test_server_simple.py" ]; then
    remove_file "tests/test_server_simple.py" "Versão antiga de teste"
fi

if [ -f "tests/test_client_binary.py" ]; then
    remove_file "tests/test_client_binary.py" "Script de teste individual obsoleto"
fi

if [ -f "tests/test_server_binary.py" ]; then
    remove_file "tests/test_server_binary.py" "Script de teste individual obsoleto"
fi

echo ""

# ========================
# 5. LOGS TEMPORÁRIOS
# ========================

echo "5️⃣  Removendo logs temporários..."

if [ -d "/tmp/cc_demo" ]; then
    remove_dir "/tmp/cc_demo" "Logs de demo temporários"
fi

if [ -d "/tmp/cc_phase5_test" ]; then
    remove_dir "/tmp/cc_phase5_test" "Logs de teste temporários"
fi

if [ -f "/tmp/test_output.log" ]; then
    remove_file "/tmp/test_output.log" "Log de teste temporário"
fi

echo ""

# ========================
# RELATÓRIO FINAL
# ========================

echo "=============================="
echo "✅ Limpeza Concluída!"
echo ""
echo "📊 Estatísticas:"
echo "   🗑️  Ficheiros/diretórios removidos: $REMOVED_COUNT"
echo ""
echo "📁 Ficheiros mantidos (importantes):"
echo ""
echo "📚 Documentação:"
echo "   ✓ README.md"
echo "   ✓ Enunciado.md"
echo "   ✓ ESTRUTURA_PROJETO.md"
echo "   ✓ docs/DESIGN_PROTOCOLOS.md"
echo "   ✓ docs/TOPOLOGIA_REDE.md"
echo "   ✓ docs/PROTOCOLO_BINARIO_COMPLETO.md"
echo "   ✓ docs/TELEMETRY_BINARY.md"
echo "   ✓ docs/FASE1_PREPARACAO.md"
echo "   ✓ docs/FASE4_COMPLETA.md"
echo "   ✓ docs/FASE5_API_OBSERVACAO.md"
echo "   ✓ docs/FASE5_COMPLETA.md"
echo "   ✓ docs/FASE5_TESTE_VALIDACAO.md"
echo "   ✓ docs/GUIA_COMANDOS.md"
echo "   ✓ docs/GUIA_TESTES.md"
echo ""
echo "🧪 Scripts de Teste:"
echo "   ✓ tests/test_phase5_complete.sh (principal)"
echo "   ✓ tests/demo_ml_ts.sh (demo Fase 3+4)"
echo "   ✓ tests/launch_4_rovers.sh (multi-rover)"
echo "   ✓ tests/test_multi_rover.sh (teste multi-rover)"
echo ""
echo "💻 Código Principal:"
echo "   ✓ nave-mae/*.py (7 ficheiros)"
echo "   ✓ rover/*.py (5 ficheiros)"
echo "   ✓ ground-control/gc_client_binary.py"
echo ""
echo "🎉 Projeto limpo e organizado!"
echo ""
