"""
jogo.py
Logica do Jogo da Velha (tabuleiro 3x3).

Codificacao do tabuleiro:
    0  = casa vazia
    1  = jogador X
    -1 = jogador O

O tabuleiro e representado como uma lista de 9 inteiros, indices 0 a 8:

    0 | 1 | 2
    ---------
    3 | 4 | 5
    ---------
    6 | 7 | 8
"""

VAZIO = 0
X = 1
O = -1

LINHAS_VENCEDORAS = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),   # linhas
    (0, 3, 6), (1, 4, 7), (2, 5, 8),   # colunas
    (0, 4, 8), (2, 4, 6),              # diagonais
]


def tabuleiro_vazio():
    """Cria um tabuleiro vazio."""
    return [VAZIO] * 9


def jogadas_validas(tabuleiro):
    """Retorna lista de indices das casas vazias."""
    return [i for i, casa in enumerate(tabuleiro) if casa == VAZIO]


def verificar_vencedor(tabuleiro):
    """
    Retorna:
        X  (1)  se X venceu
        O (-1) se O venceu
        0       se empate (sem vencedor e sem jogadas)
        None    se o jogo ainda nao terminou
    """
    for a, b, c in LINHAS_VENCEDORAS:
        if tabuleiro[a] != VAZIO and tabuleiro[a] == tabuleiro[b] == tabuleiro[c]:
            return tabuleiro[a]
    if VAZIO not in tabuleiro:
        return 0  # empate
    return None  # jogo continua


def aplicar_jogada(tabuleiro, posicao, jogador):
    """Retorna um novo tabuleiro com a jogada aplicada."""
    novo = list(tabuleiro)
    novo[posicao] = jogador
    return novo


def imprimir_tabuleiro(tabuleiro):
    """Imprime o tabuleiro no terminal (util para depuracao)."""
    simbolos = {VAZIO: " ", X: "X", O: "O"}
    linhas = []
    for i in range(0, 9, 3):
        linha = " | ".join(simbolos[tabuleiro[j]] for j in range(i, i + 3))
        linhas.append(" " + linha)
    print("\n-----------\n".join(linhas))
    print()
