# Trabalho Prático 2  
**Comunicações por Computador**  
Universidade do Minho  
Licenciatura em Engenharia Informática  
Outubro 2025

---

## 1. Introdução

Nos últimos anos, a comunicação de dados tornou-se fundamental em diversos domínios, desde a gestão de redes de computadores até aplicações espaciais avançadas. O desenvolvimento de protocolos de comunicação robustos e eficientes é crucial em ambientes onde a fiabilidade e o desempenho são imperativos. Este trabalho prático visa explorar e aprofundar o conhecimento dos alunos sobre esses aspetos, com foco específico na comunicação entre uma Nave-Mãe e rovers numa missão espacial simulada.

### 1.1 Contexto da Missão

Imagine uma missão espacial onde uma Nave-Mãe, localizada em órbita de um planeta, deve coordenar e monitorizar múltiplos rovers que operam na superfície do planeta. A comunicação entre a Nave-Mãe e os rovers é vital para o sucesso da missão. A Nave-Mãe envia comandos e missões para os rovers e, por sua vez, os rovers enviam dados de monitorização contínuos e confirmações de execução de volta para a Nave-Mãe. Para simular este cenário, será usada uma topologia de rede que inclui uma Nave-Mãe, uma rede de satélites atuando como routers intermediários, e os rovers.

### 1.2 Desafios de Comunicação

Numa missão espacial, a comunicação pode ser afetada por diversos fatores, como atrasos na rede, perda de pacotes e interferências. Neste cenário, a comunicação deve ser realizada de forma eficiente e confiável. Portanto, os protocolos de comunicação devem ser projetados para lidar com esses desafios. Em particular, o trabalho prático abordará os seguintes aspetos:

- **Comunicação Crítica via UDP (MissionLink - ML):** Envolve o envio de missões da Nave-Mãe para os rovers e a receção de confirmações dos rovers. O UDP será utilizado, exigindo que os alunos implementem mecanismos adicionais para garantir a entrega e integridade dos pacotes a nível aplicacional, dada a natureza não confiável do UDP.
- **Comunicação de Monitorização via TCP (TelemetryStream - TS):** Os dados de monitorização contínuos, como posições e estado dos rovers, serão enviados via TCP, que oferece garantias de entrega e ordem dos pacotes.
- **Interface de Observação (Ground Control):** A Nave-Mãe deve expor uma API de Observação, acessível através de HTTP ou WebSockets/SSE, que disponibiliza informação sobre missões e telemetria em tempo real. Um novo nó da topologia, designado Ground Control, irá consumir esta API e apresentar os dados de forma legível.

Num cenário real, o MissionLink (ML) utilizaria TCP para garantir a fiabilidade da comunicação crítica, enquanto o TelemetryStream (TS) poderia ser implementado com UDP para otimizar a transmissão de dados contínuos. No entanto, para este trabalho, o objetivo é que os alunos desenvolvam mecanismos de fiabilidade para um protocolo aplicacional que use UDP na camada de transporte, complementado com a experiência de desenvolver uma API de observação para integrar os dados de missão e telemetria num ponto central de visualização.

### 1.3 Objetivos do Trabalho

Os objetivos principais são:

- Desenvolver um protocolo aplicacional (MissionLink - ML) sobre UDP para comunicação crítica, robusto e confiável.
- Implementar um protocolo aplicacional (TelemetryStream - TS) sobre TCP para comunicação de dados de monitorização.
- Configurar e simular a topologia de rede utilizando o CORE, incluindo a Nave-Mãe, a malha de satélites e os rovers.
- Desenvolver uma API de Observação na Nave-Mãe, acessível via HTTP ou WebSockets/SSE.
- Desenvolver uma aplicação Ground Control capaz de consumir a API de Observação e apresentar os dados dos rovers e missões de forma legível.

---

## 2. Duração e Entregas

### 2.1 Duração do Trabalho

O trabalho prático tem duração de 8 semanas. Durante este período, os alunos devem desenvolver e testar os protocolos aplicacionais, configurar a topologia de rede no CORE e preparar a documentação necessária. O trabalho deve ser realizado em grupos de 3 alunos.

### 2.2 Documentação a Ser Submetida

Os alunos devem preparar e submeter os seguintes documentos e arquivos através da plataforma de e-learning:

- **Relatório Final:**
    - Descrição detalhada da implementação dos protocolos MissionLink e TelemetryStream.
    - Especificação completa da API de Observação exposta pela Nave-Mãe.
    - Resultados dos testes realizados, incluindo cenários com diferentes níveis de latência e perda de pacotes.
    - Reflexão crítica sobre limitações encontradas e potenciais melhorias.
- **Ambiente CORE Configurado:**
    - Arquivo de configuração da topologia de rede no CORE.
    - Descrição das configurações aplicadas e scripts auxiliares utilizados.
- **Código Fonte:**
    - Todo o código desenvolvido para os protocolos aplicacionais, Nave-Mãe, rovers e Ground Control.
    - Instruções claras sobre como compilar, executar e testar cada componente.

### 2.3 Local de Submissão

Todos os documentos e arquivos devem ser submetidos através da plataforma de e-learning designada para a UC de Comunicações por Computador.

---

## 3. Definição de Missão para o MissionLink (ML)

Uma missão é uma ordem enviada pela Nave-Mãe, via ML, para um rover, com o objetivo de explorar uma área geográfica e executar uma tarefa definida. O protocolo MissionLink deve transportar, a nível aplicacional, toda a informação necessária para que o rover compreenda e execute a missão atribuída.

**Requisitos mínimos das mensagens de missão:**

- Identificação da Missão: cada missão deve possuir um identificador único.
- Área Geográfica: incluir informação sobre a área a explorar.
- Tarefa: especificar a ação a realizar.
- Duração: indicar o tempo máximo permitido para execução.
- Atualizações: definir como e com que frequência o rover reporta progresso e estado à Nave-Mãe.

**Exemplo ilustrativo:**

- ID da Missão: M-00# Trabalho Prático 2  
**Comunicações por Computador**  
Universidade do Minho  
Licenciatura em Engenharia Informática  
Outubro 2025

---

## 1. Introdução

Nos últimos anos, a comunicação de dados tornou-se fundamental em diversos domínios, desde a gestão de redes de computadores até aplicações espaciais avançadas. O desenvolvimento de protocolos de comunicação robustos e eficientes é crucial em ambientes onde a fiabilidade e o desempenho são imperativos. Este trabalho prático visa explorar e aprofundar o conhecimento dos alunos sobre esses aspetos, com foco específico na comunicação entre uma Nave-Mãe e rovers numa missão espacial simulada.

### 1.1 Contexto da Missão

Imagine uma missão espacial onde uma Nave-Mãe, localizada em órbita de um planeta, deve coordenar e monitorizar múltiplos rovers que operam na superfície do planeta. A comunicação entre a Nave-Mãe e os rovers é vital para o sucesso da missão. A Nave-Mãe envia comandos e missões para os rovers e, por sua vez, os rovers enviam dados de monitorização contínuos e confirmações de execução de volta para a Nave-Mãe. Para simular este cenário, será usada uma topologia de rede que inclui uma Nave-Mãe, uma rede de satélites atuando como routers intermediários, e os rovers.

### 1.2 Desafios de Comunicação

Numa missão espacial, a comunicação pode ser afetada por diversos fatores, como atrasos na rede, perda de pacotes e interferências. Neste cenário, a comunicação deve ser realizada de forma eficiente e confiável. Portanto, os protocolos de comunicação devem ser projetados para lidar com esses desafios. Em particular, o trabalho prático abordará os seguintes aspetos:

- **Comunicação Crítica via UDP (MissionLink - ML):** Envolve o envio de missões da Nave-Mãe para os rovers e a receção de confirmações dos rovers. O UDP será utilizado, exigindo que os alunos implementem mecanismos adicionais para garantir a entrega e integridade dos pacotes a nível aplicacional, dada a natureza não confiável do UDP.
- **Comunicação de Monitorização via TCP (TelemetryStream - TS):** Os dados de monitorização contínuos, como posições e estado dos rovers, serão enviados via TCP, que oferece garantias de entrega e ordem dos pacotes.
- **Interface de Observação (Ground Control):** A Nave-Mãe deve expor uma API de Observação, acessível através de HTTP ou WebSockets/SSE, que disponibiliza informação sobre missões e telemetria em tempo real. Um novo nó da topologia, designado Ground Control, irá consumir esta API e apresentar os dados de forma legível.

Num cenário real, o MissionLink (ML) utilizaria TCP para garantir a fiabilidade da comunicação crítica, enquanto o TelemetryStream (TS) poderia ser implementado com UDP para otimizar a transmissão de dados contínuos. No entanto, para este trabalho, o objetivo é que os alunos desenvolvam mecanismos de fiabilidade para um protocolo aplicacional que use UDP na camada de transporte, complementado com a experiência de desenvolver uma API de observação para integrar os dados de missão e telemetria num ponto central de visualização.

### 1.3 Objetivos do Trabalho

Os objetivos principais são:

- Desenvolver um protocolo aplicacional (MissionLink - ML) sobre UDP para comunicação crítica, robusto e confiável.
- Implementar um protocolo aplicacional (TelemetryStream - TS) sobre TCP para comunicação de dados de monitorização.
- Configurar e simular a topologia de rede utilizando o CORE, incluindo a Nave-Mãe, a malha de satélites e os rovers.
- Desenvolver uma API de Observação na Nave-Mãe, acessível via HTTP ou WebSockets/SSE.
- Desenvolver uma aplicação Ground Control capaz de consumir a API de Observação e apresentar os dados dos rovers e missões de forma legível.

---

## 2. Duração e Entregas

### 2.1 Duração do Trabalho

O trabalho prático tem duração de 8 semanas. Durante este período, os alunos devem desenvolver e testar os protocolos aplicacionais, configurar a topologia de rede no CORE e preparar a documentação necessária. O trabalho deve ser realizado em grupos de 3 alunos.

### 2.2 Documentação a Ser Submetida

Os alunos devem preparar e submeter os seguintes documentos e arquivos através da plataforma de e-learning:

- **Relatório Final:**
    - Descrição detalhada da implementação dos protocolos MissionLink e TelemetryStream.
    - Especificação completa da API de Observação exposta pela Nave-Mãe.
    - Resultados dos testes realizados, incluindo cenários com diferentes níveis de latência e perda de pacotes.
    - Reflexão crítica sobre limitações encontradas e potenciais melhorias.
- **Ambiente CORE Configurado:**
    - Arquivo de configuração da topologia de rede no CORE.
    - Descrição das configurações aplicadas e scripts auxiliares utilizados.
- **Código Fonte:**
    - Todo o código desenvolvido para os protocolos aplicacionais, Nave-Mãe, rovers e Ground Control.
    - Instruções claras sobre como compilar, executar e testar cada componente.

### 2.3 Local de Submissão

Todos os documentos e arquivos devem ser submetidos através da plataforma de e-learning designada para a UC de Comunicações por Computador.

---

## 3. Definição de Missão para o MissionLink (ML)

Uma missão é uma ordem enviada pela Nave-Mãe, via ML, para um rover, com o objetivo de explorar uma área geográfica e executar uma tarefa definida. O protocolo MissionLink deve transportar, a nível aplicacional, toda a informação necessária para que o rover compreenda e execute a missão atribuída.

**Requisitos mínimos das mensagens de missão:**

- Identificação da Missão: cada missão deve possuir um identificador único.
- Área Geográfica: incluir informação sobre a área a explorar.
- Tarefa: especificar a ação a realizar.
- Duração: indicar o tempo máximo permitido para execução.
- Atualizações: definir como e com que frequência o rover reporta progresso e estado à Nave-Mãe.

**Exemplo ilustrativo:**

- ID da Missão: M-001
- Área Geográfica: região delimitada pelas coordenadas (x1, y1) a (x2, y2)
- Tarefa: Captura de imagens
- Duração: 30 minutos
- Atualizações: a cada 120 segundos

---

## 4. Dados de Monitorização - TelemetryStream (TS)

Os rovers devem reportar dados de monitorização continuamente para garantir que estão a operar corretamente. Estes dados serão enviados utilizando o protocolo TelemetryStream (TS), via TCP.

**Requisitos mínimos das mensagens de telemetria:**

- Identificação do Rover
- Posição
- Estado Operacional

**Exemplo ilustrativo:**

- ID do Rover: R-002
- Posição: (x, y, z)
- Estado Operacional: em missão
- Bateria: 75%
- Velocidade: 1.5 m/s

---

## 5. Comunicação entre o Rover e a Nave-Mãe

A comunicação será realizada através de dois protocolos distintos: MissionLink (ML) para envio e gestão de missões, e TelemetryStream (TS) para monitorização contínua dos rovers. A Nave-Mãe atua como servidor e os rovers como clientes.

### 5.1 Protocolo MissionLink (ML) - UDP

- O rover solicita uma missão à Nave-Mãe.
- A Nave-Mãe responde com os parâmetros da missão.
- O rover reporta o progresso da missão.
- Devem ser implementados mecanismos de controlo para compensar as limitações do UDP (números de sequência, confirmações de receção, retransmissão de pacotes, etc.).

### 5.2 Protocolo TelemetryStream (TS) - TCP

- Estabelecimento de ligação confiável entre rover e Nave-Mãe.
- Envio periódico de dados de monitorização.
- Capacidade de lidar com múltiplos rovers em paralelo.

---

## 6. Interface de Observação e Ground Control

### 6.1 API de Observação na Nave-Mãe

A Nave-Mãe deve expor uma API de Observação, acessível por outros nós da rede, permitindo consultar o estado atual do sistema em tempo real.

- Lista de rovers ativos e respetivo estado.
- Lista de missões (ativas e concluídas).
- Últimos dados de telemetria recebidos.

A API pode ser implementada via HTTP (REST) ou comunicação em tempo real (WebSockets ou SSE).

### 6.2 Nó Ground Control

Deve ser adicionado à topologia um nó Ground Control, ligado à Nave-Mãe, que consome a API de Observação e apresenta a operação da missão ao utilizador.

- Apresentação dos rovers em operação e respetivo estado.
- Missões atribuídas e progresso.
- Valores de telemetria mais recentes.

A forma de apresentação é livre (linha de comandos, interface gráfica simples, aplicação web).

---

## 7. Ambiente de Testes e Topologia

Os alunos devem configurar e testar o sistema no ambiente de emulação CORE, simulando a topologia de rede entre a Nave-Mãe e os rovers, bem como qualquer infraestrutura intermediária.

**Nota:** A topologia configurada no ambiente CORE é totalmente estática. O movimento dos rovers será simulado apenas a nível da aplicação.

### 7.1 Requisitos Mínimos de Topologia

- Nave-Mãe como servidor para ML (UDP) e TS (TCP), e fornecedor da API de Observação.
- Pelo menos dois rovers como clientes.
- Pelo menos uma rede de satélites/routers intermediários.
- Um nó adicional de Ground Control.

### 7.2 Decisões de Design dos Grupos

- Topologia detalhada (número de satélites, ligações, estrutura).
- Configuração de latência, perda e variação de atraso nos links.
- Frequência de envio de telemetria e atualizações de missão.
- Forma de apresentar a mobilidade dos rovers no Ground Control (opcional).

### 7.3 Testes a Realizar

- Cenários com latência e perda de pacotes.
- Situações com múltiplos rovers em paralelo.
- Avaliação da fiabilidade do MissionLink (UDP).

---

## 8. Plano de Desenvolvimento

O trabalho tem duração de 8 semanas. Cada grupo deve organizar o seu plano de trabalho autonomamente, garantindo o cumprimento das fases principais:

**Fases de Desenvolvimento:**

1. Preparação e Ambiente: Estudo do enunciado, instalação das ferramentas e configuração inicial do CORE.
2. Design dos Protocolos: Definição dos protocolos ML (UDP) e TS (TCP), formatos de mensagem, mecanismos de controlo, diagrama de sequência e troca de mensagens. Definição da API de Observação.
3. Implementação do MissionLink (ML): Comunicação entre Nave-Mãe e rovers para atribuição e execução de missões.
4. Implementação do TelemetryStream (TS): Comunicação contínua de telemetria dos rovers para a Nave-Mãe.
5. Implementação da API de Observação e Ground Control.
6. Integração e Testes: Integração de todos os componentes com a topologia no CORE. Testes em diferentes cenários de rede.
7. Documentação e Revisão Final: Consolidação da documentação e do relatório final.

---
1
- Área Geográfica: região delimitada pelas coordenadas (x1, y1) a (x2, y2)
- Tarefa: Captura de imagens
- Duração: 30 minutos
- Atualizações: a cada 120 segundos

---

## 4. Dados de Monitorização - TelemetryStream (TS)

Os rovers devem reportar dados de monitorização continuamente para garantir que estão a operar corretamente. Estes dados serão enviados utilizando o protocolo TelemetryStream (TS), via TCP.

**Requisitos mínimos das mensagens de telemetria:**

- Identificação do Rover
- Posição
- Estado Operacional

**Exemplo ilustrativo:**

- ID do Rover: R-002
- Posição: (x, y, z)
- Estado Operacional: em missão
- Bateria: 75%
- Velocidade: 1.5 m/s

---

## 5. Comunicação entre o Rover e a Nave-Mãe

A comunicação será realizada através de dois protocolos distintos: MissionLink (ML) para envio e gestão de missões, e TelemetryStream (TS) para monitorização contínua dos rovers. A Nave-Mãe atua como servidor e os rovers como clientes.

### 5.1 Protocolo MissionLink (ML) - UDP

- O rover solicita uma missão à Nave-Mãe.
- A Nave-Mãe responde com os parâmetros da missão.
- O rover reporta o progresso da missão.
- Devem ser implementados mecanismos de controlo para compensar as limitações do UDP (números de sequência, confirmações de receção, retransmissão de pacotes, etc.).

### 5.2 Protocolo TelemetryStream (TS) - TCP

- Estabelecimento de ligação confiável entre rover e Nave-Mãe.
- Envio periódico de dados de monitorização.
- Capacidade de lidar com múltiplos rovers em paralelo.

---

## 6. Interface de Observação e Ground Control

### 6.1 API de Observação na Nave-Mãe

A Nave-Mãe deve expor uma API de Observação, acessível por outros nós da rede, permitindo consultar o estado atual do sistema em tempo real.

- Lista de rovers ativos e respetivo estado.
- Lista de missões (ativas e concluídas).
- Últimos dados de telemetria recebidos.

A API pode ser implementada via HTTP (REST) ou comunicação em tempo real (WebSockets ou SSE).

### 6.2 Nó Ground Control

Deve ser adicionado à topologia um nó Ground Control, ligado à Nave-Mãe, que consome a API de Observação e apresenta a operação da missão ao utilizador.

- Apresentação dos rovers em operação e respetivo estado.
- Missões atribuídas e progresso.
- Valores de telemetria mais recentes.

A forma de apresentação é livre (linha de comandos, interface gráfica simples, aplicação web).

---

## 7. Ambiente de Testes e Topologia

Os alunos devem configurar e testar o sistema no ambiente de emulação CORE, simulando a topologia de rede entre a Nave-Mãe e os rovers, bem como qualquer infraestrutura intermediária.

**Nota:** A topologia configurada no ambiente CORE é totalmente estática. O movimento dos rovers será simulado apenas a nível da aplicação.

### 7.1 Requisitos Mínimos de Topologia

- Nave-Mãe como servidor para ML (UDP) e TS (TCP), e fornecedor da API de Observação.
- Pelo menos dois rovers como clientes.
- Pelo menos uma rede de satélites/routers intermediários.
- Um nó adicional de Ground Control.

### 7.2 Decisões de Design dos Grupos

- Topologia detalhada (número de satélites, ligações, estrutura).
- Configuração de latência, perda e variação de atraso nos links.
- Frequência de envio de telemetria e atualizações de missão.
- Forma de apresentar a mobilidade dos rovers no Ground Control (opcional).

### 7.3 Testes a Realizar

- Cenários com latência e perda de pacotes.
- Situações com múltiplos rovers em paralelo.
- Avaliação da fiabilidade do MissionLink (UDP).

---

## 8. Plano de Desenvolvimento

O trabalho tem duração de 8 semanas. Cada grupo deve organizar o seu plano de trabalho autonomamente, garantindo o cumprimento das fases principais:

**Fases de Desenvolvimento:**

1. Preparação e Ambiente: Estudo do enunciado, instalação das ferramentas e configuração inicial do CORE.
2. Design dos Protocolos: Definição dos protocolos ML (UDP) e TS (TCP), formatos de mensagem, mecanismos de controlo, diagrama de sequência e troca de mensagens. Definição da API de Observação.
3. Implementação do MissionLink (ML): Comunicação entre Nave-Mãe e rovers para atribuição e execução de missões.
4. Implementação do TelemetryStream (TS): Comunicação contínua de telemetria dos rovers para a Nave-Mãe.
5. Implementação da API de Observação e Ground Control.
6. Integração e Testes: Integração de todos os componentes com a topologia no CORE. Testes em diferentes cenários de rede.
7. Documentação e Revisão Final: Consolidação da documentação e do relatório final.

---
