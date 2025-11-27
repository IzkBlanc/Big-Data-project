import customtkinter as ctk
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import os

# Aparência
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class AplicacaoDadosEscola(ctk.CTk):
    """
    Aplicação principal:
    - carrega 'dados_escola.xlsx' (abas 'Resumo' e 'Turmas')
    - mostra gráficos na área principal
    - 'Alunos por Turma' agora é um painel de CARDS com mini-graficos (Opção C)
    """

    def __init__(self):
        super().__init__()
        self.title("Sistema de Análise de Dados Escolares")
        self.geometry("1400x800")

        # DataFrames
        self.df_resumo = None
        self.df_turmas = None

        # Arquivo esperado
        self.arquivo_excel = "dados_escola.xlsx"

        # Montagem da interface
        self.criar_interface()
        # Tenta carregar automaticamente
        self.carregar_dados()

    # -----------------------
    # Interface
    # -----------------------
    def criar_interface(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Barra lateral
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(8, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar, text="📊 Big Data\nEscolar", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=18, pady=(18, 8))

        self.btn_carregar = ctk.CTkButton(self.sidebar, text="Carregar Dados", command=self.carregar_dados)
        self.btn_carregar.grid(row=1, column=0, padx=18, pady=8, sticky="ew")

        self.btn_resumo = ctk.CTkButton(self.sidebar, text="Resumo Geral", command=self.mostrar_resumo)
        self.btn_resumo.grid(row=2, column=0, padx=18, pady=8, sticky="ew")

        self.btn_funcionarios = ctk.CTkButton(self.sidebar, text="Funcionários", command=self.mostrar_funcionarios)
        self.btn_funcionarios.grid(row=3, column=0, padx=18, pady=8, sticky="ew")

        self.btn_turmas = ctk.CTkButton(self.sidebar, text="Alunos por Turma", command=self.mostrar_turmas)
        self.btn_turmas.grid(row=4, column=0, padx=18, pady=8, sticky="ew")

        self.btn_segmentos = ctk.CTkButton(self.sidebar, text="Alunos por Segmento", command=self.mostrar_segmentos)
        self.btn_segmentos.grid(row=5, column=0, padx=18, pady=8, sticky="ew")

        self.btn_turnos = ctk.CTkButton(self.sidebar, text="Alunos por Turno", command=self.mostrar_turnos)
        self.btn_turnos.grid(row=6, column=0, padx=18, pady=8, sticky="ew")

        self.btn_dashboard = ctk.CTkButton(self.sidebar, text="Dashboard Completo", command=self.mostrar_dashboard, fg_color="green", hover_color="darkgreen")
        self.btn_dashboard.grid(row=7, column=0, padx=18, pady=8, sticky="ew")

        self.status_label = ctk.CTkLabel(self.sidebar, text="Status: Aguardando...", font=ctk.CTkFont(size=10))
        self.status_label.grid(row=9, column=0, padx=18, pady=10, sticky="s")

        # Área principal de gráficos (scrollable)
        self.frame_principal = ctk.CTkFrame(self, corner_radius=0)
        self.frame_principal.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.frame_principal.grid_rowconfigure(0, weight=1)
        self.frame_principal.grid_columnconfigure(0, weight=1)

        self.frame_graficos = ctk.CTkScrollableFrame(self.frame_principal, label_text="")
        self.frame_graficos.grid(row=0, column=0, sticky="nsew")
        self.frame_graficos.grid_columnconfigure(0, weight=1)

    def atualizar_status(self, mensagem):
        self.status_label.configure(text=f"Status: {mensagem}")
        self.update()

    def limpar_graficos(self):
        for widget in self.frame_graficos.winfo_children():
            widget.destroy()

    # -----------------------
    # Carregamento dos dados
    # -----------------------
    def carregar_dados(self):
        try:
            self.atualizar_status("Carregando dados...")
            if not os.path.exists(self.arquivo_excel):
                self.atualizar_status("Arquivo não encontrado.")
                self.mostrar_mensagem_inicial(arquivo_existe=False)
                return

            self.df_resumo = pd.read_excel(self.arquivo_excel, sheet_name="Resumo")
            self.df_turmas = pd.read_excel(self.arquivo_excel, sheet_name="Turmas")

            self.atualizar_status("Dados carregados.")
            self.mostrar_mensagem_inicial()
        except Exception as e:
            self.atualizar_status(f"Erro ao carregar: {e}")
            self.mostrar_mensagem_inicial(arquivo_existe=False)

    def mostrar_mensagem_inicial(self, arquivo_existe=True):
        self.limpar_graficos()
        if arquivo_existe:
            texto = (
                "✅ Dados Carregados com Sucesso!\n\n"
                "Selecione uma opção no menu lateral para visualizar os gráficos.\n\n"
                f"📁 Arquivo: {self.arquivo_excel}\n"
                "📊 Planilhas: Resumo e Turmas"
            )
        else:
            texto = (
                "⚠️ 'dados_escola.xlsx' não encontrado.\n\n"
                "Coloque o arquivo na mesma pasta do programa e clique em 'Carregar Dados'.\n\n"
                "Planilhas esperadas: Resumo e Turmas"
            )
        label = ctk.CTkLabel(self.frame_graficos, text=texto, font=ctk.CTkFont(size=16), justify="center")
        label.pack(padx=20, pady=80)

    # -----------------------
    # Helper para inserir figure
    # -----------------------
    def criar_grafico_matplotlib(self, figura):
        canvas = FigureCanvasTkAgg(figura, master=self.frame_graficos)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

    # -----------------------
    # Resumo (barras)
    # -----------------------
    def mostrar_resumo(self):
        if self.df_resumo is None:
            self.atualizar_status("Carregue os dados primeiro.")
            return

        self.limpar_graficos()
        self.atualizar_status("Gerando Resumo...")

        dados = self.df_resumo.head(4)
        fig = Figure(figsize=(12, 6), facecolor="#2b2b2b")
        ax = fig.add_subplot(111)

        colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728"]
        bars = ax.bar(dados["Categoria"], dados["Quantidade"], color=colors, edgecolor="white", linewidth=1.5)
        for b in bars:
            h = b.get_height()
            ax.text(b.get_x() + b.get_width() / 2.0, h, f"{int(h)}", ha="center", va="bottom", fontsize=11, fontweight="bold", color="white")

        ax.set_title("Resumo Geral da Escola", fontsize=16, fontweight="bold", color="white")
        ax.set_xlabel("Categoria", color="white")
        ax.set_ylabel("Quantidade", color="white")
        ax.tick_params(colors="white")
        ax.set_facecolor("#2b2b2b")
        plt.setp(ax.xaxis.get_majorticklabels(), rotation=15, ha="right")
        fig.tight_layout()
        self.criar_grafico_matplotlib(fig)
        self.atualizar_status("Resumo exibido")

    # ----------------------------
    # Funcionários (pie com nº + %)
    # ----------------------------
    def mostrar_funcionarios(self):
        if self.df_resumo is None:
            self.atualizar_status("Carregue os dados primeiro.")
            return

        self.limpar_graficos()
        self.atualizar_status("Gerando Distribuição de Funcionários...")

        try:
            idxs = self.df_resumo[self.df_resumo["Categoria"] == "Número de funcionários"].index
            if len(idxs) == 0:
                dados = self.df_resumo.copy()
            else:
                dados = self.df_resumo.iloc[idxs[0] + 1 :].copy()

            if dados.empty or "Quantidade" not in dados.columns:
                self.atualizar_status("Dados de funcionários inválidos.")
                label = ctk.CTkLabel(self.frame_graficos, text="Dados de funcionários não encontrados.", font=ctk.CTkFont(size=14))
                label.pack(pady=50)
                return

            valores = dados["Quantidade"].astype(int).values
            categorias = dados["Categoria"].astype(str).values

            fig = Figure(figsize=(10, 8), facecolor="#2b2b2b")
            ax = fig.add_subplot(111)

            cmap = plt.cm.get_cmap("Pastel1", len(valores))
            # função autopct que retorna "absolute (pct%)"
            def autopct_abs_pct(valores):
                def inner(pct):
                    total = sum(valores)
                    absolute = int(round(pct / 100.0 * total))
                    return f"{absolute} ({pct:.1f}%)"
                return inner

            wedges, texts, autotexts = ax.pie(
                valores,
                labels=categorias,
                autopct=autopct_abs_pct(valores),
                startangle=90,
                colors=cmap.colors if hasattr(cmap, "colors") else None,
                textprops={"color": "white", "fontsize": 11},
                wedgeprops={"linewidth": 1, "edgecolor": "white"},
            )

            # melhora contraste do texto do autopct
            for autotext in autotexts:
                autotext.set_color("black")
                autotext.set_fontweight("bold")

            for t in texts:
                try:
                    t.set_fontweight("bold")
                except Exception:
                    pass

            ax.set_title("Distribuição de Funcionários — (nº e %)", fontsize=16, fontweight="bold", color="white", pad=12)
            fig.tight_layout()
            self.criar_grafico_matplotlib(fig)
            self.atualizar_status("Funcionários exibidos")
        except Exception as e:
            self.atualizar_status(f"Erro: {e}")
            label = ctk.CTkLabel(self.frame_graficos, text="Erro ao gerar gráfico de funcionários.", font=ctk.CTkFont(size=14))
            label.pack(pady=50)

    # -----------------------------------------
    # Alunos por Turma -> REWORK: CARDS + SPARKLINE
    # -----------------------------------------
    def mostrar_turmas(self):
        """
        Apresenta um painel de CARDS.
        Cada card: Segmento, Ano/Série, Turno, Nº Alunos e um mini-gráfico (mini-bar)
        Cards ficam dentro do frame_graficos em layout de grid fluida.
        """
        if self.df_turmas is None:
            self.atualizar_status("Carregue os dados primeiro.")
            return

        self.limpar_graficos()
        self.atualizar_status("Gerando painel de turmas (cards)...")

        df = self.df_turmas.copy()
        expected_cols = {"Segmento", "Turno", "Ano/Série", "Alunos"}
        if not expected_cols.issubset(set(df.columns)):
            label = ctk.CTkLabel(self.frame_graficos, text="Planilha 'Turmas' em formato inesperado.", font=ctk.CTkFont(size=14))
            label.pack(pady=40)
            self.atualizar_status("Formato de 'Turmas' inválido.")
            return

        # Normaliza e ordena para visual mais agradável: por Segmento, Ano/Série, Turno
        df_sorted = df.sort_values(by=["Segmento", "Ano/Série", "Turno"], ascending=[True, True, True]).reset_index(drop=True)

        # Encontrar máximo para normalizar mini gráficos
        max_alunos = int(df_sorted["Alunos"].max()) if not df_sorted["Alunos"].empty else 1

        # Container para os cards: usar um frame interno para permitir padding e grid
        container = ctk.CTkFrame(self.frame_graficos, corner_radius=8)
        container.pack(fill="both", expand=True, padx=8, pady=8)
        container.grid_columnconfigure((0, 1, 2), weight=1)  # 3 colunas adaptáveis

        # Estilo dos cards
        card_padx = 8
        card_pady = 8

        # Limitar o número de colunas (ajusta automaticamente)
        cols = 3
        for idx, row in df_sorted.iterrows():
            r = idx // cols
            c = idx % cols

            # Card frame
            card = ctk.CTkFrame(container, corner_radius=8, fg_color="#333333")
            card.grid(row=r, column=c, padx=card_padx, pady=card_pady, sticky="nsew", ipadx=6, ipady=6)
            container.grid_rowconfigure(r, weight=0)

            # Texto descritivo (esquerda / top)
            titulo = f"{row['Ano/Série']} — {row['Turno']}"
            subtitulo = f"{row['Segmento']}"
            numero = int(row["Alunos"])

            label_titulo = ctk.CTkLabel(card, text=titulo, font=ctk.CTkFont(size=13, weight="bold"), anchor="w")
            label_titulo.grid(row=0, column=0, padx=10, pady=(8, 2), sticky="w")

            label_sub = ctk.CTkLabel(card, text=subtitulo, font=ctk.CTkFont(size=11), anchor="w")
            label_sub.grid(row=1, column=0, padx=10, pady=(0, 6), sticky="w")

            # Alunos (destaque)
            label_num = ctk.CTkLabel(card, text=f"{numero} alunos", font=ctk.CTkFont(size=12, weight="bold"))
            label_num.grid(row=0, column=1, padx=10, pady=(8, 2), sticky="e")

            # Mini gráfico: uma barra proporcional / sparkline simples
            # Criar figura pequena
            fig = Figure(figsize=(2.2, 0.4), dpi=80)
            ax = fig.add_subplot(111)
            ax.barh([0], [numero], height=0.6, color="#4ECDC4")
            ax.set_xlim(0, max_alunos if max_alunos > 0 else 1)
            ax.axis("off")
            fig.tight_layout(pad=0)

            canvas = FigureCanvasTkAgg(fig, master=card)
            canvas.draw()
            widget = canvas.get_tk_widget()
            widget.grid(row=1, column=1, padx=10, pady=(0, 6), sticky="e")

            # Ajustes de grid do card
            card.grid_columnconfigure(0, weight=1)
            card.grid_columnconfigure(1, weight=0)

        # Se houver poucas turmas, centraliza os cards visualmente:
        # (container já usa grid; a própria janela vai ajustar)
        self.atualizar_status("Painel de turmas exibido")

    # -------------------------
    # Segmentos (pie com nº+%)
    # -------------------------
    def mostrar_segmentos(self):
        if self.df_turmas is None:
            self.atualizar_status("Carregue os dados primeiro.")
            return

        self.limpar_graficos()
        self.atualizar_status("Gerando por segmento...")

        dados = self.df_turmas.groupby("Segmento")["Alunos"].sum().reset_index()
        fig = Figure(figsize=(10, 8), facecolor="#2b2b2b")
        ax = fig.add_subplot(111)

        cores = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#F7B801"]

        def func_autopct(pct, allvals):
            absolute = int(round(pct / 100.0 * allvals.sum()))
            return f"{pct:.1f}%\n({absolute})"

        wedges, texts, autotexts = ax.pie(
            dados["Alunos"],
            labels=dados["Segmento"],
            autopct=lambda pct: func_autopct(pct, dados["Alunos"]),
            startangle=45,
            colors=cores,
            textprops={"color": "white", "fontsize": 11},
            explode=[0.04] * len(dados),
            wedgeprops={"linewidth": 1, "edgecolor": "white"},
        )

        for autotext in autotexts:
            autotext.set_color("white")
            autotext.set_fontweight("bold")

        ax.set_title("Distribuição de Alunos por Segmento", fontsize=16, fontweight="bold", color="white")
        fig.tight_layout()
        self.criar_grafico_matplotlib(fig)
        self.atualizar_status("Segmentos exibidos")

    # -------------------------
    # Turnos (pie com nº+%)
    # -------------------------
    def mostrar_turnos(self):
        if self.df_turmas is None:
            self.atualizar_status("Carregue os dados primeiro.")
            return

        self.limpar_graficos()
        self.atualizar_status("Gerando por turno...")

        dados = self.df_turmas.groupby("Turno")["Alunos"].sum().reset_index()
        fig = Figure(figsize=(10, 8), facecolor="#2b2b2b")
        ax = fig.add_subplot(111)

        cores = ["#F9A825", "#2962FF"]

        def func_autopct(pct, allvals):
            absolute = int(round(pct / 100.0 * allvals.sum()))
            return f"{pct:.1f}%\n({absolute})"

        wedges, texts, autotexts = ax.pie(
            dados["Alunos"],
            labels=dados["Turno"],
            autopct=lambda pct: func_autopct(pct, dados["Alunos"]),
            startangle=90,
            colors=cores,
            textprops={"color": "white", "fontsize": 12},
            explode=[0.04] * len(dados),
            wedgeprops={"linewidth": 1, "edgecolor": "white"},
        )

        for autotext in autotexts:
            autotext.set_color("white")
            autotext.set_fontweight("bold")

        ax.set_title("Distribuição de Alunos por Turno", fontsize=16, fontweight="bold", color="white")
        fig.tight_layout()
        self.criar_grafico_matplotlib(fig)
        self.atualizar_status("Turnos exibidos")

    # -------------------------
    # Dashboard (4 subplots)
    # -------------------------
    def mostrar_dashboard(self):
        if self.df_resumo is None or self.df_turmas is None:
            self.atualizar_status("Carregue os dados primeiro.")
            return

        self.limpar_graficos()
        self.atualizar_status("Gerando dashboard...")

        fig = Figure(figsize=(16, 12), facecolor="#2b2b2b")

        # 1 - Resumo
        ax1 = fig.add_subplot(2, 2, 1)
        dados = self.df_resumo.head(4)
        colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728"]
        bars = ax1.bar(dados["Categoria"], dados["Quantidade"], color=colors, edgecolor="white", linewidth=1.5)
        for b in bars:
            h = b.get_height()
            ax1.text(b.get_x() + b.get_width() / 2.0, h, f"{int(h)}", ha="center", va="bottom", fontsize=9, fontweight="bold", color="white")
        ax1.set_title("Resumo Geral", color="white")
        ax1.tick_params(colors="white")
        ax1.set_facecolor("#2b2b2b")
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=15, ha="right")

        # 2 - Segmentos
        ax2 = fig.add_subplot(2, 2, 2)
        dados_seg = self.df_turmas.groupby("Segmento")["Alunos"].sum()
        def func_ap(pct, allvals): return f"{pct:.1f}%\n({int(round(pct/100.0*allvals.sum()))})"
        ax2.pie(dados_seg, labels=dados_seg.index, autopct=lambda pct: func_ap(pct, dados_seg), startangle=45, textprops={"color":"white","fontsize":9}, explode=[0.03]*len(dados_seg))
        ax2.set_title("Alunos por Segmento", color="white")

        # 3 - Turnos
        ax3 = fig.add_subplot(2, 2, 3)
        dados_turn = self.df_turmas.groupby("Turno")["Alunos"].sum()
        ax3.pie(dados_turn, labels=dados_turn.index, autopct=lambda pct: func_ap(pct, dados_turn), startangle=90, textprops={"color":"white","fontsize":9}, explode=[0.03]*len(dados_turn))
        ax3.set_title("Alunos por Turno", color="white")

        # 4 - Top 10 turmas
        ax4 = fig.add_subplot(2, 2, 4)
        top = self.df_turmas.nlargest(10, "Alunos").sort_values("Alunos")
        labels = [f"{r['Ano/Série']} ({r['Turno'][0]})" for _, r in top.iterrows()]
        ax4.barh(labels, top["Alunos"], color=plt.cm.plasma(range(len(top))))
        for p in ax4.patches:
            w = p.get_width()
            ax4.text(w + 0.1, p.get_y() + p.get_height()/2.0, f"{int(w)}", va="center", fontsize=9, color="white", fontweight="bold")
        ax4.set_title("Top 10 Turmas", color="white")
        ax4.set_facecolor("#2b2b2b")
        ax4.tick_params(colors="white")

        fig.suptitle("Dashboard - Análise de Dados Escolares", color="white", fontsize=16)
        fig.tight_layout(rect=[0, 0, 1, 0.96])
        self.criar_grafico_matplotlib(fig)
        self.atualizar_status("Dashboard exibido")


if __name__ == "__main__":
    app = AplicacaoDadosEscola()
    app.mainloop()
