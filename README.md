# EvoTac Lab - Jogo da Velha com Algoritmo Genetico

> Projeto academico de Inteligencia Artificial e Computacao Evolutiva
> Implementado em Python com interface desktop em Tkinter e visualizacao com Matplotlib

## Visao Geral

Este projeto implementa um sistema completo de **jogo da velha com agentes inteligentes**, incluindo um **agente genetico** que aprende a jogar por evolucao. Em vez de depender apenas de regras fixas, o comportamento do agente pode emergir de um processo evolutivo baseado em:

- selecao por torneio
- crossover
- mutacao
- elitismo

O resultado e um ambiente pratico para:

- jogar contra a maquina
- comparar diferentes tipos de agentes
- acompanhar a evolucao do fitness ao longo das geracoes
- gerar graficos para analise experimental

## O que o projeto entrega

- Motor completo do jogo da velha
- Tres agentes implementados:
  - `AgenteAleatorio`
  - `AgenteHeuristico`
  - `AgenteGenetico`
- Algoritmo genetico com 4 estrategias de crossover
- Interface grafica com abas para jogar, evoluir e executar torneio
- Script de smoke test para validacao rapida
- Script para geracao automatica dos graficos do experimento
- Estrutura de projeto organizada para repositorio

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

Contem a logica central do jogo:

- criacao do tabuleiro
- validacao de jogadas
- aplicacao de movimentos
- deteccao de vencedor

### `src/evotac/agents.py`

Define os tres perfis de jogador:

- `AgenteAleatorio`: escolhe qualquer casa valida
- `AgenteHeuristico`: usa regras classicas como vencer, bloquear, centro e cantos
- `AgenteGenetico`: avalia cada jogada com base em um cromossomo de pesos

### `src/evotac/genetic_algorithm.py`

Implementa o processo evolutivo:

- avaliacao de fitness
- selecao por torneio
- mutacao
- elitismo
- crossovers:
  - ponto unico
  - dois pontos
  - uniforme
  - aritmetico

### `src/evotac/ui.py`

Interface desktop com tres fluxos principais:

- Jogar contra a maquina
- Evoluir o agente genetico em tempo real
- Rodar torneio entre agentes

### `scripts/smoke_test.py`

Executa um teste rapido para confirmar que:

- os agentes jogam corretamente
- o algoritmo genetico evolui sem quebrar
- o torneio finaliza com placar

### `scripts/generate_charts.py`

Gera automaticamente os graficos do experimento em `assets/charts/`.

## Requisitos

- Python 3.9 ou superior
- Tkinter
- Matplotlib

Instalacao da dependencia externa:

```bash
pip install -r requirements.txt
```

## Como Executar

### 1. Rodar a interface grafica

```bash
python main.py
```

Essa e a melhor forma de explorar o projeto, porque permite:

- jogar manualmente contra o agente
- treinar o agente genetico
- comparar o desempenho dos agentes

### 2. Rodar o smoke test

```bash
python scripts/smoke_test.py
```

Esse script serve para uma verificacao rapida do sistema inteiro no terminal.

### 3. Gerar os graficos do experimento

```bash
python scripts/generate_charts.py
```

Os arquivos gerados ficam em:

- `assets/charts/grafico_evolucao.png`
- `assets/charts/grafico_comparacao_crossover.png`
- `assets/charts/grafico_torneio.png`

## Fluxo Recomendado de Uso

Se voce quer validar o projeto de ponta a ponta, a sequencia recomendada e:

1. Executar `python scripts/smoke_test.py`
2. Executar `python main.py`
3. Treinar o agente na aba de evolucao
4. Jogar contra o agente treinado
5. Rodar o torneio final
6. Gerar os graficos com `python scripts/generate_charts.py`

## Como o Agente Genetico Decide

O `AgenteGenetico` usa um cromossomo com pesos que influenciam a avaliacao de cada jogada. Entre os criterios avaliados estao:

- vencer imediatamente
- bloquear vitoria adversaria
- ocupar o centro
- ocupar cantos
- ocupar laterais
- criar fork
- bloquear fork adversario
- reforcar alinhamentos proprios
- evitar linhas ja dominadas pelo adversario

Esses pesos sao ajustados indiretamente pelo algoritmo genetico ao longo das geracoes.

## O que os Graficos Mostram

### `grafico_evolucao.png`

Mostra a evolucao do fitness ao longo das geracoes, incluindo:

- melhor individuo
- media da populacao
- faixa entre pior e melhor fitness

### `grafico_comparacao_crossover.png`

Compara o desempenho medio das diferentes estrategias de crossover ao longo do treinamento.

### `grafico_torneio.png`

Resume o desempenho final dos agentes em numero de:

- vitorias
- empates
- derrotas

## Casos de Uso

Este repositorio e util para:

- demonstracao academica de computacao evolutiva
- estudo de heuristicas em jogos simples
- comparacao entre agentes fixos e agentes aprendidos
- base para expandir para outros jogos de tabuleiro

## Licenca

Este projeto esta sob a licenca MIT. Consulte o arquivo [LICENSE](LICENSE).
