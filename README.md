# EvoTac Lab - Jogo da Velha com Algoritmo Genético

> Projeto acadêmico de Inteligência Artificial e Computação Evolutiva.
> Implementado em Python, com interface desktop em Tkinter e visualização com Matplotlib.

## Visão Geral

Este projeto implementa um sistema completo de **jogo da velha com agentes inteligentes**, incluindo um **agente genético** que aprende a jogar por evolução. Em vez de depender apenas de regras fixas, o comportamento do agente pode emergir de um processo evolutivo baseado em:

- seleção por torneio
- crossover
- mutação
- elitismo

O resultado é um ambiente prático para:

- jogar contra a máquina
- comparar diferentes tipos de agentes
- acompanhar a evolução do fitness ao longo das gerações
- gerar gráficos para análise experimental

## O Que o Projeto Entrega

- Motor completo do jogo da velha
- Três agentes implementados:
  - `AgenteAleatorio`
  - `AgenteHeuristico`
  - `AgenteGenetico`
- Algoritmo genético com 4 estratégias de crossover
- Interface gráfica com abas para jogar, evoluir e executar torneio
- Script de smoke test para validação rápida
- Script para geração automática dos gráficos do experimento
- Estrutura de projeto organizada para repositório

## Estrutura do Projeto

```text
.
|-- assets/
|   `-- charts/
|       |-- grafico_comparacao_crossover.png
|       |-- grafico_evolucao.png
|       `-- grafico_torneio.png
|-- scripts/
|   |-- generate_charts.py
|   `-- smoke_test.py
|-- src/
|   `-- evotac/
|       |-- __init__.py
|       |-- agents.py
|       |-- game.py
|       |-- genetic_algorithm.py
|       `-- ui.py
|-- .gitignore
|-- LICENSE
|-- main.py
|-- README.md
`-- requirements.txt
```

## Arquitetura

### `src/evotac/game.py`

Contém a lógica central do jogo:

- criação do tabuleiro
- validação de jogadas
- aplicação de movimentos
- detecção de vencedor

### `src/evotac/agents.py`

Define os três perfis de jogador:

- `AgenteAleatorio`: escolhe qualquer casa válida
- `AgenteHeuristico`: usa regras clássicas, como vencer, bloquear, centro e cantos
- `AgenteGenetico`: avalia cada jogada com base em um cromossomo de pesos

### `src/evotac/genetic_algorithm.py`

Implementa o processo evolutivo:

- avaliação de fitness
- seleção por torneio
- mutação
- elitismo
- crossovers:
  - ponto único
  - dois pontos
  - uniforme
  - aritmético

### `src/evotac/ui.py`

Interface desktop com três fluxos principais:

- jogar contra a máquina
- evoluir o agente genético em tempo real
- rodar torneio entre agentes

### `scripts/smoke_test.py`

Executa um teste rápido para confirmar que:

- os agentes jogam corretamente
- o algoritmo genético evolui sem quebrar
- o torneio finaliza com placar

### `scripts/generate_charts.py`

Gera automaticamente os gráficos do experimento em `assets/charts/`.

## Requisitos

- Python 3.9 ou superior
- Tkinter
- Matplotlib

Instalação da dependência externa:

```bash
pip install -r requirements.txt
```

## Como Executar

### 1. Rodar a interface gráfica

```bash
python main.py
```

Essa é a melhor forma de explorar o projeto, porque permite:

- jogar manualmente contra o agente
- treinar o agente genético
- comparar o desempenho dos agentes

### 2. Rodar o smoke test

```bash
python scripts/smoke_test.py
```

Esse script serve para uma verificação rápida do sistema inteiro no terminal.

### 3. Gerar os gráficos do experimento

```bash
python scripts/generate_charts.py
```

Os arquivos gerados ficam em:

- `assets/charts/grafico_evolucao.png`
- `assets/charts/grafico_comparacao_crossover.png`
- `assets/charts/grafico_torneio.png`

## Fluxo Recomendado de Uso

Se você quiser validar o projeto de ponta a ponta, a sequência recomendada é:

1. Executar `python scripts/smoke_test.py`
2. Executar `python main.py`
3. Treinar o agente na aba de evolução
4. Jogar contra o agente treinado
5. Rodar o torneio final
6. Gerar os gráficos com `python scripts/generate_charts.py`

## Como o Agente Genético Decide

O `AgenteGenetico` usa um cromossomo com pesos que influenciam a avaliação de cada jogada. Entre os critérios avaliados, estão:

- vencer imediatamente
- bloquear vitória adversária
- ocupar o centro
- ocupar cantos
- ocupar laterais
- criar fork
- bloquear fork adversário
- reforçar alinhamentos próprios
- evitar linhas já dominadas pelo adversário

Esses pesos são ajustados indiretamente pelo algoritmo genético ao longo das gerações.

## O Que os Gráficos Mostram

### `grafico_evolucao.png`

Mostra a evolução do fitness ao longo das gerações, incluindo:

- melhor indivíduo
- média da população
- faixa entre pior e melhor fitness

### `grafico_comparacao_crossover.png`

Compara o desempenho médio das diferentes estratégias de crossover ao longo do treinamento.

### `grafico_torneio.png`

Resume o desempenho final dos agentes em número de:

- vitórias
- empates
- derrotas

## Casos de Uso

Este repositório é útil para:

- demonstração acadêmica de computação evolutiva
- estudo de heurísticas em jogos simples
- comparação entre agentes fixos e agentes aprendidos
- base para expandir para outros jogos de tabuleiro

## Licença

Este projeto está sob a licença MIT. Consulte o arquivo [LICENSE](LICENSE).
