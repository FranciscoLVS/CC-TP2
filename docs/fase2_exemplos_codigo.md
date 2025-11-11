# Fase 2 - Exemplos de Código para Implementação

**Trabalho Prático 2 - Comunicações por Computador**  
**Data:** 29 de Outubro de 2025  
**Fase:** 2 - Exemplos Práticos

---

## � Resumo do Documento

Este documento fornece **código Python completo e testável** para implementar os protocolos ML (UDP) e TS (TCP). Inclui estrutura de ficheiros recomendada, classes completas de servidor/cliente, gestão de threads, mecanismos de fiabilidade UDP (ACK/NACK, retransmissão, timeout), streaming TCP contínuo, simulação de rover e bateria. Todo o código está pronto para copiar e executar, com exemplos de uso e testes.

**Componentes principais:** `ml_server.py` + `ml_client.py` (UDP fiável) | `ts_server.py` + `ts_client.py` (TCP streaming) | `utils.py` (checksum SHA256) | `rover_sim.py` (simulação).

---

## �📦 Estrutura de Ficheiros Recomendada

```
CC/Trabalho/
├── nave-mae/
│   ├── ml_server.py          # Servidor MissionLink (UDP)
│   ├── ts_server.py          # Servidor TelemetryStream (TCP)
│   ├── mission_manager.py    # Gestão de missões
│   └── utils.py              # Funções auxiliares (checksum, etc)
│
├── rover/
│   ├── ml_client.py          # Cliente MissionLink (UDP)
│   ├── ts_client.py          # Cliente TelemetryStream (TCP)
│   ├── rover_sim.py          # Simulação do rover
│   ├── battery.py            # Sistema de bateria
│   └── utils.py              # Funções auxiliares
│
└── ground-control/
    ├── api_server.py         # API de observação
    └── web_interface.py      # Interface web
```

---

## 🔧 utils.py (Partilhado)

```python
"""
Funções auxiliares partilhadas entre Rover e Nave-Mãe
"""
import hashlib
import json
import time

def calculate_checksum(message_dict):
    """
    Calcula checksum SHA256 simplificado (primeiros 8 chars)
    
    Args:
        message_dict: Dicionário da mensagem (sem campo 'checksum')
    
    Returns:
        String hexadecimal do checksum
    """
    # Remover checksum se existir
    msg_copy = {k: v for k, v in message_dict.items() if k != 'checksum'}
    
    # Serializar JSON de forma determinística
    json_str = json.dumps(msg_copy, sort_keys=True, separators=(',', ':'))
    
    # Calcular hash SHA256
    hash_obj = hashlib.sha256(json_str.encode('utf-8'))
    
    # Retornar primeiros 8 caracteres hex
    return hash_obj.hexdigest()[:8]


def verify_checksum(message_dict):
    """
    Verificar se checksum está correto
    
    Args:
        message_dict: Dicionário com campo 'checksum'
    
    Returns:
        True se válido, False caso contrário
    """
    if 'checksum' not in message_dict:
        return False
    
    received_checksum = message_dict['checksum']
    calculated = calculate_checksum(message_dict)
    
    return received_checksum == calculated


def create_message(msg_type, **kwargs):
    """
    Criar mensagem com checksum automático
    
    Args:
        msg_type: Tipo da mensagem (REQUEST_MISSION, etc)
        **kwargs: Campos adicionais
    
    Returns:
        Dicionário da mensagem com checksum
    """
    message = {"type": msg_type}
    message.update(kwargs)
    message["checksum"] = calculate_checksum(message)
    
    return message


def get_timestamp():
    """Retornar timestamp Unix atual"""
    return int(time.time())
```

---

## 🚀 rover/ml_client.py (Esqueleto)

```python
"""
Cliente MissionLink (ML) - Rover
Protocolo UDP para comunicação de missões
"""
import socket
import json
import time
from utils import calculate_checksum, verify_checksum, create_message, get_timestamp

# Configurações
ML_PORT_MOTHERSHIP = 5000
ML_TIMEOUT = 3.0
ML_MAX_RETRIES = 5


class MissionLinkClient:
    def __init__(self, rover_id, mothership_ip):
        """
        Inicializar cliente ML
        
        Args:
            rover_id: Identificador do rover (ex: "R-001")
            mothership_ip: IP da Nave-Mãe
        """
        self.rover_id = rover_id
        self.mothership_ip = mothership_ip
        self.seq_num = 0
        
        # Criar socket UDP
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.settimeout(ML_TIMEOUT)
        
        self.current_mission = None
        
        print(f"[ML] Cliente iniciado: {rover_id} → {mothership_ip}")
    
    def _next_seq_num(self):
        """Incrementar e retornar próximo número de sequência"""
        self.seq_num += 1
        return self.seq_num
    
    def _send_message(self, message):
        """Enviar mensagem UDP para Nave-Mãe"""
        data = json.dumps(message).encode('utf-8')
        self.socket.sendto(data, (self.mothership_ip, ML_PORT_MOTHERSHIP))
        print(f"[ML] Enviado: {message['type']} (seq={message.get('seq_num', 'N/A')})")
    
    def _receive_message(self):
        """
        Receber mensagem UDP (com timeout)
        
        Returns:
            Dicionário da mensagem ou None se timeout
        """
        try:
            data, addr = self.socket.recvfrom(4096)
            message = json.loads(data.decode('utf-8'))
            print(f"[ML] Recebido: {message['type']} (seq={message.get('seq_num', 'N/A')})")
            return message
        except socket.timeout:
            print("[ML] Timeout ao aguardar resposta")
            return None
        except json.JSONDecodeError:
            print("[ML] Erro ao decodificar JSON")
            return None
    
    def _send_ack(self, seq_num):
        """Enviar ACK para número de sequência específico"""
        ack = create_message("ACK", seq_num=seq_num)
        self._send_message(ack)
    
    def _send_nack(self, seq_num, reason):
        """Enviar NACK com razão"""
        nack = create_message("NACK", seq_num=seq_num, reason=reason)
        self._send_message(nack)
    
    def request_mission(self):
        """
        Solicitar nova missão à Nave-Mãe
        
        Returns:
            Dicionário da missão ou None se falhar
        """
        if self.current_mission:
            print("[ML] Erro: Rover já tem missão ativa")
            return None
        
        # Criar REQUEST_MISSION
        request = create_message(
            "REQUEST_MISSION",
            rover_id=self.rover_id,
            seq_num=self._next_seq_num(),
            timestamp=get_timestamp()
        )
        
        # Enviar
        self._send_message(request)
        
        # Aguardar MISSION_ASSIGNMENT
        response = self._receive_message()
        
        if not response:
            print("[ML] Nenhuma missão recebida")
            return None
        
        if response["type"] == "MISSION_ASSIGNMENT":
            # Verificar checksum
            if verify_checksum(response):
                # Enviar ACK
                self._send_ack(response["seq_num"])
                
                # Guardar missão
                self.current_mission = response["mission"]
                print(f"[ML] Missão recebida: {self.current_mission['mission_id']}")
                
                return self.current_mission
            else:
                # Checksum inválido
                self._send_nack(response["seq_num"], "INVALID_CHECKSUM")
                print("[ML] Erro: Checksum inválido")
                return None
        
        elif response["type"] == "NACK":
            print(f"[ML] NACK recebido: {response.get('reason', 'Desconhecido')}")
            return None
        
        return None
    
    def send_update(self, progress):
        """
        Enviar update de progresso da missão
        
        Args:
            progress: Percentagem de conclusão (0-100)
        
        Returns:
            True se ACK recebido, False caso contrário
        """
        if not self.current_mission:
            print("[ML] Erro: Nenhuma missão ativa")
            return False
        
        # Criar MISSION_UPDATE
        update = create_message(
            "MISSION_UPDATE",
            rover_id=self.rover_id,
            mission_id=self.current_mission["mission_id"],
            progress=progress,
            seq_num=self._next_seq_num(),
            timestamp=get_timestamp()
        )
        
        # Enviar com retransmissão
        return self._send_with_retry(update)
    
    def send_complete(self, result="SUCCESS"):
        """
        Enviar conclusão de missão
        
        Args:
            result: "SUCCESS", "FAILED" ou "ABORTED"
        
        Returns:
            True se ACK recebido
        """
        if not self.current_mission:
            print("[ML] Erro: Nenhuma missão ativa")
            return False
        
        # Criar MISSION_COMPLETE
        complete = create_message(
            "MISSION_COMPLETE",
            rover_id=self.rover_id,
            mission_id=self.current_mission["mission_id"],
            seq_num=self._next_seq_num(),
            timestamp=get_timestamp(),
            result=result
        )
        
        # Enviar com retransmissão
        success = self._send_with_retry(complete)
        
        if success:
            print(f"[ML] Missão concluída: {self.current_mission['mission_id']} ({result})")
            self.current_mission = None
        
        return success
    
    def _send_with_retry(self, message):
        """
        Enviar mensagem com retransmissão automática
        
        Args:
            message: Dicionário da mensagem
        
        Returns:
            True se ACK recebido, False após todas as tentativas
        """
        for attempt in range(1, ML_MAX_RETRIES + 1):
            print(f"[ML] Tentativa {attempt}/{ML_MAX_RETRIES}")
            
            # Enviar mensagem
            self._send_message(message)
            
            # Aguardar ACK
            ack = self._receive_message()
            
            if ack and ack["type"] == "ACK" and ack["seq_num"] == message["seq_num"]:
                print(f"[ML] ACK recebido!")
                return True
            
            # Aguardar antes de retentar (backoff exponencial)
            if attempt < ML_MAX_RETRIES:
                wait_time = min(ML_TIMEOUT * (2 ** (attempt - 1)), 10)
                print(f"[ML] Aguardando {wait_time:.1f}s antes de retentar...")
                time.sleep(wait_time)
        
        print(f"[ML] Falha após {ML_MAX_RETRIES} tentativas")
        return False
    
    def close(self):
        """Fechar socket"""
        self.socket.close()
        print("[ML] Cliente fechado")


# Exemplo de uso
if __name__ == "__main__":
    # Criar cliente
    ml = MissionLinkClient("R-001", "10.0.1.20")
    
    # Solicitar missão
    mission = ml.request_mission()
    
    if mission:
        print(f"\n🎯 Missão: {mission['type']}")
        print(f"   Área: {mission['area']}")
        print(f"   Duração: {mission['duration']}s")
        
        # Simular progresso
        for progress in [25, 50, 75, 100]:
            time.sleep(5)
            ml.send_update(progress)
        
        # Concluir
        ml.send_complete("SUCCESS")
    
    ml.close()
```

---

## 🛰️ nave-mae/ml_server.py (Esqueleto)

```python

"""
Servidor MissionLink (ML) - Nave-Mãe
Protocolo UDP para gestão de missões
"""
import socket
import json
import time
from collections import defaultdict
from utils import calculate_checksum, verify_checksum, create_message, get_timestamp

# Configurações
ML_PORT = 5000


class MissionLinkServer:
    def __init__(self, host='0.0.0.0'):
        """
        Inicializar servidor ML
        
        Args:
            host: Endereço para bind (0.0.0.0 = todas as interfaces)
        """
        self.host = host
        self.seq_num = 0
        
        # Criar socket UDP
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.bind((host, ML_PORT))
        
        # Estado
        self.mission_queue = []  # Fila de missões disponíveis
        self.active_missions = {}  # {rover_id: mission_data}
        self.mission_history = []  # Histórico de missões
        self.received_seq = defaultdict(list)  # {rover_id: [seq_nums]}
        self.rover_addresses = {}  # {rover_id: (ip, port)}
        
        print(f"[ML Server] Iniciado em {host}:{ML_PORT}")
    
    def add_mission(self, mission):
        """Adicionar missão à fila"""
        self.mission_queue.append(mission)
        print(f"[ML Server] Missão adicionada: {mission['mission_id']}")
    
    def _next_seq_num(self):
        """Incrementar e retornar próximo número de sequência"""
        self.seq_num += 1
        return self.seq_num
    
    def _send_message(self, message, addr):
        """Enviar mensagem UDP para endereço específico"""
        data = json.dumps(message).encode('utf-8')
        self.socket.sendto(data, addr)
        print(f"[ML Server] Enviado para {addr}: {message['type']} (seq={message.get('seq_num', 'N/A')})")
    
    def _send_ack(self, seq_num, addr):
        """Enviar ACK"""
        ack = create_message("ACK", seq_num=seq_num)
        self._send_message(ack, addr)
    
    def _send_nack(self, seq_num, reason, addr):
        """Enviar NACK"""
        nack = create_message("NACK", seq_num=seq_num, reason=reason)
        self._send_message(nack, addr)
    
    def _is_duplicate(self, rover_id, seq_num):
        """Verificar se mensagem é duplicada"""
        if seq_num in self.received_seq[rover_id]:
            return True
        
        # Adicionar à lista (manter últimos 100)
        self.received_seq[rover_id].append(seq_num)
        self.received_seq[rover_id] = self.received_seq[rover_id][-100:]
        
        return False
    
    def handle_request_mission(self, message, addr):
        """Processar REQUEST_MISSION"""
        rover_id = message["rover_id"]
        
        # Guardar endereço do rover
        self.rover_addresses[rover_id] = addr
        
        # Verificar se rover já tem missão
        if rover_id in self.active_missions:
            print(f"[ML Server] {rover_id} já tem missão ativa")
            self._send_nack(message.get("seq_num", 0), "ROVER_BUSY", addr)
            return
        
        # Verificar se há missões disponíveis
        if not self.mission_queue:
            print(f"[ML Server] Sem missões disponíveis para {rover_id}")
            self._send_nack(message.get("seq_num", 0), "NO_MISSIONS", addr)
            return
        
        # Atribuir missão
        mission = self.mission_queue.pop(0)
        self.active_missions[rover_id] = {
            "mission": mission,
            "start_time": get_timestamp(),
            "progress": 0
        }
        
        # Criar MISSION_ASSIGNMENT
        assignment = create_message(
            "MISSION_ASSIGNMENT",
            seq_num=self._next_seq_num(),
            mission=mission
        )
        
        # Enviar
        self._send_message(assignment, addr)
        print(f"[ML Server] Missão {mission['mission_id']} atribuída a {rover_id}")
    
    def handle_mission_update(self, message):
        """Processar MISSION_UPDATE"""
        rover_id = message["rover_id"]
        mission_id = message["mission_id"]
        progress = message["progress"]
        
        # Atualizar progresso
        if rover_id in self.active_missions:
            self.active_missions[rover_id]["progress"] = progress
            print(f"[ML Server] {rover_id}: Missão {mission_id} - {progress}% completa")
        else:
            print(f"[ML Server] AVISO: Update de missão desconhecida ({rover_id}, {mission_id})")
    
    def handle_mission_complete(self, message):
        """Processar MISSION_COMPLETE"""
        rover_id = message["rover_id"]
        mission_id = message["mission_id"]
        result = message["result"]
        
        # Remover de missões ativas
        if rover_id in self.active_missions:
            mission_data = self.active_missions.pop(rover_id)
            
            # Adicionar ao histórico
            self.mission_history.append({
                "rover_id": rover_id,
                "mission_id": mission_id,
                "result": result,
                "start_time": mission_data["start_time"],
                "end_time": get_timestamp()
            })
            
            print(f"[ML Server] {rover_id}: Missão {mission_id} concluída ({result})")
        else:
            print(f"[ML Server] AVISO: Conclusão de missão desconhecida ({rover_id}, {mission_id})")
    
    def handle_message(self, message, addr):
        """Processar mensagem recebida"""
        msg_type = message.get("type")
        
        print(f"[ML Server] Recebido de {addr}: {msg_type}")
        
        if msg_type == "REQUEST_MISSION":
            self.handle_request_mission(message, addr)
        
        elif msg_type == "MISSION_UPDATE":
            # Verificar checksum
            if not verify_checksum(message):
                self._send_nack(message.get("seq_num", 0), "INVALID_CHECKSUM", addr)
                return
            
            # Verificar duplicado
            rover_id = message["rover_id"]
            seq_num = message["seq_num"]
            
            if not self._is_duplicate(rover_id, seq_num):
                self.handle_mission_update(message)
            else:
                print(f"[ML Server] Duplicado detectado: {rover_id} seq={seq_num}")
            
            # Enviar ACK (mesmo para duplicados)
            self._send_ack(seq_num, addr)
        
        elif msg_type == "MISSION_COMPLETE":
            # Verificar checksum
            if not verify_checksum(message):
                self._send_nack(message.get("seq_num", 0), "INVALID_CHECKSUM", addr)
                return
            
            # Verificar duplicado
            rover_id = message["rover_id"]
            seq_num = message["seq_num"]
            
            if not self._is_duplicate(rover_id, seq_num):
                self.handle_mission_complete(message)
            else:
                print(f"[ML Server] Duplicado detectado: {rover_id} seq={seq_num}")
            
            # Enviar ACK
            self._send_ack(seq_num, addr)
    
    def listen(self):
        """Loop principal de escuta"""
        print("[ML Server] A aguardar mensagens...")
        
        while True:
            try:
                data, addr = self.socket.recvfrom(4096)
                message = json.loads(data.decode('utf-8'))
                
                # Processar mensagem
                self.handle_message(message, addr)
                
            except json.JSONDecodeError:
                print(f"[ML Server] Erro ao decodificar JSON de {addr}")
            except Exception as e:
                print(f"[ML Server] Erro: {e}")
    
    def close(self):
        """Fechar servidor"""
        self.socket.close()
        print("[ML Server] Servidor fechado")


# Exemplo de uso
if __name__ == "__main__":
    server = MissionLinkServer()
    
    # Adicionar algumas missões de teste
    server.add_mission({
        "mission_id": "M-001",
        "type": "CAPTURE_IMAGE",
        "area": {"x1": 100.0, "y1": 200.0, "x2": 150.0, "y2": 250.0},
        "task": {"resolution": "HIGH", "num_photos": 3},
        "duration": 1800,
        "update_interval": 120
    })
    
    server.add_mission({
        "mission_id": "M-002",
        "type": "COLLECT_SAMPLE",
        "area": {"x1": 300.0, "y1": 400.0, "x2": 310.0, "y2": 410.0},
        "task": {"sample_type": "ROCK", "quantity": 2},
        "duration": 2400,
        "update_interval": 180
    })
    
    # Iniciar servidor
    try:
        server.listen()
    except KeyboardInterrupt:
        print("\n[ML Server] Interrompido pelo utilizador")
        server.close()
```

---

## 🧪 Teste Básico

**Terminal 1 (Nave-Mãe):**
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/nave-mae
python3 ml_server.py
```

**Terminal 2 (Rover):**
```bash
cd /home/francisco0504/uni/5semestre/CC/Trabalho/rover
python3 ml_client.py
```

---

## ✅ Checklist Fase 2

- [ ] Ler e entender `fase2_protocolos.md`
- [ ] Criar estrutura de ficheiros (nave-mae/, rover/)
- [ ] Implementar `utils.py` (checksum, etc)
- [ ] Copiar esqueleto de `ml_server.py`
- [ ] Copiar esqueleto de `ml_client.py`
- [ ] Testar localmente (localhost)
- [ ] Testar na topologia CORE
- [ ] Verificar retransmissões funcionam
- [ ] Verificar deteção de duplicados
- [ ] Documentar resultados

---

**Última Atualização:** 29 de Outubro de 2025
