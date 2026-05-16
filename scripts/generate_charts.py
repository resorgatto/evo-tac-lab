"""
gerar_graficos.py
Roda uma evolucao real e salva graficos para o relatorio.
"""
from pathlib import Path
import random
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"
CHARTS_DIR = ROOT_DIR / "assets" / "charts"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from evotac.agents import AgenteAleatorio, AgenteHeuristico
from evotac.genetic_algorithm import evoluir, torneio


def main():
    random.seed(123)
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    # Evolucao principal (uniforme)
    print("Rodando evolucao com crossover uniforme...")
    melhor, _, hist_uni = evoluir(
        tamanho_populacao=30, geracoes=40,
        taxa_mutacao=0.15, elitismo=2,
        estrategia_crossover="uniforme", seed=123,
    )

    # Comparacao entre estrategias de crossover (varias execucoes por estrategia)
    print("Comparando estrategias de crossover...")
    historicos = {}
    for estrat in ["ponto_unico", "dois_pontos", "uniforme", "aritmetico"]:
        # media de 5 execucoes da MEDIA POPULACIONAL para suavizar o aleatorio
        somas = None
        for s in range(5):
            _, _, h = evoluir(
                tamanho_populacao=20, geracoes=30,
                taxa_mutacao=0.15, elitismo=2,
                estrategia_crossover=estrat, seed=1000 + s,
            )
            if somas is None:
                somas = list(h["media_fitness"])
            else:
                somas = [a + b for a, b in zip(somas, h["media_fitness"])]
        medias = [s / 5 for s in somas]
        historicos[estrat] = medias

    # Grafico 1: evolucao melhor x media
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=110)
    ax.plot(hist_uni["melhor_fitness"], label="Melhor", color="#1f3a5f", linewidth=2)
    ax.plot(hist_uni["media_fitness"],  label="Media",  color="#c0392b",
            linewidth=1.5, linestyle="--")
    ax.fill_between(range(len(hist_uni["melhor_fitness"])),
                    hist_uni["pior_fitness"], hist_uni["melhor_fitness"],
                    color="#1f3a5f", alpha=0.08, label="Faixa pior-melhor")
    ax.set_xlabel("Geracao")
    ax.set_ylabel("Fitness")
    ax.set_title("Evolucao do fitness ao longo das geracoes (crossover uniforme)")
    ax.legend(loc="lower right")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "grafico_evolucao.png")
    plt.close(fig)

    # Grafico 2: comparacao de crossovers
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=110)
    cores = {"ponto_unico": "#1f3a5f", "dois_pontos": "#c0392b",
             "uniforme":    "#2c8c4a", "aritmetico":  "#d68910"}
    for estrat, curva in historicos.items():
        ax.plot(curva, label=estrat, color=cores[estrat], linewidth=2)
    ax.set_xlabel("Geracao")
    ax.set_ylabel("Fitness medio da populacao (media de 5 execucoes)")
    ax.set_title("Comparacao entre estrategias de crossover")
    ax.legend(loc="lower right")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "grafico_comparacao_crossover.png")
    plt.close(fig)

    # Grafico 3: torneio final (barras)
    melhor.nome = "Genetico_Evoluido"
    placar = torneio(
        [AgenteAleatorio(), AgenteHeuristico(), melhor], n_partidas=20,
    )
    nomes = list(placar.keys())
    vitorias = [placar[n]["vitorias"] for n in nomes]
    empates  = [placar[n]["empates"]  for n in nomes]
    derrotas = [placar[n]["derrotas"] for n in nomes]

    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=110)
    x = range(len(nomes))
    w = 0.25
    ax.bar([i - w for i in x], vitorias, width=w, color="#2c8c4a", label="Vitorias")
    ax.bar(x,                 empates,  width=w, color="#d68910", label="Empates")
    ax.bar([i + w for i in x], derrotas, width=w, color="#c0392b", label="Derrotas")
    ax.set_xticks(list(x))
    ax.set_xticklabels(nomes)
    ax.set_ylabel("Numero de partidas")
    ax.set_title("Desempenho no torneio (20 partidas por par)")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(CHARTS_DIR / "grafico_torneio.png")
    plt.close(fig)

    print("Graficos gerados:")
    print("  grafico_evolucao.png")
    print("  grafico_comparacao_crossover.png")
    print("  grafico_torneio.png")
    print()
    print(f"Cromossomo final do melhor: {[round(g, 3) for g in melhor.cromossomo]}")
    print(f"Fitness final: {melhor.fitness:.2f}")
    print()
    print("Placar do torneio:")
    for n, p in sorted(placar.items(), key=lambda x: x[1]['pontos'], reverse=True):
        print(f"  {n:<22} V={p['vitorias']:>2}  E={p['empates']:>2}  "
              f"D={p['derrotas']:>2}  Pts={p['pontos']}")


if __name__ == "__main__":
    main()
