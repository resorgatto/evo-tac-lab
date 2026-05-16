"""
testar.py
Roteiro de testes simples para validar o sistema antes da interface grafica.
Roda algumas geracoes, mostra a evolucao e um torneio final.
"""

import random
from pathlib import Path
import sys


ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from evotac.agents import AgenteAleatorio, AgenteHeuristico, jogar_partida
from evotac.genetic_algorithm import evoluir, torneio


def main():
    random.seed(42)
    print("=" * 60)
    print("SMOKE TEST - EvoTac Lab")
    print("=" * 60)

    # 1. Roda uma partida entre Aleatorio e Heuristico
    print("\n[1] Partida: Aleatorio (X) x Heuristico (O)")
    resultado, n_jog = jogar_partida(AgenteAleatorio(), AgenteHeuristico())
    print(f"    Resultado: {resultado}  Jogadas: {n_jog}")

    # 2. Roda 5 geracoes para validar o ciclo evolutivo
    print("\n[2] Rodando 5 geracoes (populacao 12) - sanity check")
    melhor, _, hist = evoluir(
        tamanho_populacao=12,
        geracoes=5,
        seed=42,
        estrategia_crossover="uniforme",
    )
    for g, (mb, md) in enumerate(zip(hist["melhor_fitness"], hist["media_fitness"])):
        print(f"    Geracao {g+1:2d}: melhor={mb:6.2f}  media={md:6.2f}")
    print(f"    Cromossomo final do melhor: "
          f"{[round(x, 2) for x in melhor.cromossomo]}")

    # 3. Torneio final
    print("\n[3] Torneio (cada par joga 10 partidas):")
    melhor.nome = "Genetico_Evoluido"
    placar = torneio(
        [AgenteAleatorio(), AgenteHeuristico(), melhor],
        n_partidas=10,
    )
    print(f"    {'Agente':<22} V   E   D   Pts")
    for nome, p in placar.items():
        print(f"    {nome:<22} {p['vitorias']:>2}  {p['empates']:>2}  "
              f"{p['derrotas']:>2}  {p['pontos']:>3}")

    print("\nOK - sistema funcionando.")


if __name__ == "__main__":
    main()
