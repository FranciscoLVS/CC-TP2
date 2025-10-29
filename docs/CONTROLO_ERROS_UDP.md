# Controlo de Erros UDP - Explicação Detalhada

**Trabalho Prático 2 - Comunicações por Computador**  
**Data:** 29 de Outubro de 2025

---

## ❓ A Pergunta

> "Na conexão orientada a UDP tem um sistema de controlo de erros que teremos que implementar em código?"

## ✅ Resposta Curta

**SIM!** Tens de **implementar TUDO em Python** ao nível aplicacional. O UDP não faz nada por ti exceto enviar/receber pacotes básicos.

---

## 🔍 O que o UDP NÃO faz (e tens de implementar)

### 1. **Confirmação de Receção (ACKs)**
**UDP:** Envia pacote e esquece (fire-and-forget)  
**Tu implementas:** 
```python
def send_with_ack(self, message):
    # Enviar mensagem
    self.socket.sendto(json.dumps(message).encode(), self.dest_addr)
    
    # ESPERAR ACK (TENS DE PROGRAMAR ISTO!)
    ack = self.wait_for_ack(message["seq_num"], timeout=3.0)
    
    if not ack:
        # Não recebeu ACK -> RETRANSMITIR (TENS DE PROGRAMAR!)
        return self.send_with_ack(message)  # Tentar outra vez
```

---

### 2. **Deteção de Erros (Checksum)**
**UDP:** Tem checksum básico do header, mas não valida payload  
**Tu implementas:** 
```python
def calculate_checksum(message_dict):
    """SHA256 dos dados JSON"""
    json_str = json.dumps(message_dict, sort_keys=True)
    hash_obj = hashlib.sha256(json_str.encode('utf-8'))
    return hash_obj.hexdigest()[:8]  # Primeiros 8 chars

def verify_checksum(message):
    """Verificar se dados estão corretos"""
    received = message.get("checksum")
    calculated = calculate_checksum(message)
    
    if received != calculated:
        # DADOS CORROMPIDOS! (TENS DE TRATAR ISTO!)
        return False  # Enviar NACK
    return True
```

---

### 3. **Retransmissão em caso de Perda**
**UDP:** Se pacote se perde, acabou. Não volta a enviar.  
**Tu implementas:**
```python
def send_with_retry(self, message, max_retries=5):
    """Tentar enviar até 5 vezes"""
    for attempt in range(max_retries):
        # Enviar
        self.socket.sendto(data, self.dest_addr)
        
        # Esperar ACK com timeout de 3s (TENS DE PROGRAMAR!)
        try:
            ack, addr = self.socket.recvfrom(4096)
            # Recebeu ACK -> sucesso!
            return True
        except socket.timeout:
            # TIMEOUT! (TENS DE PROGRAMAR ISTO!)
            print(f"Timeout! Tentativa {attempt+1}/{max_retries}")
            continue  # Tentar outra vez
    
    # Falhou após 5 tentativas
    return False
```

---

### 4. **Deteção de Duplicados**
**UDP:** Pode receber o mesmo pacote 2 vezes (se ACK se perdeu)  
**Tu implementas:**
```python
class MothershipML:
    def __init__(self):
        self.received_seq = {}  # {rover_id: [1, 2, 3, 4, ...]}
    
    def is_duplicate(self, message):
        """Verificar se já processámos esta mensagem"""
        rover_id = message["rover_id"]
        seq_num = message["seq_num"]
        
        if rover_id not in self.received_seq:
            self.received_seq[rover_id] = []
        
        # JÁ PROCESSÁMOS ESTE SEQ_NUM? (TENS DE PROGRAMAR!)
        if seq_num in self.received_seq[rover_id]:
            print(f"DUPLICADO! seq_num={seq_num}")
            # Enviar ACK na mesma (mas não processar)
            return True
        
        # Adicionar à lista
        self.received_seq[rover_id].append(seq_num)
        return False
```

---

### 5. **Números de Sequência**
**UDP:** Não tem. Pacotes não têm ordem.  
**Tu implementas:**
```python
class RoverML:
    def __init__(self):
        self.seq_num = 0  # Começa em 0
    
    def send_update(self):
        self.seq_num += 1  # INCREMENTAR (TENS DE PROGRAMAR!)
        
        message = {
            "type": "MISSION_UPDATE",
            "seq_num": self.seq_num,  # Identificador único
            "rover_id": "R-001",
            ...
        }
        
        self.send_with_ack(message)
```

---

### 6. **Timeouts**
**UDP:** Não tem. Socket fica bloqueado para sempre.  
**Tu implementas:**
```python
import socket

# Configurar timeout de 3 segundos (TENS DE PROGRAMAR!)
self.socket.settimeout(3.0)

try:
    # Esperar resposta
    data, addr = self.socket.recvfrom(4096)
except socket.timeout:
    # PASSARAM 3 SEGUNDOS SEM RESPOSTA! (TENS DE TRATAR!)
    print("Timeout! Retransmitindo...")
    # Enviar outra vez
```

---

### 7. **NACK (Negative Acknowledgment)**
**UDP:** Não existe.  
**Tu implementas:**
```python
def handle_message(self, message, addr):
    # Verificar checksum
    if not verify_checksum(message):
        # CHECKSUM INVÁLIDO! (TENS DE ENVIAR NACK!)
        nack = {
            "type": "NACK",
            "seq_num": message["seq_num"],
            "reason": "INVALID_CHECKSUM"
        }
        self.socket.sendto(json.dumps(nack).encode(), addr)
        return
    
    # Checksum OK -> processar mensagem
    ...
```

---

## 📊 Comparação: O que cada protocolo faz

| Funcionalidade | TCP (grátis) | UDP (base) | Tu implementas (ML) |
|----------------|--------------|------------|---------------------|
| **Enviar/Receber bytes** | ✅ | ✅ | - |
| **Confirmação (ACK)** | ✅ | ❌ | ✅ **TU PROGRAMAS** |
| **Retransmissão** | ✅ | ❌ | ✅ **TU PROGRAMAS** |
| **Ordem dos pacotes** | ✅ | ❌ | ✅ **TU PROGRAMAS** (seq_num) |
| **Deteção de duplicados** | ✅ | ❌ | ✅ **TU PROGRAMAS** |
| **Checksum dados** | Básico | Básico | ✅ **TU PROGRAMAS** (SHA256) |
| **Timeout** | ✅ | ❌ | ✅ **TU PROGRAMAS** (3s) |
| **NACK (erros)** | - | ❌ | ✅ **TU PROGRAMAS** |

---

## 💻 Exemplo Completo - Enviar Mensagem com Fiabilidade

### Lado do Rover (Cliente)

```python
import socket
import json
import time

class RoverML:
    def __init__(self, rover_id, mothership_ip):
        self.rover_id = rover_id
        self.mothership_ip = mothership_ip
        self.mothership_port = 5000
        self.seq_num = 0
        
        # Criar socket UDP
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.settimeout(3.0)  # ← TENS DE PROGRAMAR!
    
    def send_update(self, progress):
        """Enviar update com confirmação"""
        self.seq_num += 1  # ← TENS DE PROGRAMAR!
        
        # Criar mensagem
        message = {
            "type": "MISSION_UPDATE",
            "rover_id": self.rover_id,
            "mission_id": "M-001",
            "progress": progress,
            "seq_num": self.seq_num,
            "timestamp": int(time.time())
        }
        
        # Calcular checksum ← TENS DE PROGRAMAR!
        message["checksum"] = calculate_checksum(message)
        
        # Serializar JSON
        data = json.dumps(message).encode('utf-8')
        
        # ENVIAR COM RETRY ← TENS DE PROGRAMAR!
        return self.send_with_retry(data)
    
    def send_with_retry(self, data, max_retries=5):
        """Retransmissão automática - TU PROGRAMAS ISTO!"""
        for attempt in range(max_retries):
            print(f"Tentativa {attempt + 1}/{max_retries}")
            
            # Enviar pacote UDP
            self.socket.sendto(data, (self.mothership_ip, self.mothership_port))
            
            # ESPERAR ACK ← TENS DE PROGRAMAR!
            try:
                response_data, addr = self.socket.recvfrom(4096)
                response = json.loads(response_data.decode('utf-8'))
                
                # Verificar se é ACK ← TENS DE PROGRAMAR!
                if response["type"] == "ACK":
                    print("✓ ACK recebido!")
                    return True
                
                # Verificar se é NACK ← TENS DE PROGRAMAR!
                elif response["type"] == "NACK":
                    print(f"✗ NACK recebido: {response['reason']}")
                    # Dependendo da razão, pode retransmitir ou não
                    if response["reason"] == "INVALID_CHECKSUM":
                        continue  # Tentar outra vez
                    else:
                        return False  # Erro fatal
                        
            except socket.timeout:
                # TIMEOUT! ← TENS DE PROGRAMAR!
                print(f"✗ Timeout após 3s")
                continue  # Próxima tentativa
        
        # Falhou após todas as tentativas
        print("✗ Falhou após 5 tentativas")
        return False
```

---

### Lado da Nave-Mãe (Servidor)

```python
import socket
import json

class MothershipML:
    def __init__(self):
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.bind(('0.0.0.0', 5000))
        
        # DETEÇÃO DE DUPLICADOS ← TENS DE PROGRAMAR!
        self.received_seq = {}  # {rover_id: [seq_nums]}
    
    def listen(self):
        """Loop principal"""
        print("Servidor ML a escutar na porta 5000...")
        
        while True:
            # Receber mensagem UDP
            data, addr = self.socket.recvfrom(4096)
            
            try:
                message = json.loads(data.decode('utf-8'))
                self.handle_message(message, addr)
            except json.JSONDecodeError:
                # JSON INVÁLIDO ← TENS DE TRATAR!
                self.send_nack(0, "MALFORMED_MESSAGE", addr)
    
    def handle_message(self, message, addr):
        """Processar mensagem - TU PROGRAMAS ISTO!"""
        
        # 1. VERIFICAR CHECKSUM ← TENS DE PROGRAMAR!
        if not verify_checksum(message):
            print("✗ Checksum inválido!")
            self.send_nack(message["seq_num"], "INVALID_CHECKSUM", addr)
            return
        
        # 2. VERIFICAR DUPLICADOS ← TENS DE PROGRAMAR!
        if self.is_duplicate(message):
            print(f"⚠ Duplicado detectado: seq_num={message['seq_num']}")
            # Enviar ACK na mesma (cliente pode estar à espera)
            self.send_ack(message["seq_num"], addr)
            return
        
        # 3. PROCESSAR MENSAGEM
        print(f"✓ Mensagem válida: {message['type']}")
        
        if message["type"] == "MISSION_UPDATE":
            # Atualizar estado da missão
            print(f"  Rover {message['rover_id']}: {message['progress']}%")
        
        # 4. ENVIAR ACK ← TENS DE PROGRAMAR!
        self.send_ack(message["seq_num"], addr)
    
    def is_duplicate(self, message):
        """Detetar duplicados - TU PROGRAMAS ISTO!"""
        rover_id = message.get("rover_id")
        seq_num = message.get("seq_num")
        
        if rover_id not in self.received_seq:
            self.received_seq[rover_id] = []
        
        if seq_num in self.received_seq[rover_id]:
            return True  # Já processámos
        
        # Adicionar à lista (manter últimos 100)
        self.received_seq[rover_id].append(seq_num)
        self.received_seq[rover_id] = self.received_seq[rover_id][-100:]
        
        return False
    
    def send_ack(self, seq_num, addr):
        """Enviar confirmação - TU PROGRAMAS ISTO!"""
        ack = {
            "type": "ACK",
            "seq_num": seq_num,
            "checksum": "..."
        }
        ack["checksum"] = calculate_checksum(ack)
        
        data = json.dumps(ack).encode('utf-8')
        self.socket.sendto(data, addr)
        print(f"  → ACK enviado (seq_num={seq_num})")
    
    def send_nack(self, seq_num, reason, addr):
        """Enviar rejeição - TU PROGRAMAS ISTO!"""
        nack = {
            "type": "NACK",
            "seq_num": seq_num,
            "reason": reason
        }
        nack["checksum"] = calculate_checksum(nack)
        
        data = json.dumps(nack).encode('utf-8')
        self.socket.sendto(data, addr)
        print(f"  → NACK enviado (reason={reason})")
```

---

## 🎯 Resumo: O que TU tens de programar

### ✅ Mecanismos de Fiabilidade (todos em Python!)

1. **Números de sequência:** 
   - Variável `seq_num` que incrementa a cada mensagem
   - Guardar último `seq_num` recebido de cada rover

2. **ACK/NACK:**
   - Função `send_ack()` - enviar confirmação
   - Função `send_nack()` - enviar rejeição com razão
   - Lógica para esperar ACK após enviar mensagem

3. **Checksum:**
   - Função `calculate_checksum()` - SHA256 do JSON
   - Função `verify_checksum()` - validar dados recebidos

4. **Timeouts:**
   - `socket.settimeout(3.0)` - configurar timeout
   - `try/except socket.timeout` - capturar timeout
   - Lógica de retransmissão

5. **Retransmissão:**
   - Loop de retry (máximo 5 tentativas)
   - Reenviar mensagem se não receber ACK

6. **Deteção de duplicados:**
   - Dicionário `{rover_id: [seq_nums]}`
   - Verificar se `seq_num` já foi processado
   - Enviar ACK mas não reprocessar

---

## 🆚 Comparação com TCP

### Se fosse TCP (Fase 4 - TelemetryStream)

```python
# TCP - NÃO PRECISAS PROGRAMAR ISTO!
import socket

# Cliente
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect(('10.0.0.1', 6000))
sock.sendall(json.dumps(telemetry).encode())  # TCP garante entrega!

# Servidor
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(('0.0.0.0', 6000))
server.listen(5)
conn, addr = server.accept()
data = conn.recv(4096)  # TCP garante ordem e integridade!

# ✅ ACK, retransmissão, ordem → AUTOMÁTICO!
# ✅ Checksum básico → AUTOMÁTICO!
# ❌ Mas... ainda precisas verificar dados aplicacionais (opcional)
```

**Diferença:**
- **TCP:** Python faz tudo por ti (ACK, retry, ordem)
- **UDP:** TU programas tudo do zero!

---

## 📚 Código Já Pronto

Todo o código está em `fase2_exemplos_codigo.md`:
- ✅ Classe `RoverML` completa com retry
- ✅ Classe `MothershipML` completa com ACK/NACK
- ✅ Funções `calculate_checksum()` e `verify_checksum()`
- ✅ Gestão de timeouts e duplicados

**Podes copiar diretamente e adaptar!**

---

## ❓ Perguntas Frequentes

### P: "Mas o UDP não tem checksum?"
**R:** Tem um checksum mínimo no header UDP, mas:
- Não valida o conteúdo JSON
- Podes querer validação mais forte (SHA256)
- Deves implementar à mesma para aprender!

### P: "Posso usar bibliotecas prontas?"
**R:** Depende do professor, mas o objetivo é:
- ✅ Usar `socket` (standard library)
- ✅ Usar `json` (standard library)
- ✅ Usar `hashlib` (standard library)
- ❌ Não usar bibliotecas de alto nível (ex: ZeroMQ, RabbitMQ)

### P: "É muito código?"
**R:** Aproximadamente:
- Classe cliente: ~200 linhas
- Classe servidor: ~300 linhas
- Utils (checksum): ~50 linhas
- **Total: ~550 linhas** (mas já está pronto em `fase2_exemplos_codigo.md`!)

---

**Última Atualização:** 29 de Outubro de 2025  
**Conclusão:** SIM, tens de programar TUDO! Mas já tens o código pronto para copiar. 😊
