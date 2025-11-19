#!/usr/bin/env python3
"""
Teste simples do cliente TelemetryStream BINÁRIO
"""
import sys
import os
import time

# Adicionar paths
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'rover'))

from rover_sim import RoverSimulator
from telemetry_client_binary import TelemetryClient

print("\n🧪 Teste do Cliente TelemetryStream (BINÁRIO)\n")

# Criar rover simulado
rover = RoverSimulator("R-TEST", initial_battery=100.0, initial_position=(10.0, 20.0))

# Criar cliente TS
ts_client = TelemetryClient(
    rover_sim=rover,
    nave_host="127.0.0.1",
    nave_port=5001,
    interval=2.0
)

# Iniciar cliente
if ts_client.start():
    print("\n✅ Cliente conectado e enviando telemetria!")
    print("   (Protocolo BINÁRIO com CRC32)")
    print("   (Enviando durante 10 segundos...)\n")
    
    try:
        # Simular mudanças de estado
        for i in range(5):
            time.sleep(2)
            
            if i == 1:
                print("\n4️⃣  Simulando mudança: bateria=85%, status=IN_MISSION")
                rover.battery = 85.0
                rover.status = "IN_MISSION"
                rover.current_mission = {
                    "mission_id": "M-TEST-001",
                    "type": "PATROL_AREA",
                    "area": (0, 0, 500, 500)
                }
                rover.mission_progress = 35.0
            
            if i == 3:
                print("\n5️⃣  Simulando progresso: bateria=70%, posição=(15, 25)")
                rover.battery = 70.0
                rover.position = [15.0, 25.0]
                rover.mission_progress = 65.0
        
        time.sleep(2)
        
        # Estatísticas
        stats = ts_client.get_stats()
        print(f"\n6️⃣  Estatísticas finais:")
        print(f"   - Mensagens enviadas: {stats['messages_sent']}")
        print(f"   - Erros: {stats['errors']}")
        print(f"   - Conectado: {stats['connected']}")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrompido")
    finally:
        ts_client.stop()
        print("\n✅ Cliente encerrado\n")
else:
    print("\n❌ Falha ao conectar")
    print("   (Servidor ativo em 127.0.0.1:5001?)\n")
    sys.exit(1)
