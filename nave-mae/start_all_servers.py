"""
Start All Servers - Iniciar ML + TS + API em paralelo
Trabalho Prático 2 - Comunicações por Computador
Fase 5 - Sistema Completo

Este script inicia:
- MissionLink Server (UDP binário, porta 5000)
- TelemetryStream Server (TCP binário, porta 5001)
- API Observation Server (HTTP REST/JSON, porta 8080)

Todos os servidores rodam em threads separadas com logs coloridos.
"""
import sys
import threading
import time
import signal

# Importar servidores
from ml_Server_binary import MissionLinkServer
from telemetry_server_binary import TelemetryServer
from api_server_http import APIServer


# ========================
# CORES ANSI
# ========================

class Colors:
    """Códigos de cor ANSI"""
    RESET = '\033[0m'
    BOLD = '\033[1m'
    
    # Cores de texto
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    
    # Backgrounds
    BG_RED = '\033[41m'
    BG_GREEN = '\033[42m'
    BG_YELLOW = '\033[43m'
    BG_BLUE = '\033[44m'


# ========================
# CONFIGURAÇÃO
# ========================

ML_HOST = '0.0.0.0'
ML_PORT = 5000

TS_HOST = '0.0.0.0'
TS_PORT = 6000

API_HOST = '0.0.0.0'
API_PORT = 8080

AUTO_GENERATE_MISSIONS = True  # Gerar missões automaticamente


# ========================
# LOGGING SETUP
# ========================

LOG_DIR = "logs"
LOG_FILE_SERVER = f"{LOG_DIR}/nave-mae.log"

def setup_logging(log_file):
    """Redireciona stdout e stderr para um ficheiro de log e para a consola."""
    import os
    
    # Criar diretoria de logs se não existir
    os.makedirs(LOG_DIR, exist_ok=True)
    
    # Manter uma referência ao stdout e stderr originais
    original_stdout = sys.stdout
    original_stderr = sys.stderr
    
    # Abrir o ficheiro de log em modo 'append'
    log_f = open(log_file, 'a', encoding='utf-8')
    
    class Tee:
        """Classe que duplica a saída para a consola e para o ficheiro."""
        def __init__(self, console, file):
            self.console = console
            self.file = file
        
        def write(self, message):
            self.console.write(message)
            self.file.write(message)
            self.flush()
        
        def flush(self):
            self.console.flush()
            self.file.flush()
            
        def fileno(self):
            # Necessário para que signal.signal funcione corretamente
            return self.console.fileno()

    # Redirecionar stdout e stderr
    sys.stdout = Tee(original_stdout, log_f)
    sys.stderr = Tee(original_stderr, log_f)
    
    print(f"\n{Colors.BOLD}{Colors.YELLOW}[LOGGING] A saída será guardada em: {log_file}{Colors.RESET}")


# ========================
# FUNÇÕES AUXILIARES
# ========================

def print_banner():
    """Mostrar banner inicial"""
    print(f"\n{Colors.BOLD}{Colors.CYAN}{'=' * 70}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.CYAN}🚀 MARS ROVER SYSTEM - COMPLETE STACK{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.CYAN}{'=' * 70}{Colors.RESET}")
    print(f"{Colors.GREEN}MissionLink Server (UDP):{Colors.RESET}    {ML_HOST}:{ML_PORT}")
    print(f"{Colors.BLUE}TelemetryStream Server (TCP):{Colors.RESET} {TS_HOST}:{TS_PORT}")
    print(f"{Colors.MAGENTA}API Observation Server (TCP):{Colors.RESET} {API_HOST}:{API_PORT}")
    print(f"{Colors.BOLD}{Colors.CYAN}{'=' * 70}{Colors.RESET}\n")


def print_instructions():
    """Mostrar instruções de uso"""
    print(f"\n{Colors.BOLD}{Colors.YELLOW}📋 INSTRUÇÕES:{Colors.RESET}")
    print(f"{Colors.YELLOW}{'─' * 70}{Colors.RESET}")
    print(f"  {Colors.GREEN}1.{Colors.RESET} Servidores iniciados - aguardando conexões...")
    print(f"  {Colors.GREEN}2.{Colors.RESET} Execute o rover em outro terminal (localhost):")
    print(f"     {Colors.CYAN}python3 rover/ml_Client_binary.py R-001 127.0.0.1 5000 6000{Colors.RESET}")
    print(f"  {Colors.GREEN} {Colors.RESET} Ou no CORE (ajustar IP para 10.0.10.20):")
    print(f"     {Colors.CYAN}python3 rover/ml_Client_binary.py R-001 10.0.10.20 5000 6000{Colors.RESET}")
    print(f"  {Colors.GREEN}3.{Colors.RESET} Consulte status via Ground Control (localhost):")
    print(f"     {Colors.CYAN}python3 ground-control/gc_client_http.py --rovers{Colors.RESET}")
    print(f"     {Colors.CYAN}python3 ground-control/gc_client_http.py --telemetry R-001{Colors.RESET}")
    print(f"     {Colors.CYAN}python3 ground-control/gc_client_http.py --status{Colors.RESET}")
    print(f"  {Colors.GREEN} {Colors.RESET} No CORE (especificar --host):")
    print(f"     {Colors.CYAN}python3 ground-control/gc_client_http.py --host 10.0.5.21 --status{Colors.RESET}")
    print(f"  {Colors.RED}4.{Colors.RESET} Pressione {Colors.BOLD}Ctrl+C{Colors.RESET} para parar todos os servidores")
    print(f"{Colors.YELLOW}{'─' * 70}{Colors.RESET}\n")


# ========================
# THREADS DOS SERVIDORES
# ========================

def run_ml_server(ml_server):
    """
    Thread do MissionLink Server
    
    Args:
        ml_server: Instância do MissionLinkServer
    """
    try:
        ml_server.run()
    except Exception as e:
        print(f"{Colors.RED}[ML Server] ❌ Erro fatal: {e}{Colors.RESET}")


def run_ts_server(ts_server):
    """
    Thread do TelemetryStream Server
    
    Args:
        ts_server: Instância do TelemetryServer
    """
    try:
        ts_server.start()
    except Exception as e:
        print(f"{Colors.BLUE}[TS Server] ❌ Erro fatal: {e}{Colors.RESET}")


def run_api_server(api_server):
    """
    Thread do API Server
    
    Args:
        api_server: Instância do APIServer
    """
    try:
        api_server.run()
    except Exception as e:
        print(f"{Colors.MAGENTA}[API Server] ❌ Erro fatal: {e}{Colors.RESET}")


# ========================
# MAIN
# ========================

def main():
    """Entry point"""
    
    # Configurar logging para ficheiro
    setup_logging(LOG_FILE_SERVER)
    
    print_banner()
    
    # =================================
    # Inicializar Estado Partilhado
    # =================================
    
    # Criar instâncias dos servidores
    print(f"{Colors.BOLD}🔧 Inicializando servidores...{Colors.RESET}\n")
    
    ml_server = MissionLinkServer(
        host=ML_HOST,
        port=ML_PORT,
        auto_generate_missions=AUTO_GENERATE_MISSIONS
    )
    print(f"{Colors.GREEN}✓ MissionLink Server criado{Colors.RESET}")
    
    ts_server = TelemetryServer(
        host=TS_HOST,
        port=TS_PORT
    )
    print(f"{Colors.BLUE}✓ TelemetryStream Server criado{Colors.RESET}")
    
    api_server = APIServer(
        host=API_HOST,
        port=API_PORT,
        ml_server=ml_server,
        ts_server=ts_server
    )
    print(f"{Colors.MAGENTA}✓ API Observation Server criado{Colors.RESET}")
    
    # Criar threads
    print(f"\n{Colors.BOLD}🚀 Iniciando threads dos servidores...{Colors.RESET}\n")
    
    ml_thread = threading.Thread(target=run_ml_server, args=(ml_server,), daemon=False)
    ts_thread = threading.Thread(target=run_ts_server, args=(ts_server,), daemon=False)
    api_thread = threading.Thread(target=run_api_server, args=(api_server,), daemon=False)
    
    # Iniciar threads
    ml_thread.start()
    time.sleep(0.5)  # Pequeno delay para logs não se sobreporem
    
    ts_thread.start()
    time.sleep(0.5)
    
    api_thread.start()
    time.sleep(0.5)
    
    # Aguardar que todos os servidores estejam online
    time.sleep(1)
    
    # Mostrar instruções
    print_instructions()
    
    # Configurar handler para Ctrl+C
    def signal_handler(sig, frame):
        print(f"\n\n{Colors.YELLOW}⚠️  Sinal de interrupção recebido{Colors.RESET}")
        print(f"{Colors.BOLD}🛑 Encerrando todos os servidores...{Colors.RESET}\n")
        
        # Parar servidores
        ml_server.running = False
        ts_server.stop()
        api_server.stop()
        
        print(f"{Colors.GREEN}✓ Todos os servidores encerrados{Colors.RESET}")
        print(f"{Colors.BOLD}👋 Até breve!{Colors.RESET}\n")
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    
    # Manter main thread ativa
    try:
        while True:
            time.sleep(1)
            
            # Verificar se threads ainda estão vivas
            if not ml_thread.is_alive():
                print(f"{Colors.RED}[FATAL] MissionLink thread terminou{Colors.RESET}")
                break
            if not ts_thread.is_alive():
                print(f"{Colors.RED}[FATAL] TelemetryStream thread terminou{Colors.RESET}")
                break
            if not api_thread.is_alive():
                print(f"{Colors.RED}[FATAL] API Server thread terminou{Colors.RESET}")
                break
    
    except KeyboardInterrupt:
        signal_handler(None, None)
    
    except Exception as e:
        print(f"\n{Colors.RED}❌ Erro inesperado: {e}{Colors.RESET}")
        ml_server.running = False
        ts_server.stop()
        api_server.stop()
        sys.exit(1)


if __name__ == "__main__":
    main()
