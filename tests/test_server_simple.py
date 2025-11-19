#!/usr/bin/env python3
"""
Teste simples do servidor de telemetria
"""
import sys
import os

# Forçar output sem buffer
sys.stdout = os.fdopen(sys.stdout.fileno(), 'w', buffering=1)
sys.stderr = os.fdopen(sys.stderr.fileno(), 'w', buffering=1)

# Adicionar diretório ao path
sys.path.insert(0, '/home/francisco0504/uni/5semestre/CC/Trabalho/nave-mae')

from telemetry_server import TelemetryServer

print("🧪 Iniciando servidor de telemetria...", flush=True)
print("   (Pressiona Ctrl+C para parar)", flush=True)
print(flush=True)

server = TelemetryServer(host="0.0.0.0", port=5001)

try:
    server.start()
except KeyboardInterrupt:
    print("\n\n⚠️ Interrompido pelo utilizador")
finally:
    server.stop()
    print("✅ Servidor parado")
