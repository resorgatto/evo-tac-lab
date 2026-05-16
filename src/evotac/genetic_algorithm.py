"""
algoritmo_genetico.py
Implementacao do Algoritmo Genetico para evoluir AgentesGeneticos.

Operadores implementados:
    - Selecao: torneio
    - Crossover: ponto unico, dois pontos, uniforme, aritmetico (4 estrategias)
    - Mutacao: gaussiana com probabilidade por gene

A cada geracao:
    1. Avalia o fitness de cada individuo (torneio contra varios oponentes)
    2. Aplica elitismo (mantem os N melhores)
    3. Gera o restante da nova populacao por crossover + mutacao
"""

import random
import copy
from .agents import (
    AgenteGenetico, AgenteAleatorio, AgenteHeuristico, jogar_partida,
)
from .game import X, O


# ===========================================================
# AVALIACAO DE FITNESS
# ===========================================================
def avaliar_fitness(individuo, n_partidas_por_oponente=4):
    """
    Joga partidas contra agentes-base e contra um agente aleatorio,
    atribuindo pontuacao:
        +3 por vitoria
        +1 por empate
        -2 por derrota
        +0.5 se vitoria em poucas jogadas (eficiencia ofensiva)
        +0.3 se nao perder em poucas jogadas (defesa)
    """
    aleatorio = AgenteAleatorio()
    heuristico = AgenteHeuristico()
    pontos = 0.0

    oponentes = [aleatorio, heuristico]

    for oponente in oponentes:
        for partida in range(n_partidas_por_oponente):
            # alterna quem comeca
            if partida % 2 == 0:
                resultado, n_jogadas = jogar_partida(individuo, oponente)
                meu_lado = X
            else:
                resultado, n_jogadas = jogar_partida(oponente, individuo)
                meu_lado = O

            if resultado == meu_lado:
                pontos += 3
                if n_jogadas <= 5:
                    pontos += 0.5
            elif resultado == 0:
                pontos += 1
            else:
                pontos -= 2
                if n_jogadas <= 5:
                    pontos -= 0.3

    individuo.fitness = pontos
    return pontos


# ===========================================================
# SELECAO
# ===========================================================
def selecao_torneio(populacao, k=3):
    """Seleciona o melhor entre k individuos sorteados ao acaso."""
    competidores = random.sample(populacao, k)
    return max(competidores, key=lambda ind: ind.fitness)


# ===========================================================
# CROSSOVERS (multiplas estrategias)
# ===========================================================
def crossover_ponto_unico(pai1, pai2):
    """Corte em uma posicao; filho herda metade de cada pai."""
    ponto = random.randint(1, 8)
    filho1 = pai1.cromossomo[:ponto] + pai2.cromossomo[ponto:]
    filho2 = pai2.cromossomo[:ponto] + pai1.cromossomo[ponto:]
    return AgenteGenetico(filho1), AgenteGenetico(filho2)


def crossover_dois_pontos(pai1, pai2):
    """Dois cortes; troca o segmento do meio entre os pais."""
    p1, p2 = sorted(random.sample(range(1, 9), 2))
    filho1 = pai1.cromossomo[:p1] + pai2.cromossomo[p1:p2] + pai1.cromossomo[p2:]
    filho2 = pai2.cromossomo[:p1] + pai1.cromossomo[p1:p2] + pai2.cromossomo[p2:]
    return AgenteGenetico(filho1), AgenteGenetico(filho2)


def crossover_uniforme(pai1, pai2):
    """Cada gene tem 50% de chance de vir de cada pai."""
    filho1, filho2 = [], []
    for g1, g2 in zip(pai1.cromossomo, pai2.cromossomo):
        if random.random() < 0.5:
            filho1.append(g1)
            filho2.append(g2)
        else:
            filho1.append(g2)
            filho2.append(g1)
    return AgenteGenetico(filho1), AgenteGenetico(filho2)


def crossover_aritmetico(pai1, pai2, alpha=0.5):
    """Cada gene do filho e uma media ponderada dos pais."""
    filho1 = [alpha * g1 + (1 - alpha) * g2
              for g1, g2 in zip(pai1.cromossomo, pai2.cromossomo)]
    filho2 = [(1 - alpha) * g1 + alpha * g2
              for g1, g2 in zip(pai1.cromossomo, pai2.cromossomo)]
    return AgenteGenetico(filho1), AgenteGenetico(filho2)


ESTRATEGIAS_CROSSOVER = {
    "ponto_unico": crossover_ponto_unico,
    "dois_pontos": crossover_dois_pontos,
    "uniforme":    crossover_uniforme,
    "aritmetico":  crossover_aritmetico,
}


# ===========================================================
# MUTACAO
# ===========================================================
def mutacao(individuo, taxa=0.1, intensidade=0.2):
    """
    Para cada gene, com probabilidade 'taxa', soma uma perturbacao
    aleatoria de magnitude controlada por 'intensidade'.
    Mantem genes no intervalo [0, 1].
    """
    novo_cromossomo = []
    for gene in individuo.cromossomo:
        if random.random() < taxa:
            gene = gene + random.uniform(-intensidade, intensidade)
            gene = max(0.0, min(1.0, gene))
        novo_cromossomo.append(gene)
    individuo.cromossomo = novo_cromossomo
    return individuo


# ===========================================================
# CICLO EVOLUTIVO
# ===========================================================
def evoluir(
    tamanho_populacao=30,
    geracoes=40,
    taxa_mutacao=0.15,
    intensidade_mutacao=0.25,
    elitismo=2,
    estrategia_crossover="uniforme",
    callback=None,
    seed=None,
):
    """
    Executa o algoritmo genetico e retorna o historico e o melhor individuo.

    callback(geracao, melhor_fitness, media_fitness, melhor_individuo) -> None
        permite que a interface grafica acompanhe a evolucao em tempo real.
    """
    if seed is not None:
        random.seed(seed)

    crossover_fn = ESTRATEGIAS_CROSSOVER[estrategia_crossover]

    # populacao inicial aleatoria
    populacao = [AgenteGenetico() for _ in range(tamanho_populacao)]
    for ind in populacao:
        avaliar_fitness(ind)

    historico = {
        "melhor_fitness": [],
        "media_fitness":  [],
        "pior_fitness":   [],
        "melhor_cromossomo_por_geracao": [],
    }

    for g in range(geracoes):
        populacao.sort(key=lambda ind: ind.fitness, reverse=True)

        fitness_lista = [ind.fitness for ind in populacao]
        melhor = fitness_lista[0]
        media = sum(fitness_lista) / len(fitness_lista)
        pior = fitness_lista[-1]
        historico["melhor_fitness"].append(melhor)
        historico["media_fitness"].append(media)
        historico["pior_fitness"].append(pior)
        historico["melhor_cromossomo_por_geracao"].append(
            list(populacao[0].cromossomo)
        )

        if callback is not None:
            callback(g, melhor, media, populacao[0])

        # elitismo: melhores passam direto
        nova_populacao = [copy.deepcopy(populacao[i]) for i in range(elitismo)]

        # preencher o restante com filhos
        while len(nova_populacao) < tamanho_populacao:
            pai1 = selecao_torneio(populacao)
            pai2 = selecao_torneio(populacao)
            filho1, filho2 = crossover_fn(pai1, pai2)
            filho1 = mutacao(filho1, taxa_mutacao, intensidade_mutacao)
            filho2 = mutacao(filho2, taxa_mutacao, intensidade_mutacao)
            nova_populacao.append(filho1)
            if len(nova_populacao) < tamanho_populacao:
                nova_populacao.append(filho2)

        # avalia a nova geracao
        for ind in nova_populacao[elitismo:]:
            avaliar_fitness(ind)
        # os elites ja tem fitness; reaplicamos para estabilidade do ranking
        for ind in nova_populacao[:elitismo]:
            avaliar_fitness(ind)

        populacao = nova_populacao

    # avaliacao final
    populacao.sort(key=lambda ind: ind.fitness, reverse=True)
    melhor_individuo = populacao[0]
    return melhor_individuo, populacao, historico


# ===========================================================
# TORNEIO ENTRE AGENTES
# ===========================================================
def torneio(agentes, n_partidas=10):
    """
    Realiza um torneio todos-contra-todos.
    Retorna um dicionario nome -> {vitorias, empates, derrotas, pontos}.
    """
    placar = {a.nome: {"vitorias": 0, "empates": 0, "derrotas": 0, "pontos": 0}
              for a in agentes}

    for i, a1 in enumerate(agentes):
        for j, a2 in enumerate(agentes):
            if i == j:
                continue
            for k in range(n_partidas):
                resultado, _ = jogar_partida(a1, a2)
                if resultado == X:
                    placar[a1.nome]["vitorias"] += 1
                    placar[a2.nome]["derrotas"] += 1
                    placar[a1.nome]["pontos"] += 3
                elif resultado == O:
                    placar[a2.nome]["vitorias"] += 1
                    placar[a1.nome]["derrotas"] += 1
                    placar[a2.nome]["pontos"] += 3
                else:
                    placar[a1.nome]["empates"] += 1
                    placar[a2.nome]["empates"] += 1
                    placar[a1.nome]["pontos"] += 1
                    placar[a2.nome]["pontos"] += 1
    return placar
