#!/usr/bin/env python3
"""
Teste simples do servidor TelemetryStream BINÁRIO
"""
import sys
import os

# Unbuffered output
sys.stdout = os.fdopen(sys.stdout.fileno(), 'w', buffering=1)

# Adicionar path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'nave-mae'))

from telemetry_server_binary import TelemetryServer

print("\n🧪 Iniciando servidor de telemetria (BINÁRIO)...")
print("   (Pressiona Ctrl+C para parar)\n")

server = TelemetryServer(host="0.0.0.0", port=5001)

try:
    server.start()
except KeyboardInterrupt:
    print("\n\n⚠️  Interrompido pelo utilizador")
    server.stop()
except Exception as e:
    print(f"\n❌ Erro: {e}")
    import traceback
    traceback.print_exc()
    server.stop()
    sys.exit(1)
