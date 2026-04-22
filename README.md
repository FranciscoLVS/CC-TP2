# Visão Geral do Projeto de Simulação de Missão Espacial

Este projeto simula um sistema de comunicação entre múltiplos rovers, uma nave-mãe e uma estação de controlo em terra, utilizando o emulador de rede CORE para criar uma topologia de rede realista com potencial para perda de pacotes.

## Arquitetura

O sistema é composto pelos seguintes componentes principais:

- **Nave-Mãe**: Atua como o hub central, recebendo dados dos rovers e expondo uma API para o controlo em terra.
  - **Servidor de Telemetria (TCP)**: Recebe dados de telemetria dos rovers de forma fiável.
  - **Servidor de Machine Learning (UDP)**: Recebe dados de ML dos rovers, onde a velocidade é mais crítica que a fiabilidade.
  - **API Server (HTTP)**: Fornece endpoints para a estação de controlo em terra monitorizar e interagir com o sistema.

- **Rovers**: Veículos simulados que recolhem e enviam dados para a nave-mãe.
  - **Cliente de Telemetria**: Envia dados de estado (ex: nível de bateria) para o servidor de telemetria.
  - **Cliente de Machine Learning**: Envia dados para o servidor de ML.

- **Controlo em Terra**: Uma estação cliente que interage com a API da nave-mãe para monitorizar o estado da missão e dos rovers.

- **Rede CORE**: A simulação da rede é feita através do CORE, permitindo a configuração de topologias complexas e a introdução de condições de rede adversas, como a perda de pacotes, para testar a resiliência do sistema.

## Funcionalidades

- **Comunicação Multi-protocolo**: Utiliza TCP para dados críticos (telemetria) e UDP para dados menos críticos (ML), otimizando a comunicação.
- **Simulação de Rede Realista**: O uso do CORE permite simular uma rede com múltiplos nós e links com características específicas (ex: packet loss).
- **Monitorização e Controlo Remoto**: A estação de controlo em terra pode obter informações sobre a missão e os rovers através de uma API REST.
- **Testes Automatizados**: Inclui scripts de teste para validar cenários específicos, como bateria fraca e retransmissão de dados.

Para mais detalhes sobre como executar e testar o projeto, consulte o [GUIA_UTILIZACAO.md](GUIA_UTILIZACAO.md).
