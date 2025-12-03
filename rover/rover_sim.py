"""
Rover Simulator - Simulação de Rover para Testes
Trabalho Prático 2 - Comunicações por Computador
Fase 3 - MissionLink (UDP)

Este simulador implementa:
- Estados do rover (IDLE, IN_MISSION, CHARGING, ERROR)
- Gestão de bateria (drain por tipo de missão)
- Simulação de movimento (GPS fake)
- Execução de missões
- Cálculo de progresso (0% → 100%)
"""
import time


class RoverSimulator:
    """Simulador de Rover com bateria, GPS e execução de missões"""
    
    # Configurações de bateria por tipo de missão (% por segundo)
    # MODO TESTE: Ajustado para que todas as missões sejam possíveis com 100% bateria
    BATTERY_DRAIN = {
        "CAPTURE_IMAGE": 1.0,      # 1% por segundo (30s = 30% bateria) - Leve
        "COLLECT_SAMPLE": 1.2,     # 1.2% por segundo (40s = 48% bateria) - Média
        "MEASURE_RADIATION": 0.8,  # 0.8% por segundo (50s = 40% bateria) - Leve
        "PATROL_AREA": 1.5         # 1.5% por segundo (60s = 90% bateria) - Pesada
    }
    
    # Estados possíveis
    STATES = ["IDLE", "WAITING_MISSION", "IN_MISSION", "CHARGING", "ERROR"]
    
    # Intervalo de telemetria (segundos)
    TELEMETRY_INTERVAL = 0.1
    
    def __init__(self, rover_id, initial_battery=100.0, initial_position=(0.0, 0.0)):
        """
        Inicializar simulador
        
        Args:
            rover_id: ID do rover (ex: R-001)
            initial_battery: Bateria inicial (0-100%)
            initial_position: Posição inicial GPS (x, y)
        """
        self.rover_id = rover_id
        self.status = "IDLE"
        
        # Bateria
        self.battery = initial_battery
        self.battery_min = 20.0  # Mínimo antes de recarregar
        self.charging_rate = 5.0  # % por segundo ao carregar
        
        # GPS (posição fake)
        self.position = list(initial_position)  # [x, y]
        self.target_position = None
        self.movement_speed = 0.5  # metros por segundo
        self.current_velocity = 0.0  # velocidade atual (0.0 quando parado)
        self.temperature = 20.0  # temperatura interna em Celsius (varia com atividade)
        
        # Missão atual
        self.current_mission = None
        self.mission_start_time = None
        self.mission_progress = 0  # 0-100%
        
        print(f"[{self.rover_id}] Simulador inicializado")
        print(f"[{self.rover_id}] Bateria: {self.battery:.1f}%")
        print(f"[{self.rover_id}] Posição: ({self.position[0]:.1f}, {self.position[1]:.1f})")
        print(f"[{self.rover_id}] Status: {self.status}")
    
    def start_mission(self, mission):
        """
        Iniciar nova missão
        
        Args:
            mission: Dicionário com dados da missão
        
        Note:
            A validação de bateria suficiente é feita no ml_Client_binary.py
            antes de aceitar a missão. Este método assume que a bateria é suficiente.
        """
        if self.status != "IDLE" and self.status != "WAITING_MISSION":
            print(f"[{self.rover_id}] ⚠️ Não pode iniciar missão - status={self.status}")
            return False
        
        self.current_mission = mission
        self.mission_start_time = time.time()
        self.mission_progress = 0
        self.status = "IN_MISSION"
        
        # Definir posição alvo (centro da área)
        area = mission["area"]
        target_x = (area["x1"] + area["x2"]) / 2
        target_y = (area["y1"] + area["y2"]) / 2
        self.target_position = [target_x, target_y]
        
        print(f"\n[{self.rover_id}] 🚀 Missão iniciada: {mission['mission_id']}")
        print(f"[{self.rover_id}] Tipo: {mission['type']}")
        print(f"[{self.rover_id}] Duração: {mission['duration']}s")
        print(f"[{self.rover_id}] Alvo: ({target_x:.1f}, {target_y:.1f})")
        
        return True
    
    def execute_mission(self, delta_time=1.0):
        """
        Executar passo da missão
        
        Args:
            delta_time: Tempo decorrido em segundos
        
        Returns:
            True se missão continua, False se completa
        """
        if self.status != "IN_MISSION" or self.current_mission is None:
            return False
        
        # 1. Mover em direção ao alvo
        self._move_towards_target(delta_time)
        
        # 2. Drenar bateria
        mission_type = self.current_mission["type"]
        drain = self.BATTERY_DRAIN.get(mission_type, 0.05)
        self.battery -= drain * delta_time
        
        # 3. Aumentar temperatura durante atividade (máx 50°C)
        self.temperature = min(50.0, self.temperature + 0.5 * delta_time)
        
        # 4. Verificar bateria crítica (proteção redundante - não deve acontecer)
        if self.battery <= 0:
            print(f"\n[{self.rover_id}] ⚠️ BATERIA ESGOTADA: {self.battery:.1f}%")
            print(f"[{self.rover_id}] ❌ ERRO: Missão aceita sem bateria suficiente!")
            self.status = "ERROR"
            return False
        
        # 5. Calcular progresso baseado no tempo
        elapsed = time.time() - self.mission_start_time
        duration = self.current_mission["duration"]
        
        # Progresso: 0% → 100% ao longo da duração
        self.mission_progress = min(100, (elapsed / duration) * 100)
        
        # 6. Verificar se completou
        if self.mission_progress >= 100:
            print(f"\n[{self.rover_id}] ✅ Missão {self.current_mission['mission_id']} COMPLETA!")
            return False  # Missão completa
        
        return True  # Missão continua
    
    def _move_towards_target(self, delta_time):
        """
        Mover rover em direção à posição alvo
        
        Args:
            delta_time: Tempo decorrido em segundos
        """
        if self.target_position is None:
            self.current_velocity = 0.0
            return
        
        # Calcular distância
        dx = self.target_position[0] - self.position[0]
        dy = self.target_position[1] - self.position[1]
        distance = (dx**2 + dy**2)**0.5
        
        # Se já chegou, não mover
        if distance < 0.1:
            self.current_velocity = 0.0
            return
        
        # Mover na direção do alvo
        move_distance = self.movement_speed * delta_time
        self.current_velocity = self.movement_speed  # Atualizar velocidade atual
        
        if move_distance >= distance:
            # Chegou ao destino
            self.position = self.target_position[:]
            self.current_velocity = 0.0
        else:
            # Mover parcialmente
            ratio = move_distance / distance
            self.position[0] += dx * ratio
            self.position[1] += dy * ratio
    
    def complete_mission(self, result="SUCCESS"):
        """
        Completar missão atual
        
        Args:
            result: Resultado (SUCCESS, FAILED, ABORTED)
        
        Returns:
            Dados da missão completa
        """
        if self.current_mission is None:
            return None
        
        mission_data = {
            "mission_id": self.current_mission["mission_id"],
            "result": result,
            "final_progress": self.mission_progress,
            "battery_remaining": self.battery
        }
        
        # Resetar estado
        self.current_mission = None
        self.mission_start_time = None
        self.mission_progress = 0
        self.target_position = None
        self.status = "IDLE"
        self.current_velocity = 0.0  # Parado ao completar missão
        # Temperatura começa a arrefecer gradualmente (será atualizada no próximo ciclo)
        
        print(f"[{self.rover_id}] Status: {self.status} - pode pedir nova missão")
        
        return mission_data
    
    def charge_battery(self, delta_time=1.0):
        """
        Recarregar bateria
        
        Args:
            delta_time: Tempo decorrido em segundos
        
        Returns:
            True se ainda está a carregar, False se completo
        """
        if self.status != "CHARGING":
            return False
        
        self.current_velocity = 0.0  # Parado ao carregar
        self.battery += self.charging_rate * delta_time
        
        # Arrefecer temperatura durante carregamento (mín 20°C)
        self.temperature = max(20.0, self.temperature - 0.3 * delta_time)
        
        if self.battery >= 100.0:
            self.battery = 100.0
            self.status = "IDLE"
            print(f"\n[{self.rover_id}] 🔋 Bateria completa: {self.battery:.1f}%")
            print(f"[{self.rover_id}] Status: {self.status}")
            return False
        
        return True
    
    def get_telemetry(self):
        """
        Obter telemetria atual
        
        Returns:
            Dicionário com dados de telemetria
        """
        telemetry = {
            "rover_id": self.rover_id,
            "timestamp": int(time.time()),
            "battery": round(self.battery, 2),
            "position": {
                "x": round(self.position[0], 2),
                "y": round(self.position[1], 2)
            },
            "status": self.status,
            "velocity": round(self.current_velocity, 2),
            "temperature": round(self.temperature, 1)
        }
        
        # Adicionar dados da missão se ativa
        if self.current_mission:
            telemetry["mission"] = {
                "mission_id": self.current_mission["mission_id"],
                "type": self.current_mission["type"],
                "progress": round(self.mission_progress, 1)
            }
        
        return telemetry
    
    def update_idle_state(self, delta_time=1.0):
        """
        Atualizar estado durante IDLE (arrefecer temperatura)
        
        Args:
            delta_time: Tempo decorrido em segundos
        """
        if self.status == "IDLE":
            # Arrefecer temperatura gradualmente até 20°C
            self.temperature = max(20.0, self.temperature - 0.2 * delta_time)
    
    def print_status(self):
        """Imprimir status atual do rover"""
        print(f"\n{'='*60}")
        print(f"🤖 ROVER {self.rover_id} STATUS")
        print(f"{'='*60}")
        print(f"Status:          {self.status}")
        print(f"Bateria:         {self.battery:.1f}%")
        print(f"Posição:         ({self.position[0]:.1f}, {self.position[1]:.1f})")
        
        if self.current_mission:
            print(f"Missão:          {self.current_mission['mission_id']}")
            print(f"Tipo:            {self.current_mission['type']}")
            print(f"Progresso:       {self.mission_progress:.1f}%")
            if self.target_position:
                print(
                    f"Alvo:            "
                    f"({self.target_position[0]:.1f}, {self.target_position[1]:.1f})"
                )
        else:
            print(f"Missão:          Nenhuma")
        
        print(f"{'='*60}\n")


# ============================================================================
# TESTES
# ============================================================================

if __name__ == "__main__":
    print("🧪 Testando Rover Simulator...\n")
    
    # Criar rover
    rover = RoverSimulator("R-001", initial_battery=100.0, initial_position=(0.0, 0.0))
    
    # Mostrar status inicial
    rover.print_status()
    
    # Criar missão de teste
    test_mission = {
        "mission_id": "M-001",
        "type": "CAPTURE_IMAGE",
        "area": {"x1": 100.0, "y1": 100.0, "x2": 150.0, "y2": 150.0},
        "task": {"resolution": "HIGH", "num_photos": 3},
        "duration": 10,  # 10 segundos para teste rápido
        "update_interval": 2
    }
    
    # Iniciar missão
    print("--- Iniciando missão ---\n")
    rover.start_mission(test_mission)
    
    # Simular execução (10 passos de 1 segundo)
    print("\n--- Executando missão ---\n")
    for i in range(15):
        time.sleep(1)
        
        still_running = rover.execute_mission(delta_time=1.0)
        
        # Mostrar telemetria a cada 2 segundos
        if i % 2 == 0:
            telemetry = rover.get_telemetry()
            print(f"[{rover.rover_id}] T={i}s | Bateria: {telemetry['battery']:.1f}% | "
                  f"Pos: ({telemetry['position']['x']:.1f}, {telemetry['position']['y']:.1f}) | "
                  f"Progresso: {telemetry.get('mission', {}).get('progress', 0):.1f}%")
        
        if not still_running:
            # Missão completa ou abortada
            if rover.status == "IN_MISSION":
                # Completou com sucesso
                result = rover.complete_mission("SUCCESS")
                print(f"\n✅ Missão completa: {result}")
            elif rover.status == "CHARGING":
                # Abortada por bateria
                result = rover.complete_mission("ABORTED")
                print(f"\n⚠️ Missão abortada: {result}")
            break
    
    # Status final
    rover.print_status()
    
    # Testar recarga de bateria
    if rover.battery < 100:
        print("\n--- Testando recarga de bateria ---\n")
        rover.status = "CHARGING"
        
        while rover.charge_battery(delta_time=1.0):
            time.sleep(0.5)
            print(f"[{rover.rover_id}] Carregando... {rover.battery:.1f}%")
    
    rover.print_status()
    
    print("\n✅ Testes completos!")
