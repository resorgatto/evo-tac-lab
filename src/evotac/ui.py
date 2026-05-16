"""
interface.py
Interface grafica do projeto.

Tres abas:
    1. Jogar    - Voce contra um agente (Aleatorio / Heuristico / Genetico evoluido).
    2. Evoluir  - Roda o AG, mostra o grafico de evolucao em tempo real.
    3. Torneio  - Roda um torneio entre agentes e exibe a tabela.

Requer apenas: tkinter (incluso no Python) e matplotlib (para os graficos).
"""

import threading
import random
import tkinter as tk
from tkinter import ttk, messagebox

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from .game import (
    VAZIO, X, O,
    tabuleiro_vazio, jogadas_validas, verificar_vencedor, aplicar_jogada,
)
from .agents import (
    AgenteAleatorio, AgenteHeuristico, AgenteGenetico, jogar_partida,
)
from .genetic_algorithm import evoluir, torneio, ESTRATEGIAS_CROSSOVER


# Cores do tema
COR_FUNDO    = "#f5f7fa"
COR_PRIMARIA = "#1f3a5f"
COR_DESTAQUE = "#2c5282"
COR_X        = "#c0392b"
COR_O        = "#2980b9"
COR_VAZIA    = "#ffffff"
COR_HOVER    = "#e6f0fa"


class AplicacaoJogoVelha(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Jogo da Velha com Algoritmos Geneticos")
        self.geometry("900x720")
        self.configure(bg=COR_FUNDO)

        # estado compartilhado entre abas
        self.agente_genetico_treinado = None
        self.historico_evolucao = None

        self._construir_cabecalho()
        self._construir_abas()

    # -----------------------------------------------------
    def _construir_cabecalho(self):
        cab = tk.Frame(self, bg=COR_PRIMARIA, height=70)
        cab.pack(fill="x")
        cab.pack_propagate(False)

        tk.Label(
            cab,
            text="Jogo da Velha com Algoritmos Geneticos",
            font=("Helvetica", 18),
            bg=COR_PRIMARIA, fg="white",
        ).pack(side="left", padx=20, pady=10)

        tk.Label(
            cab,
            text="Renato Sorgatto  |  Bruno Cavalcante Pires",
            font=("Helvetica", 10),
            bg=COR_PRIMARIA, fg="#cccccc",
        ).pack(side="right", padx=20)

    def _construir_abas(self):
        self.abas = ttk.Notebook(self)
        self.abas.pack(fill="both", expand=True, padx=12, pady=12)

        self.aba_jogar   = AbaJogar(self.abas, self)
        self.aba_evoluir = AbaEvoluir(self.abas, self)
        self.aba_torneio = AbaTorneio(self.abas, self)

        self.abas.add(self.aba_jogar,   text=" 1. Jogar ")
        self.abas.add(self.aba_evoluir, text=" 2. Evoluir o AG ")
        self.abas.add(self.aba_torneio, text=" 3. Torneio ")


# ===========================================================
# ABA 1 - JOGAR
# ===========================================================
class AbaJogar(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, bg=COR_FUNDO)
        self.app = app
        self.tabuleiro = tabuleiro_vazio()
        self.botoes = []
        self.jogo_terminado = False
        self.jogador_humano = X   # por padrao humano e X
        self.oponente = None
        self._construir()

    def _construir(self):
        # painel esquerdo: tabuleiro
        esq = tk.Frame(self, bg=COR_FUNDO)
        esq.pack(side="left", padx=20, pady=20)

        tk.Label(
            esq,
            text="Jogue contra a maquina",
            font=("Helvetica", 14),
            bg=COR_FUNDO, fg=COR_PRIMARIA,
        ).pack(pady=(0, 12))

        tab_frame = tk.Frame(esq, bg=COR_PRIMARIA, padx=4, pady=4)
        tab_frame.pack()
        for i in range(9):
            btn = tk.Button(
                tab_frame, text=" ", font=("Helvetica", 36),
                width=3, height=1, bg=COR_VAZIA, fg=COR_X,
                relief="flat", borderwidth=0,
                command=lambda idx=i: self._jogada_humana(idx),
            )
            btn.grid(row=i // 3, column=i % 3, padx=3, pady=3, sticky="nsew")
            self.botoes.append(btn)

        self.status = tk.Label(
            esq, text="Selecione o oponente e clique em 'Novo jogo'",
            font=("Helvetica", 11),
            bg=COR_FUNDO, fg=COR_DESTAQUE,
        )
        self.status.pack(pady=15)

        # painel direito: controles
        dir_ = tk.Frame(self, bg=COR_FUNDO)
        dir_.pack(side="left", fill="y", padx=20, pady=20)

        tk.Label(
            dir_, text="Configuracoes da partida",
            font=("Helvetica", 13), bg=COR_FUNDO, fg=COR_PRIMARIA,
        ).pack(anchor="w", pady=(0, 10))

        tk.Label(dir_, text="Oponente:", bg=COR_FUNDO, font=("Helvetica", 11)).pack(anchor="w")
        self.var_oponente = tk.StringVar(value="Heuristico")
        for nome in ["Aleatorio", "Heuristico", "Genetico evoluido"]:
            tk.Radiobutton(
                dir_, text=nome, variable=self.var_oponente, value=nome,
                bg=COR_FUNDO, font=("Helvetica", 10), anchor="w",
            ).pack(anchor="w")

        tk.Label(dir_, text="Voce joga como:", bg=COR_FUNDO,
                 font=("Helvetica", 11)).pack(anchor="w", pady=(12, 0))
        self.var_lado = tk.StringVar(value="X (primeiro)")
        for lado in ["X (primeiro)", "O (segundo)"]:
            tk.Radiobutton(
                dir_, text=lado, variable=self.var_lado, value=lado,
                bg=COR_FUNDO, font=("Helvetica", 10), anchor="w",
            ).pack(anchor="w")

        tk.Button(
            dir_, text="Novo jogo",
            command=self._novo_jogo,
            bg=COR_PRIMARIA, fg="white",
            font=("Helvetica", 11), relief="flat",
            padx=20, pady=8,
        ).pack(anchor="w", pady=20)

        # legenda
        leg = tk.LabelFrame(
            dir_, text="Sobre os oponentes", bg=COR_FUNDO,
            fg=COR_PRIMARIA, font=("Helvetica", 10), padx=10, pady=10,
        )
        leg.pack(fill="x")
        tk.Label(
            leg, justify="left", bg=COR_FUNDO, font=("Helvetica", 9),
            text=(
                "Aleatorio: joga em qualquer casa vazia.\n"
                "Heuristico: regras fixas (vencer, bloquear, centro).\n"
                "Genetico: cromossomo evoluido na aba 2.\n"
                "(Se ainda nao foi treinado, usa um cromossomo aleatorio.)"
            ),
        ).pack(anchor="w")

    def _novo_jogo(self):
        self.tabuleiro = tabuleiro_vazio()
        self.jogo_terminado = False
        for b in self.botoes:
            b.config(text=" ", state="normal", bg=COR_VAZIA)

        nome_op = self.var_oponente.get()
        if nome_op == "Aleatorio":
            self.oponente = AgenteAleatorio()
        elif nome_op == "Heuristico":
            self.oponente = AgenteHeuristico()
        else:
            if self.app.agente_genetico_treinado is not None:
                self.oponente = self.app.agente_genetico_treinado
            else:
                self.oponente = AgenteGenetico()  # aleatorio, ainda nao treinou

        self.jogador_humano = X if self.var_lado.get().startswith("X") else O
        self.status.config(text="Sua vez!" if self.jogador_humano == X
                           else "Maquina comeca...")

        if self.jogador_humano == O:
            self.after(400, self._jogada_maquina)

    def _jogada_humana(self, idx):
        if self.jogo_terminado:
            return
        if self.tabuleiro[idx] != VAZIO:
            return
        self.tabuleiro = aplicar_jogada(self.tabuleiro, idx, self.jogador_humano)
        self._atualizar_botoes()

        if self._verificar_fim():
            return

        self.status.config(text="Vez da maquina...")
        self.after(400, self._jogada_maquina)

    def _jogada_maquina(self):
        if self.jogo_terminado:
            return
        adversario = -self.jogador_humano
        pos = self.oponente.escolher_jogada(self.tabuleiro, adversario)
        self.tabuleiro = aplicar_jogada(self.tabuleiro, pos, adversario)
        self._atualizar_botoes()
        if not self._verificar_fim():
            self.status.config(text="Sua vez!")

    def _atualizar_botoes(self):
        for i, casa in enumerate(self.tabuleiro):
            if casa == X:
                self.botoes[i].config(text="X", fg=COR_X, state="disabled",
                                      disabledforeground=COR_X, bg=COR_VAZIA)
            elif casa == O:
                self.botoes[i].config(text="O", fg=COR_O, state="disabled",
                                      disabledforeground=COR_O, bg=COR_VAZIA)

    def _verificar_fim(self):
        r = verificar_vencedor(self.tabuleiro)
        if r is None:
            return False
        self.jogo_terminado = True
        for b in self.botoes:
            b.config(state="disabled")
        if r == 0:
            self.status.config(text="Empate!")
        elif r == self.jogador_humano:
            self.status.config(text="Voce venceu!")
        else:
            self.status.config(text="A maquina venceu.")
        return True


# ===========================================================
# ABA 2 - EVOLUIR
# ===========================================================
class AbaEvoluir(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, bg=COR_FUNDO)
        self.app = app
        self._construir()

    def _construir(self):
        topo = tk.Frame(self, bg=COR_FUNDO)
        topo.pack(fill="x", padx=20, pady=15)

        tk.Label(
            topo, text="Configuracao do Algoritmo Genetico",
            font=("Helvetica", 13), bg=COR_FUNDO, fg=COR_PRIMARIA,
        ).pack(anchor="w")

        controles = tk.Frame(topo, bg=COR_FUNDO)
        controles.pack(anchor="w", pady=10)

        self._param(controles, "Populacao:",      "var_pop",   "30", 0, 0)
        self._param(controles, "Geracoes:",       "var_gen",   "40", 0, 2)
        self._param(controles, "Taxa de mutacao:", "var_mut",  "0.15", 1, 0)
        self._param(controles, "Elitismo:",       "var_eli",   "2", 1, 2)

        tk.Label(controles, text="Crossover:", bg=COR_FUNDO,
                 font=("Helvetica", 10)).grid(row=2, column=0, sticky="w", pady=4)
        self.var_cross = tk.StringVar(value="uniforme")
        ttk.Combobox(
            controles, textvariable=self.var_cross,
            values=list(ESTRATEGIAS_CROSSOVER.keys()),
            state="readonly", width=15,
        ).grid(row=2, column=1, padx=6, pady=4)

        self.btn_evoluir = tk.Button(
            controles, text="Iniciar evolucao",
            command=self._iniciar_evolucao,
            bg=COR_PRIMARIA, fg="white", font=("Helvetica", 11),
            relief="flat", padx=18, pady=6,
        )
        self.btn_evoluir.grid(row=2, column=2, columnspan=2, padx=12, pady=4)

        self.lbl_status = tk.Label(
            self, text="Pronto. Clique em 'Iniciar evolucao'.",
            bg=COR_FUNDO, fg=COR_DESTAQUE, font=("Helvetica", 11),
        )
        self.lbl_status.pack(anchor="w", padx=20)

        # area do grafico
        self.fig = Figure(figsize=(8, 4), dpi=90, facecolor=COR_FUNDO)
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor("#fcfcfd")
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=20, pady=10)

        # area do cromossomo final
        self.lbl_cromossomo = tk.Label(
            self, text="Cromossomo do melhor: -", bg=COR_FUNDO,
            font=("Courier", 10), fg=COR_PRIMARIA, justify="left",
        )
        self.lbl_cromossomo.pack(anchor="w", padx=20, pady=(0, 10))

    def _param(self, parent, label, attr, default, row, col):
        tk.Label(parent, text=label, bg=COR_FUNDO,
                 font=("Helvetica", 10)).grid(row=row, column=col, sticky="w", pady=4)
        var = tk.StringVar(value=default)
        setattr(self, attr, var)
        tk.Entry(parent, textvariable=var, width=8).grid(
            row=row, column=col + 1, padx=6, pady=4)

    def _iniciar_evolucao(self):
        try:
            pop = int(self.var_pop.get())
            gen = int(self.var_gen.get())
            mut = float(self.var_mut.get())
            eli = int(self.var_eli.get())
        except ValueError:
            messagebox.showerror("Erro", "Verifique os parametros numericos.")
            return

        self.btn_evoluir.config(state="disabled")
        self.lbl_status.config(text="Evoluindo... (pode levar alguns segundos)")

        self.melhores = []
        self.medias = []

        def callback(g, melhor, media, individuo):
            self.melhores.append(melhor)
            self.medias.append(media)
            self.after(0, self._atualizar_grafico, individuo)

        def worker():
            melhor, _, hist = evoluir(
                tamanho_populacao=pop, geracoes=gen,
                taxa_mutacao=mut, elitismo=eli,
                estrategia_crossover=self.var_cross.get(),
                callback=callback,
                seed=random.randint(0, 10_000),
            )
            melhor.nome = "Genetico_Evoluido"
            self.app.agente_genetico_treinado = melhor
            self.app.historico_evolucao = hist
            self.after(0, self._finalizar, melhor)

        threading.Thread(target=worker, daemon=True).start()

    def _atualizar_grafico(self, melhor_ind):
        self.ax.clear()
        self.ax.plot(self.melhores, label="Melhor", color=COR_PRIMARIA, linewidth=2)
        self.ax.plot(self.medias, label="Media", color=COR_X, linewidth=1.5, linestyle="--")
        self.ax.set_xlabel("Geracao")
        self.ax.set_ylabel("Fitness")
        self.ax.set_title("Evolucao do fitness")
        self.ax.legend(loc="lower right")
        self.ax.grid(alpha=0.3)
        self.canvas.draw()

        crom = [round(g, 2) for g in melhor_ind.cromossomo]
        self.lbl_cromossomo.config(text=f"Cromossomo do melhor: {crom}")

    def _finalizar(self, melhor):
        self.lbl_status.config(
            text=f"Concluido. Fitness final do melhor: {melhor.fitness:.2f}. "
                 "Va para a aba 'Jogar' e selecione 'Genetico evoluido'.",
        )
        self.btn_evoluir.config(state="normal")


# ===========================================================
# ABA 3 - TORNEIO
# ===========================================================
class AbaTorneio(tk.Frame):
    def __init__(self, master, app):
        super().__init__(master, bg=COR_FUNDO)
        self.app = app
        self._construir()

    def _construir(self):
        topo = tk.Frame(self, bg=COR_FUNDO)
        topo.pack(fill="x", padx=20, pady=15)

        tk.Label(
            topo, text="Torneio entre agentes",
            font=("Helvetica", 13), bg=COR_FUNDO, fg=COR_PRIMARIA,
        ).pack(anchor="w")

        tk.Label(
            topo, justify="left", bg=COR_FUNDO, font=("Helvetica", 10),
            text=(
                "Cada par de agentes joga 10 partidas (5 com cada lado).\n"
                "Pontuacao: vitoria = 3, empate = 1, derrota = 0."
            ),
        ).pack(anchor="w", pady=4)

        tk.Button(
            topo, text="Executar torneio",
            command=self._executar,
            bg=COR_PRIMARIA, fg="white",
            font=("Helvetica", 11), relief="flat", padx=18, pady=6,
        ).pack(anchor="w", pady=8)

        cols = ("Agente", "Vitorias", "Empates", "Derrotas", "Pontos")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=8)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, anchor="center", width=120)
        self.tree.pack(fill="x", padx=20, pady=15)

        self.lbl_resumo = tk.Label(
            self, text="", bg=COR_FUNDO, fg=COR_DESTAQUE,
            font=("Helvetica", 10), justify="left",
        )
        self.lbl_resumo.pack(anchor="w", padx=20)

    def _executar(self):
        agentes = [AgenteAleatorio(), AgenteHeuristico()]
        if self.app.agente_genetico_treinado is not None:
            ge = self.app.agente_genetico_treinado
            ge.nome = "Genetico_Evoluido"
            agentes.append(ge)
            self.lbl_resumo.config(text="Usando o agente genetico evoluido.")
        else:
            ge = AgenteGenetico()
            ge.nome = "Genetico_NaoTreinado"
            agentes.append(ge)
            self.lbl_resumo.config(
                text="Atencao: nenhum genetico treinado. Usando cromossomo aleatorio.",
            )

        placar = torneio(agentes, n_partidas=10)
        for item in self.tree.get_children():
            self.tree.delete(item)
        # ordena por pontos decrescente
        ordenado = sorted(placar.items(), key=lambda x: x[1]["pontos"], reverse=True)
        for nome, p in ordenado:
            self.tree.insert("", "end", values=(
                nome, p["vitorias"], p["empates"], p["derrotas"], p["pontos"],
            ))


def main():
    app = AplicacaoJogoVelha()
    app.mainloop()


if __name__ == "__main__":
    main()
