#!/usr/bin/env python3
"""
Cliente MissionLink - VERSÃO DE TESTE RÁPIDO
Modifica missões para durações curtas (60s) e updates frequentes (15s)
Para testes apenas. Use ml_Client.py para produção.
"""
import sys
import os

# Adicionar diretório rover ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'rover'))

from ml_Client import MissionLinkClient

# Sobrescrever classe com modificações para teste
class QuickTestClient(MissionLinkClient):
    """Cliente modificado para testes rápidos"""
    
    def request_mission(self):
        """Pedir missão (mas modificar parâmetros para teste)"""
        result = super().request_mission()
        
        # Modificar missão recebida para ser rápida
        if result and self.current_mission:
            print(f"[{self.rover_id}] 🔧 MODO TESTE: Modificando duração da missão...")
            print(f"[{self.rover_id}]   Original: {self.current_mission['duration']}s")
            
            # Modificar para teste rápido
            self.current_mission['duration'] = 60  # 60 segundos
            self.current_mission['update_interval'] = 15  # Update a cada 15s
            
            print(f"[{self.rover_id}]   Teste:    {self.current_mission['duration']}s (update cada {self.current_mission['update_interval']}s)")
            
            # Reiniciar missão com novos parâmetros
            self.simulator.start_mission(self.current_mission)
            print(f"[{self.rover_id}]   ✅ Missão ajustada para teste!")
        
        return result


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python3 ml_Client_quicktest.py <rover_id> [nave_ip] [nave_port]")
        print("Exemplo: python3 ml_Client_quicktest.py R-001 127.0.0.1 5000")
        sys.exit(1)
    
    rover_id = sys.argv[1]
    nave_ip = sys.argv[2] if len(sys.argv) > 2 else "127.0.0.1"
    nave_port = int(sys.argv[3]) if len(sys.argv) > 3 else 5000
    
    print(f"\n{'='*70}")
    print(f"🧪 MISSIONLINK CLIENT - MODO TESTE RÁPIDO")
    print(f"{'='*70}")
    print(f"Rover ID:    {rover_id}")
    print(f"Nave-Mãe:    {nave_ip}:{nave_port}")
    print(f"Modificações: Missão=60s, Update=15s")
    print(f"{'='*70}\n")
    
    client = QuickTestClient(rover_id, nave_ip, nave_port)
    
    try:
        client.run()
    except KeyboardInterrupt:
        print(f"\n[{rover_id}] Interrompido")
    finally:
        client.close()
