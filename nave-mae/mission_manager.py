"""
Mission Manager - Gestão de Missões para Nave-Mãe
Trabalho Prático 2 - Comunicações por Computador
Fase 3 - MissionLink (UDP)

Este módulo gere:
- Criação automática de missões
- Fila de missões disponíveis
- Tracking de missões ativas
- Arquivo de missões completas
"""
import random
import time


class MissionManager:
    """Gestor de missões para a Nave-Mãe"""
    
    # Tipos de missão disponíveis
    MISSION_TYPES = [
        "CAPTURE_IMAGE",
        "COLLECT_SAMPLE",
        "MEASURE_RADIATION",
        "PATROL_AREA"
    ]
    
    # Configurações por tipo de missão (MODO TESTE RÁPIDO)
    MISSION_CONFIG = {
        "CAPTURE_IMAGE": {
            "duration": 30,  # 30 segundos (TESTE - produção: 1800)
            "update_interval": 10,  # 10 segundos (TESTE - produção: 120)
            "task_params": ["resolution", "num_photos"],
            "area_size": 50  # 50x50 metros
        },
        "COLLECT_SAMPLE": {
            "duration": 40,  # 40 segundos (TESTE - produção: 2400)
            "update_interval": 10,  # 10 segundos (TESTE - produção: 180)
            "task_params": ["sample_type", "quantity"],
            "area_size": 10  # 10x10 metros
        },
        "MEASURE_RADIATION": {
            "duration": 50,  # 50 segundos (TESTE - produção: 3000)
            "update_interval": 10,  # 10 segundos (TESTE - produção: 300)
            "task_params": ["measurement_type", "accuracy"],
            "area_size": 100  # 100x100 metros
        },
        "PATROL_AREA": {
            "duration": 60,  # 60 segundos (TESTE - produção: 3600)
            "update_interval": 10,  # 10 segundos (TESTE - produção: 240)
            "task_params": ["patrol_pattern", "num_waypoints"],
            "area_size": 200  # 200x200 metros
        }
    }
    
    def __init__(self, auto_generate=True, max_queue_size=10):
        """
        Inicializar Mission Manager
        
        Args:
            auto_generate: Se True, gera missões automaticamente
            max_queue_size: Tamanho máximo da fila de missões
        """
        self.mission_queue = []  # Fila de missões disponíveis
        self.active_missions = {}  # {rover_id: mission_data}
        self.completed_missions = []  # Histórico de missões completas
        self.mission_counter = 0  # Contador para IDs únicos
        self.max_queue_size = max_queue_size
        self.auto_generate = auto_generate
        
        print("[MissionManager] Inicializado")
        
        # Gerar missões iniciais SEMPRE (independente de auto_generate)
        self._generate_initial_missions()
    
    def _generate_initial_missions(self):
        """Gerar missões iniciais para preencher a fila"""
        print(f"[MissionManager] Gerando {self.max_queue_size} missões iniciais...")
        
        for _ in range(self.max_queue_size):
            mission = self.create_mission()
            self.mission_queue.append(mission)
        
        print(f"[MissionManager] ✓ {len(self.mission_queue)} missões na fila")
    
    def create_mission(self, mission_type=None):
        """
        Criar nova missão
        
        Args:
            mission_type: Tipo específico ou None para aleatório
        
        Returns:
            Dicionário com dados da missão
        """
        # Escolher tipo de missão
        if mission_type is None:
            mission_type = random.choice(self.MISSION_TYPES)
        
        if mission_type not in self.MISSION_TYPES:
            raise ValueError(f"Tipo de missão inválido: {mission_type}")
        
        # Incrementar contador
        self.mission_counter += 1
        mission_id = f"M-{self.mission_counter:03d}"
        
        # Obter configuração
        config = self.MISSION_CONFIG[mission_type]
        
        # Gerar área aleatória (coordenadas GPS fake)
        x1 = random.uniform(0, 1000)
        y1 = random.uniform(0, 1000)
        area_size = config["area_size"]
        
        area = {
            "x1": round(x1, 2),
            "y1": round(y1, 2),
            "x2": round(x1 + area_size, 2),
            "y2": round(y1 + area_size, 2)
        }
        
        # Gerar parâmetros específicos da tarefa
        task = self._generate_task_params(mission_type)
        
        # Criar missão
        mission = {
            "mission_id": mission_id,
            "type": mission_type,
            "area": area,
            "task": task,
            "duration": config["duration"],
            "update_interval": config["update_interval"]
        }
        
        print(f"[MissionManager] ✓ Criada: {mission_id} ({mission_type})")
        return mission
    
    def _generate_task_params(self, mission_type):
        """
        Gerar parâmetros específicos para cada tipo de missão
        
        Args:
            mission_type: Tipo da missão
        
        Returns:
            Dicionário com parâmetros da tarefa
        """
        if mission_type == "CAPTURE_IMAGE":
            return {
                "resolution": random.choice(["LOW", "MEDIUM", "HIGH", "ULTRA"]),
                "num_photos": random.randint(1, 10)
            }
        
        elif mission_type == "COLLECT_SAMPLE":
            return {
                "sample_type": random.choice(["ROCK", "SOIL", "ICE", "MINERAL"]),
                "quantity": random.randint(1, 5)
            }
        
        elif mission_type == "MEASURE_RADIATION":
            return {
                "measurement_type": random.choice(["ALPHA", "BETA", "GAMMA", "NEUTRON"]),
                "accuracy": random.choice(["STANDARD", "HIGH", "PRECISE"])
            }
        
        elif mission_type == "PATROL_AREA":
            return {
                "patrol_pattern": random.choice(["GRID", "SPIRAL", "RANDOM", "PERIMETER"]),
                "num_waypoints": random.randint(4, 12)
            }
        
        return {}
    
    def get_next_mission(self):
        """
        Obter próxima missão da fila
        
        Returns:
            Missão ou None se fila vazia
        """
        if not self.mission_queue:
            print("[MissionManager] ⚠️ Fila vazia!")
            
            # Gerar nova missão se auto_generate ativado
            if self.auto_generate:
                print("[MissionManager] Gerando nova missão...")
                mission = self.create_mission()
                return mission
            
            return None
        
        # Remover da fila
        mission = self.mission_queue.pop(0)
        print(f"[MissionManager] Missão {mission['mission_id']} atribuída (fila: {len(self.mission_queue)})")
        
        # Gerar nova missão para manter fila cheia
        if self.auto_generate and len(self.mission_queue) < self.max_queue_size:
            new_mission = self.create_mission()
            self.mission_queue.append(new_mission)
        
        return mission
    
    def assign_mission(self, rover_id, mission):
        """
        Atribuir missão a um rover
        
        Args:
            rover_id: ID do rover
            mission: Dados da missão
        """
        if rover_id in self.active_missions:
            print(f"[MissionManager] ⚠️ {rover_id} já tem missão ativa!")
            return False
        
        self.active_missions[rover_id] = {
            "mission": mission,
            "start_time": int(time.time()),
            "progress": 0,
            "last_update": int(time.time())
        }
        
        print(f"[MissionManager] ✓ {mission['mission_id']} → {rover_id}")
        return True
    
    def update_progress(self, rover_id, mission_id, progress):
        """
        Atualizar progresso de missão
        
        Args:
            rover_id: ID do rover
            mission_id: ID da missão
            progress: Progresso em % (0-100)
        """
        if rover_id not in self.active_missions:
            print(f"[MissionManager] ⚠️ {rover_id} não tem missão ativa!")
            return False
        
        mission_data = self.active_missions[rover_id]
        
        # Verificar se é a missão correta
        if mission_data["mission"]["mission_id"] != mission_id:
            print(f"[MissionManager] ⚠️ Mission ID mismatch: esperado {mission_data['mission']['mission_id']}, recebido {mission_id}")
            return False
        
        # Atualizar progresso
        mission_data["progress"] = progress
        mission_data["last_update"] = int(time.time())
        
        print(f"[MissionManager] {rover_id} - {mission_id}: {progress}%")
        return True
    
    def complete_mission(self, rover_id, mission_id, result):
        """
        Marcar missão como completa
        
        Args:
            rover_id: ID do rover
            mission_id: ID da missão
            result: Resultado (SUCCESS, FAILED, ABORTED)
        """
        if rover_id not in self.active_missions:
            print(f"[MissionManager] ⚠️ {rover_id} não tem missão ativa!")
            return False
        
        mission_data = self.active_missions[rover_id]
        
        # Verificar mission ID
        if mission_data["mission"]["mission_id"] != mission_id:
            print(f"[MissionManager] ⚠️ Mission ID mismatch!")
            return False
        
        # Mover para histórico
        completed = {
            "mission": mission_data["mission"],
            "rover_id": rover_id,
            "start_time": mission_data["start_time"],
            "end_time": int(time.time()),
            "result": result,
            "final_progress": mission_data["progress"]
        }
        
        self.completed_missions.append(completed)
        
        # Remover de missões ativas E resetar last_update para evitar dessincronização
        del self.active_missions[rover_id]
        
        # Calcular duração
        duration = completed["end_time"] - completed["start_time"]
        
        print(f"[MissionManager] ✓ {mission_id} completa: {result} ({duration}s) - {rover_id} agora IDLE")
        return True
    
    def is_rover_busy(self, rover_id):
        """
        Verificar se rover tem missão ativa
        
        Args:
            rover_id: ID do rover
        
        Returns:
            True se rover ocupado, False se IDLE
        """
        # Se não tem missão ativa, está IDLE
        if rover_id not in self.active_missions:
            return False
        
        # Verificar timeout: se a missão foi atribuída mas nunca recebemos
        # qualquer update (ACK ou PROGRESS) há mais de 30 segundos,
        # assumir que a atribuição falhou e liberar o rover
        ASSIGNMENT_TIMEOUT = 30  # 30 segundos
        
        mission_data = self.active_missions[rover_id]
        current_time = int(time.time())
        time_since_last_update = current_time - mission_data["last_update"]
        
        if time_since_last_update > ASSIGNMENT_TIMEOUT:
            mission_id = mission_data["mission"]["mission_id"]
            print(f"[MissionManager] ⚠️ Timeout na atribuição de {mission_id} para {rover_id}")
            print(f"[MissionManager]    Nenhum update há {time_since_last_update}s - a libertar rover")
            
            # Devolver missão à fila
            self.mission_queue.insert(0, mission_data["mission"])
            
            # Remover de missões ativas
            del self.active_missions[rover_id]
            
            return False  # Rover agora está IDLE
        
        return True
    
    def get_mission_status(self, rover_id):
        """
        Obter status da missão de um rover
        
        Args:
            rover_id: ID do rover
        
        Returns:
            Dados da missão ou None
        """
        return self.active_missions.get(rover_id, None)
    
    def get_statistics(self):
        """
        Obter estatísticas do gestor
        
        Returns:
            Dicionário com estatísticas
        """
        total_completed = len(self.completed_missions)
        success = sum(1 for m in self.completed_missions if m["result"] == "SUCCESS")
        failed = sum(1 for m in self.completed_missions if m["result"] == "FAILED")
        aborted = sum(1 for m in self.completed_missions if m["result"] == "ABORTED")
        
        return {
            "queue_size": len(self.mission_queue),
            "active_missions": len(self.active_missions),
            "total_completed": total_completed,
            "success": success,
            "failed": failed,
            "aborted": aborted,
            "total_created": self.mission_counter
        }
    
    def print_status(self):
        """Imprimir status atual"""
        stats = self.get_statistics()
        
        print("\n" + "="*60)
        print("📊 MISSION MANAGER STATUS")
        print("="*60)
        print(f"Fila de missões:     {stats['queue_size']}")
        print(f"Missões ativas:      {stats['active_missions']}")
        print(f"Total completas:     {stats['total_completed']}")
        print(f"  ✓ Sucesso:         {stats['success']}")
        print(f"  ✗ Falhadas:        {stats['failed']}")
        print(f"  ⊘ Abortadas:       {stats['aborted']}")
        print(f"Total criadas:       {stats['total_created']}")
        print("="*60)
        
        if self.active_missions:
            print("\n🚀 MISSÕES ATIVAS:")
            for rover_id, data in self.active_missions.items():
                mission = data["mission"]
                print(f"  {rover_id}: {mission['mission_id']} ({mission['type']}) - {data['progress']}%")
        
        print()


# ============================================================================
# TESTES
# ============================================================================

if __name__ == "__main__":
    print("🧪 Testando Mission Manager...\n")
    
    # Criar gestor
    manager = MissionManager(auto_generate=True, max_queue_size=5)
    
    # Mostrar status inicial
    manager.print_status()
    
    # Simular atribuição de missões
    print("\n--- Simulando atribuição de missões ---\n")
    
    # Rover 1 pede missão
    mission1 = manager.get_next_mission()
    if mission1:
        manager.assign_mission("R-001", mission1)
    
    # Rover 2 pede missão
    mission2 = manager.get_next_mission()
    if mission2:
        manager.assign_mission("R-002", mission2)
    
    # Tentar atribuir outra missão a R-001 (deve falhar)
    print("\n⚠️ Tentando atribuir missão a rover ocupado:")
    if manager.is_rover_busy("R-001"):
        print("R-001 já tem missão ativa - BLOQUEADO ✓")
    
    manager.print_status()
    
    # Simular updates de progresso
    print("\n--- Simulando updates de progresso ---\n")
    manager.update_progress("R-001", mission1["mission_id"], 25)
    manager.update_progress("R-001", mission1["mission_id"], 50)
    manager.update_progress("R-002", mission2["mission_id"], 30)
    
    # Simular conclusão
    print("\n--- Simulando conclusão de missão ---\n")
    manager.complete_mission("R-001", mission1["mission_id"], "SUCCESS")
    
    # R-001 agora pode pedir nova missão
    print("\n✓ R-001 agora IDLE, pode pedir nova missão:")
    mission3 = manager.get_next_mission()
    if mission3:
        manager.assign_mission("R-001", mission3)
    
    manager.print_status()
    
    # Simular falha
    print("\n--- Simulando missão falhada ---\n")
    manager.complete_mission("R-002", mission2["mission_id"], "FAILED")
    
    manager.print_status()
    
    print("\n✅ Testes completos!")
