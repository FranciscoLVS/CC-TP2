#!/usr/bin/env python3
"""
Teste simples do cliente de telemetria
"""
import sys
import os
import time

# Adicionar diretórios ao path
sys.path.insert(0, '/home/francisco0504/uni/5semestre/CC/Trabalho/rover')

from rover_sim import RoverSimulator
from telemetry_client import TelemetryClient

print("🧪 Teste do Cliente TelemetryStream")
print("=" * 70)
print()

# Criar rover de teste
print("1️⃣ Criando simulador de rover...")
rover = RoverSimulator("R-TEST", initial_battery=100.0, initial_position=(10.0, 20.0))
print()

# Criar cliente de telemetria
print("2️⃣ Criando cliente de telemetria...")
ts_client = TelemetryClient(rover, "127.0.0.1", 5001, interval=2.0)
print()

try:
    # Iniciar envio
    print("3️⃣ Conectando ao servidor...")
    if ts_client.start():
        print("✅ Cliente conectado e enviando telemetria!\n")
        
        # Aguardar alguns envios
        print("📡 Enviando telemetria por 10 segundos...")
        time.sleep(4)
        
        # Simular mudança 1
        print("\n4️⃣ Simulando mudança: bateria=85%, status=IN_MISSION")
        rover.battery = 85.0
        rover.status = "IN_MISSION"
        time.sleep(3)
        
        # Simular mudança 2
        print("\n5️⃣ Simulando mudança: bateria=70%, posição=(15.0, 25.0)")
        rover.battery = 70.0
        rover.position = [15.0, 25.0]
        time.sleep(3)
        
        # Estatísticas
        print("\n6️⃣ Estatísticas finais:")
        stats = ts_client.get_stats()
        print(f"   - Mensagens enviadas: {stats['messages_sent']}")
        print(f"   - Erros: {stats['errors']}")
        print(f"   - Conectado: {stats['connected']}")
        
        ts_client.stop()
        print("\n✅ Teste concluído com sucesso!")
    else:
        print("❌ Falha ao conectar ao servidor")
        print("   Verifica se o servidor está ativo:")
        print("   cd tests && python3 test_server_simple.py")
        sys.exit(1)

except KeyboardInterrupt:
    print("\n\n⚠️ Interrompido pelo utilizador")
    ts_client.stop()
except Exception as e:
    print(f"\n❌ Erro: {e}")
    ts_client.stop()
    sys.exit(1)
