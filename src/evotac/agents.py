"""
agentes.py
Diferentes tipos de jogadores para o Jogo da Velha.

1. AgenteAleatorio   : joga em qualquer casa vazia ao acaso.
2. AgenteHeuristico  : aplica regras simples (vence se puder, bloqueia, centro, cantos).
3. AgenteGenetico    : decide com base em um cromossomo de 9 pesos heuristicos.

Todos os agentes implementam o metodo:
    escolher_jogada(tabuleiro, jogador) -> int (indice 0..8)
"""

import random
from .game import (
    VAZIO, X, O, LINHAS_VENCEDORAS,
    jogadas_validas, verificar_vencedor, aplicar_jogada,
)


# ===========================================================
# 1. AGENTE ALEATORIO
# ===========================================================
class AgenteAleatorio:
    """Joga em qualquer casa vazia, sem estrategia."""

    nome = "Aleatorio"

    def escolher_jogada(self, tabuleiro, jogador):
        return random.choice(jogadas_validas(tabuleiro))


# ===========================================================
# 2. AGENTE HEURISTICO SIMPLES
# ===========================================================
class AgenteHeuristico:
    """
    Aplica regras classicas em ordem de prioridade:
        1. Vence se puder
        2. Bloqueia se o adversario for vencer
        3. Joga no centro
        4. Joga em um canto
        5. Joga em qualquer outra casa
    """

    nome = "Heuristico"

    def escolher_jogada(self, tabuleiro, jogador):
        adversario = -jogador

        # 1. Vence se puder
        for pos in jogadas_validas(tabuleiro):
            if verificar_vencedor(aplicar_jogada(tabuleiro, pos, jogador)) == jogador:
                return pos

        # 2. Bloqueia o adversario
        for pos in jogadas_validas(tabuleiro):
            if verificar_vencedor(aplicar_jogada(tabuleiro, pos, adversario)) == adversario:
                return pos

        # 3. Joga no centro
        if tabuleiro[4] == VAZIO:
            return 4

        # 4. Joga em um canto livre
        for canto in [0, 2, 6, 8]:
            if tabuleiro[canto] == VAZIO:
                return canto

        # 5. Joga em qualquer casa livre (lateral)
        return random.choice(jogadas_validas(tabuleiro))


# ===========================================================
# 3. AGENTE GENETICO
# ===========================================================
class AgenteGenetico:
    """
    O cromossomo possui 9 genes (floats entre 0 e 1) que representam
    pesos para 9 caracteristicas que o agente avalia ao escolher onde jogar.

    Pesos:
        cromossomo[0] = peso para "jogar vencendo agora"
        cromossomo[1] = peso para "bloquear vitoria adversaria"
        cromossomo[2] = peso para "ocupar o centro"
        cromossomo[3] = peso para "ocupar um canto"
        cromossomo[4] = peso para "ocupar uma lateral"
        cromossomo[5] = peso para "criar uma fork" (dois caminhos de vitoria)
        cromossomo[6] = peso para "bloquear uma fork adversaria"
        cromossomo[7] = peso para "alinhar-se em uma linha com peca propria"
        cromossomo[8] = peso para "evitar linha onde o adversario ja tem peca"

    Para escolher a jogada, o agente avalia cada casa vazia e atribui uma
    pontuacao baseada na combinacao desses pesos. Joga na casa com maior nota.
    """

    nome = "Genetico"

    def __init__(self, cromossomo=None):
        if cromossomo is None:
            cromossomo = [random.random() for _ in range(9)]
        self.cromossomo = list(cromossomo)
        self.fitness = 0.0

    # ----- avaliacoes auxiliares -----
    @staticmethod
    def _vence_jogando(tabuleiro, pos, jogador):
        return verificar_vencedor(aplicar_jogada(tabuleiro, pos, jogador)) == jogador

    @staticmethod
    def _cria_fork(tabuleiro, pos, jogador):
        """Retorna True se, apos jogar em pos, o jogador tiver duas ou mais ameacas
        de vitoria simultaneas (duas linhas em que faltaria so uma casa para vencer)."""
        novo = aplicar_jogada(tabuleiro, pos, jogador)
        ameacas = 0
        for a, b, c in LINHAS_VENCEDORAS:
            casas = [novo[a], novo[b], novo[c]]
            if casas.count(jogador) == 2 and casas.count(VAZIO) == 1:
                ameacas += 1
        return ameacas >= 2

    @staticmethod
    def _alinhamento_proprio(tabuleiro, pos, jogador):
        """Conta quantas linhas potenciais (sem peca adversaria)
        passam pela casa e ja tem peca do jogador."""
        contador = 0
        for a, b, c in LINHAS_VENCEDORAS:
            if pos not in (a, b, c):
                continue
            casas = [tabuleiro[a], tabuleiro[b], tabuleiro[c]]
            if -jogador not in casas and jogador in casas:
                contador += 1
        return contador

    @staticmethod
    def _linha_com_adversario(tabuleiro, pos, jogador):
        """Conta quantas linhas que passam por pos ja tem peca adversaria."""
        contador = 0
        for a, b, c in LINHAS_VENCEDORAS:
            if pos not in (a, b, c):
                continue
            casas = [tabuleiro[a], tabuleiro[b], tabuleiro[c]]
            if -jogador in casas:
                contador += 1
        return contador

    # ----- escolha da jogada -----
    def escolher_jogada(self, tabuleiro, jogador):
        adversario = -jogador
        candidatas = jogadas_validas(tabuleiro)
        cantos = {0, 2, 6, 8}
        laterais = {1, 3, 5, 7}

        melhor_pos = candidatas[0]
        melhor_nota = -float("inf")

        for pos in candidatas:
            c = self.cromossomo
            nota = 0.0

            if self._vence_jogando(tabuleiro, pos, jogador):
                nota += 100 * c[0]

            if self._vence_jogando(tabuleiro, pos, adversario):
                nota += 50 * c[1]

            if pos == 4:
                nota += 5 * c[2]

            if pos in cantos:
                nota += 3 * c[3]

            if pos in laterais:
                nota += 1 * c[4]

            if self._cria_fork(tabuleiro, pos, jogador):
                nota += 20 * c[5]

            if self._cria_fork(tabuleiro, pos, adversario):
                nota += 15 * c[6]

            nota += self._alinhamento_proprio(tabuleiro, pos, jogador) * 2 * c[7]
            nota -= self._linha_com_adversario(tabuleiro, pos, jogador) * 1 * c[8]

            if nota > melhor_nota:
                melhor_nota = nota
                melhor_pos = pos

        return melhor_pos


def jogar_partida(agente_x, agente_o, log=False):
    """
    Executa uma partida entre dois agentes.
    Retorna:
        resultado: X (1), O (-1) ou 0 (empate)
        numero_jogadas: int
    """
    from .game import tabuleiro_vazio
    tab = tabuleiro_vazio()
    jogador_atual = X
    n_jogadas = 0

    while True:
        agente = agente_x if jogador_atual == X else agente_o
        pos = agente.escolher_jogada(tab, jogador_atual)
        if pos not in jogadas_validas(tab):
            # jogada invalida: o agente perde por desistencia
            return -jogador_atual, n_jogadas
        tab = aplicar_jogada(tab, pos, jogador_atual)
        n_jogadas += 1

        if log:
            from .game import imprimir_tabuleiro
            print(f"Jogador {'X' if jogador_atual == X else 'O'} jogou em {pos}:")
            imprimir_tabuleiro(tab)

        resultado = verificar_vencedor(tab)
        if resultado is not None:
            return resultado, n_jogadas

        jogador_atual = -jogador_atual
