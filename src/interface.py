"""Interface gráfica (Tkinter) do Sistema Acadêmico Colaborativo com I.A."""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from .assistente import MATERIAIS, SUGESTOES, responder
from .repositorio import PERFIS, SENHA_DEMO, Repositorio, formatar_data, hoje_iso

TEMAS = {
    "Claro": {
        "bg": "#F4F6FA", "surface": "#FFFFFF", "border": "#E3E7EE",
        "sidebar": "#1E2A3A", "sidebar_fg": "#E6ECF5", "sidebar_muted": "#8FA1B8", "sidebar_active": "#2D3E55",
        "primary": "#2F6FED", "primary_hover": "#2459C4", "on_primary": "#FFFFFF",
        "text": "#1F2937", "muted": "#6B7280", "success": "#16A34A", "danger": "#DC2626",
        "soft": "#EEF2F7", "input": "#FFFFFF",
    },
    "Escuro": {
        "bg": "#0F172A", "surface": "#1E293B", "border": "#334155",
        "sidebar": "#020617", "sidebar_fg": "#E2E8F0", "sidebar_muted": "#64748B", "sidebar_active": "#1E293B",
        "primary": "#3B82F6", "primary_hover": "#2563EB", "on_primary": "#FFFFFF",
        "text": "#F1F5F9", "muted": "#94A3B8", "success": "#22C55E", "danger": "#F87171",
        "soft": "#273449", "input": "#0F172A",
    },
    "Azul": {
        "bg": "#E8F1F8", "surface": "#FFFFFF", "border": "#C9DCEB",
        "sidebar": "#0F4C81", "sidebar_fg": "#F0F7FF", "sidebar_muted": "#A9C7E3", "sidebar_active": "#1663A6",
        "primary": "#0F4C81", "primary_hover": "#0B3A63", "on_primary": "#FFFFFF",
        "text": "#12324F", "muted": "#5B7690", "success": "#15803D", "danger": "#B91C1C",
        "soft": "#E3EEF8", "input": "#FFFFFF",
    },
}

FONTE = "Segoe UI"

MENU = [
    ("inicio", "Início", PERFIS),
    ("forum", "Fórum", PERFIS),
    ("assistente", "Assistente I.A", PERFIS),
    ("materiais", "Materiais", PERFIS),
    ("notas", "Notas", PERFIS),
    ("calendario", "Calendário", PERFIS),
    ("arquivos", "Arquivos", PERFIS),
    ("admin", "Administração", ["administrador"]),
]

SUBTITULOS = {
    "inicio": "Resumo da sua vida acadêmica",
    "forum": "Converse com colegas e professores",
    "assistente": "Tire dúvidas de estudo com o assistente acadêmico",
    "materiais": "Livros, cursos e artigos recomendados por área",
    "notas": "Lançamento e consulta de notas",
    "calendario": "Datas importantes do semestre",
    "arquivos": "Arquivos compartilhados pela turma",
    "admin": "Usuários, backup e restauração dos dados",
}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistema Acadêmico Colaborativo com I.A")
        self.geometry("1120x720")
        self.minsize(980, 640)
        self.repo = Repositorio()
        tema = self.repo.dados["config"].get("tema", "Claro")
        self.tema = tema if tema in TEMAS else "Claro"
        self.usuario = None
        self.pagina = "inicio"
        self.modo_cadastro = False
        self.chat = []
        self.raiz = None
        self.construir()

    # ------------------------------------------------------------------ base
    @property
    def c(self):
        return TEMAS[self.tema]

    def construir(self):
        if self.raiz is not None:
            self.raiz.destroy()
        self.configure(bg=self.c["bg"])
        self._estilos()
        self.raiz = tk.Frame(self, bg=self.c["bg"])
        self.raiz.pack(fill="both", expand=True)
        if self.usuario:
            self._tela_principal()
        else:
            self._tela_login()

    def _estilos(self):
        c = self.c
        st = ttk.Style(self)
        st.theme_use("clam")
        st.configure("Treeview", background=c["surface"], fieldbackground=c["surface"], foreground=c["text"],
                     rowheight=32, font=(FONTE, 10), borderwidth=0)
        st.configure("Treeview.Heading", background=c["soft"], foreground=c["muted"],
                     font=(FONTE, 9, "bold"), relief="flat", padding=(8, 6))
        st.map("Treeview", background=[("selected", c["primary"])], foreground=[("selected", c["on_primary"])])
        st.map("Treeview.Heading", background=[("active", c["border"])])
        st.configure("TCombobox", fieldbackground=c["input"], background=c["surface"], foreground=c["text"],
                     arrowcolor=c["muted"], bordercolor=c["border"], lightcolor=c["border"],
                     darkcolor=c["border"], padding=6)
        st.map("TCombobox", fieldbackground=[("readonly", c["input"])], foreground=[("readonly", c["text"])],
               selectbackground=[("readonly", c["input"])], selectforeground=[("readonly", c["text"])])
        st.configure("Vertical.TScrollbar", background=c["soft"], troughcolor=c["surface"],
                     bordercolor=c["surface"], arrowcolor=c["muted"])
        self.option_add("*TCombobox*Listbox.background", c["surface"])
        self.option_add("*TCombobox*Listbox.foreground", c["text"])
        self.option_add("*TCombobox*Listbox.selectBackground", c["primary"])
        self.option_add("*TCombobox*Listbox.font", (FONTE, 10))

    # --------------------------------------------------------------- helpers
    def rotulo(self, pai, texto, tamanho=10, peso="normal", cor=None, bg=None, **kw):
        return tk.Label(pai, text=texto, font=(FONTE, tamanho, peso), fg=cor or self.c["text"],
                        bg=bg or pai["bg"], **kw)

    def botao(self, pai, texto, comando, tipo="primario", **kw):
        c = self.c
        cores = {
            "primario": (c["primary"], c["on_primary"], c["primary_hover"]),
            "secundario": (c["soft"], c["text"], c["border"]),
            "perigo": (c["surface"], c["danger"], c["soft"]),
        }[tipo]
        b = tk.Button(pai, text=texto, command=comando, font=(FONTE, 10, "bold"), bg=cores[0], fg=cores[1],
                      activebackground=cores[2], activeforeground=cores[1], relief="flat", bd=0,
                      cursor="hand2", padx=16, pady=8, **kw)
        b.bind("<Enter>", lambda e: b.configure(bg=cores[2]))
        b.bind("<Leave>", lambda e: b.configure(bg=cores[0]))
        return b

    def card(self, pai, padding=20):
        externo = tk.Frame(pai, bg=self.c["surface"], highlightthickness=1,
                           highlightbackground=self.c["border"])
        interno = tk.Frame(externo, bg=self.c["surface"])
        interno.pack(fill="both", expand=True, padx=padding, pady=padding)
        return externo, interno

    def entrada(self, pai, rotulo, oculto=False, largura=30):
        self.rotulo(pai, rotulo, 9, "bold", self.c["muted"]).pack(anchor="w", pady=(10, 4))
        moldura = tk.Frame(pai, bg=self.c["input"], highlightthickness=1,
                           highlightbackground=self.c["border"], highlightcolor=self.c["primary"])
        moldura.pack(fill="x")
        e = tk.Entry(moldura, font=(FONTE, 11), bg=self.c["input"], fg=self.c["text"], relief="flat",
                     insertbackground=self.c["text"], width=largura, show="•" if oculto else "")
        e.pack(fill="x", padx=10, pady=8)
        e.bind("<FocusIn>", lambda ev: moldura.configure(highlightbackground=self.c["primary"]))
        e.bind("<FocusOut>", lambda ev: moldura.configure(highlightbackground=self.c["border"]))
        return e

    def combo(self, pai, rotulo, valores, largura=28):
        self.rotulo(pai, rotulo, 9, "bold", self.c["muted"]).pack(anchor="w", pady=(10, 4))
        cb = ttk.Combobox(pai, values=valores, state="readonly", font=(FONTE, 11), width=largura)
        cb.pack(fill="x")
        return cb

    def tabela(self, pai, colunas, larguras, altura=10):
        moldura = tk.Frame(pai, bg=self.c["surface"])
        tv = ttk.Treeview(moldura, columns=colunas, show="headings", height=altura)
        for col, larg in zip(colunas, larguras):
            tv.heading(col, text=col)
            tv.column(col, width=larg, anchor="w", stretch=True)
        sb = ttk.Scrollbar(moldura, orient="vertical", command=tv.yview)
        tv.configure(yscrollcommand=sb.set)
        tv.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        tv.tag_configure("par", background=self.c["soft"])
        return moldura, tv

    def preencher(self, tv, linhas):
        tv.delete(*tv.get_children())
        for i, linha in enumerate(linhas):
            tv.insert("", "end", iid=str(i), values=linha, tags=("par",) if i % 2 else ())

    def perfil(self):
        return self.repo.usuario(self.usuario).get("perfil")

    def nome(self):
        return self.repo.usuario(self.usuario).get("nome", "")

    def trocar_tema(self, novo):
        self.tema = novo
        self.repo.salvar_tema(novo)
        self.construir()

    # ----------------------------------------------------------------- login
    def _tela_login(self):
        c = self.c
        lateral = tk.Frame(self.raiz, bg=c["sidebar"], width=440)
        lateral.pack(side="left", fill="y")
        lateral.pack_propagate(False)
        bloco = tk.Frame(lateral, bg=c["sidebar"])
        bloco.place(relx=0.5, rely=0.5, anchor="center")
        self.rotulo(bloco, "SAC", 34, "bold", c["on_primary"]).pack(anchor="w")
        self.rotulo(bloco, "Sistema Acadêmico\nColaborativo com I.A", 18, "bold", c["sidebar_fg"],
                    justify="left").pack(anchor="w", pady=(6, 18))
        for item in ["Fórum entre alunos e professores", "Assistente acadêmico inteligente",
                     "Notas, calendário e arquivos", "Dashboard pessoal e temas"]:
            self.rotulo(bloco, f"●  {item}", 11, cor=c["sidebar_muted"]).pack(anchor="w", pady=3)
        self.rotulo(bloco, "PIM II · Análise e Desenvolvimento de Sistemas · UNIP", 9,
                    cor=c["sidebar_muted"]).pack(anchor="w", pady=(40, 0))

        direita = tk.Frame(self.raiz, bg=c["bg"])
        direita.pack(side="left", fill="both", expand=True)
        externo, form = self.card(direita, padding=32)
        externo.place(relx=0.5, rely=0.5, anchor="center", width=420)

        if self.modo_cadastro:
            self.rotulo(form, "Criar conta", 20, "bold").pack(anchor="w")
            self.rotulo(form, "Preencha seus dados para acessar o sistema", 10, cor=c["muted"]).pack(anchor="w")
            e_nome = self.entrada(form, "NOME COMPLETO")
            e_email = self.entrada(form, "E-MAIL")
            e_senha = self.entrada(form, "SENHA (MÍNIMO 6 CARACTERES)", oculto=True)
            e_conf = self.entrada(form, "CONFIRMAR SENHA", oculto=True)
            cb_perfil = self.combo(form, "PERFIL", PERFIS)
            cb_perfil.set("aluno")

            def cadastrar():
                if e_senha.get() != e_conf.get():
                    messagebox.showwarning("Cadastro", "As senhas não conferem.")
                    return
                try:
                    self.repo.cadastrar_usuario(e_nome.get(), e_email.get(), e_senha.get(), cb_perfil.get())
                except ValueError as erro:
                    messagebox.showwarning("Cadastro", str(erro))
                    return
                messagebox.showinfo("Cadastro", "Conta criada com sucesso! Faça login para continuar.")
                self.modo_cadastro = False
                self.construir()

            self.botao(form, "Criar conta", cadastrar).pack(fill="x", pady=(20, 8))
            link = "Já tenho conta · Entrar"
            e_nome.focus_set()
        else:
            self.rotulo(form, "Entrar", 20, "bold").pack(anchor="w")
            self.rotulo(form, "Acesse com seu e-mail e senha", 10, cor=c["muted"]).pack(anchor="w")
            e_email = self.entrada(form, "E-MAIL")
            e_senha = self.entrada(form, "SENHA", oculto=True)

            def entrar(_=None):
                email = self.repo.autenticar(e_email.get(), e_senha.get())
                if not email:
                    messagebox.showerror("Login", "E-mail ou senha inválidos.")
                    return
                self.usuario = email
                self.pagina = "inicio"
                self.chat = []
                self.construir()

            e_senha.bind("<Return>", entrar)
            e_email.bind("<Return>", lambda ev: e_senha.focus_set())
            self.botao(form, "Entrar", entrar).pack(fill="x", pady=(20, 8))
            link = "Não tem conta? Cadastre-se"
            demo = tk.Frame(form, bg=c["soft"])
            demo.pack(fill="x", pady=(14, 0))
            self.rotulo(demo, "Contas de teste (senha " + SENHA_DEMO + ")", 9, "bold", c["muted"]).pack(
                anchor="w", padx=10, pady=(8, 2))
            self.rotulo(demo, "admin@unip.br · professor@unip.br · aluno@unip.br", 9,
                        cor=c["muted"]).pack(anchor="w", padx=10, pady=(0, 8))
            e_email.focus_set()

        def alternar():
            self.modo_cadastro = not self.modo_cadastro
            self.construir()

        tk.Button(form, text=link, command=alternar, font=(FONTE, 10, "underline"), fg=c["primary"],
                  bg=c["surface"], activebackground=c["surface"], activeforeground=c["primary_hover"],
                  relief="flat", bd=0, cursor="hand2").pack(pady=(4, 0))

    # ------------------------------------------------------------- principal
    def _tela_principal(self):
        c = self.c
        lateral = tk.Frame(self.raiz, bg=c["sidebar"], width=240)
        lateral.pack(side="left", fill="y")
        lateral.pack_propagate(False)

        self.rotulo(lateral, "SAC", 22, "bold", c["on_primary"]).pack(anchor="w", padx=24, pady=(24, 0))
        self.rotulo(lateral, "Sistema Acadêmico com I.A", 9, cor=c["sidebar_muted"]).pack(anchor="w", padx=24)

        perfil_box = tk.Frame(lateral, bg=c["sidebar_active"])
        perfil_box.pack(fill="x", padx=16, pady=20)
        iniciais = "".join(p[0] for p in self.nome().split()[:2]).upper()
        av = tk.Canvas(perfil_box, width=40, height=40, bg=c["sidebar_active"], highlightthickness=0)
        av.create_oval(2, 2, 38, 38, fill=c["primary"], outline="")
        av.create_text(20, 20, text=iniciais, fill=c["on_primary"], font=(FONTE, 11, "bold"))
        av.pack(side="left", padx=10, pady=10)
        info = tk.Frame(perfil_box, bg=c["sidebar_active"])
        info.pack(side="left", fill="x")
        self.rotulo(info, self.nome()[:22], 10, "bold", c["sidebar_fg"]).pack(anchor="w")
        self.rotulo(info, self.perfil().capitalize(), 9, cor=c["sidebar_muted"]).pack(anchor="w")

        for chave, texto, perfis in MENU:
            if self.perfil() not in perfis:
                continue
            ativo = chave == self.pagina
            fundo = c["sidebar_active"] if ativo else c["sidebar"]
            b = tk.Button(lateral, text=("▌ " if ativo else "   ") + texto, anchor="w",
                          font=(FONTE, 11, "bold" if ativo else "normal"),
                          fg=c["sidebar_fg"] if ativo else c["sidebar_muted"], bg=fundo,
                          activebackground=c["sidebar_active"], activeforeground=c["sidebar_fg"],
                          relief="flat", bd=0, cursor="hand2", padx=18, pady=9,
                          command=lambda k=chave: self.ir(k))
            b.pack(fill="x", padx=8, pady=1)
            if not ativo:
                b.bind("<Enter>", lambda e, w=b: w.configure(bg=c["sidebar_active"]))
                b.bind("<Leave>", lambda e, w=b: w.configure(bg=c["sidebar"]))

        rodape = tk.Frame(lateral, bg=c["sidebar"])
        rodape.pack(side="bottom", fill="x", padx=20, pady=20)
        self.rotulo(rodape, "TEMA", 8, "bold", c["sidebar_muted"]).pack(anchor="w")
        cb = ttk.Combobox(rodape, values=list(TEMAS), state="readonly", font=(FONTE, 10))
        cb.set(self.tema)
        cb.pack(fill="x", pady=(4, 12))
        cb.bind("<<ComboboxSelected>>", lambda e: self.trocar_tema(cb.get()))
        tk.Button(rodape, text="Sair da conta", command=self.sair, font=(FONTE, 10, "bold"),
                  fg=c["sidebar_fg"], bg=c["sidebar_active"], activebackground=c["primary"],
                  activeforeground=c["on_primary"], relief="flat", bd=0, cursor="hand2",
                  pady=8).pack(fill="x")

        area = tk.Frame(self.raiz, bg=c["bg"])
        area.pack(side="left", fill="both", expand=True)

        status = tk.Frame(area, bg=c["surface"], highlightthickness=1, highlightbackground=c["border"])
        status.pack(side="bottom", fill="x")
        d = self.repo.dados
        self.rotulo(status, f"Usuário: {self.nome()}   |   Total de usuários: {len(d['usuarios'])}   |   "
                            f"Mensagens no fórum: {len(d['mensagens'])}", 9, cor=c["muted"]).pack(
            side="left", padx=16, pady=6)

        conteudo = tk.Frame(area, bg=c["bg"])
        conteudo.pack(fill="both", expand=True, padx=32, pady=(28, 16))
        titulo = dict((k, t) for k, t, _ in MENU)[self.pagina]
        self.rotulo(conteudo, titulo, 22, "bold").pack(anchor="w")
        self.rotulo(conteudo, SUBTITULOS[self.pagina], 10, cor=c["muted"]).pack(anchor="w", pady=(0, 18))
        corpo = tk.Frame(conteudo, bg=c["bg"])
        corpo.pack(fill="both", expand=True)
        getattr(self, f"_pagina_{self.pagina}")(corpo)

    def ir(self, pagina):
        self.pagina = pagina
        self.construir()

    def sair(self):
        if messagebox.askyesno("Sair", "Deseja sair da sua conta?"):
            self.usuario = None
            self.modo_cadastro = False
            self.chat = []
            self.construir()

    # ---------------------------------------------------------------- início
    def _pagina_inicio(self, corpo):
        c = self.c
        u = self.repo.usuario(self.usuario)
        anterior = u.get("ultimo_login_anterior") or "primeiro acesso"
        self.rotulo(corpo, f"Olá, {self.nome().split()[0]}!  Último acesso: {anterior}", 11,
                    cor=c["muted"]).pack(anchor="w", pady=(0, 14))

        linha = tk.Frame(corpo, bg=c["bg"])
        linha.pack(fill="x")
        if self.perfil() == "aluno":
            notas = self.repo.notas_do_aluno(self.usuario)
            media = self.repo.media(notas)
            cards = [("Média das notas", f"{media:.2f}".replace(".", ",") if media is not None else "—"),
                     ("Notas lançadas", str(len(notas))),
                     ("Mensagens no fórum", str(len(self.repo.mensagens_de(self.usuario)))),
                     ("Arquivos enviados", str(len(self.repo.arquivos_de(self.usuario))))]
        else:
            est = self.repo.estatisticas()
            cards = [("Usuários", str(len(self.repo.dados["usuarios"]))),
                     ("Notas lançadas", str(est["total"])),
                     ("Média geral", f"{est['media']:.2f}".replace(".", ",") if est["media"] is not None else "—"),
                     ("Mensagens no fórum", str(len(self.repo.dados["mensagens"])))]
        for i, (rot, val) in enumerate(cards):
            ext, inn = self.card(linha, padding=18)
            ext.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))
            linha.columnconfigure(i, weight=1)
            self.rotulo(inn, rot.upper(), 8, "bold", c["muted"]).pack(anchor="w")
            self.rotulo(inn, val, 24, "bold", c["primary"]).pack(anchor="w", pady=(6, 0))

        baixo = tk.Frame(corpo, bg=c["bg"])
        baixo.pack(fill="both", expand=True, pady=(16, 0))
        baixo.columnconfigure(0, weight=1)
        baixo.columnconfigure(1, weight=1)

        ext, inn = self.card(baixo)
        ext.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self.rotulo(inn, "Próximos eventos", 12, "bold").pack(anchor="w", pady=(0, 10))
        eventos = self.repo.proximos_eventos()
        if not eventos:
            self.rotulo(inn, "Nenhum evento futuro cadastrado.", 10, cor=c["muted"]).pack(anchor="w")
        for ev in eventos:
            item = tk.Frame(inn, bg=c["surface"])
            item.pack(fill="x", pady=5)
            self.rotulo(item, formatar_data(ev["data"]), 10, "bold", c["primary"], width=11,
                        anchor="w").pack(side="left")
            self.rotulo(item, ev["descricao"], 10).pack(side="left")

        ext, inn = self.card(baixo)
        ext.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        self.rotulo(inn, "Últimas mensagens do fórum", 12, "bold").pack(anchor="w", pady=(0, 10))
        msgs = self.repo.dados["mensagens"][-4:][::-1]
        if not msgs:
            self.rotulo(inn, "Nenhuma mensagem ainda.", 10, cor=c["muted"]).pack(anchor="w")
        for m in msgs:
            self.rotulo(inn, f"{m['nome']} · {m['data']}", 9, "bold", c["muted"]).pack(anchor="w", pady=(4, 0))
            texto = m["texto"] if len(m["texto"]) <= 80 else m["texto"][:77] + "..."
            self.rotulo(inn, texto, 10, wraplength=380, justify="left").pack(anchor="w")

    # ----------------------------------------------------------------- fórum
    def _pagina_forum(self, corpo):
        c = self.c
        ext, inn = self.card(corpo, padding=0)
        ext.pack(fill="both", expand=True)

        topo = tk.Frame(inn, bg=c["surface"])
        topo.pack(fill="x", padx=20, pady=(14, 6))
        so_minhas = tk.BooleanVar(value=False)
        tk.Checkbutton(topo, text="Mostrar só minhas mensagens", variable=so_minhas, font=(FONTE, 10),
                       bg=c["surface"], fg=c["text"], selectcolor=c["input"], activebackground=c["surface"],
                       activeforeground=c["text"], command=lambda: carregar()).pack(side="left")

        txt = tk.Text(inn, wrap="word", font=(FONTE, 10), bg=c["surface"], fg=c["text"], relief="flat",
                      padx=20, pady=10, cursor="arrow", highlightthickness=0)
        txt.tag_configure("autor", font=(FONTE, 10, "bold"), foreground=c["primary"])
        txt.tag_configure("data", font=(FONTE, 9), foreground=c["muted"])
        txt.tag_configure("corpo", spacing1=4, spacing3=14, lmargin1=0)

        envio = tk.Frame(inn, bg=c["soft"])
        envio.pack(side="bottom", fill="x")
        moldura = tk.Frame(envio, bg=c["input"], highlightthickness=1, highlightbackground=c["border"])
        moldura.pack(side="left", fill="x", expand=True, padx=(16, 8), pady=12)
        entrada = tk.Entry(moldura, font=(FONTE, 11), bg=c["input"], fg=c["text"], relief="flat",
                           insertbackground=c["text"])
        entrada.pack(fill="x", padx=10, pady=8)
        txt.pack(fill="both", expand=True)

        def carregar():
            txt.configure(state="normal")
            txt.delete("1.0", "end")
            msgs = self.repo.mensagens_de(self.usuario) if so_minhas.get() else self.repo.dados["mensagens"]
            if not msgs:
                txt.insert("end", "Nenhuma mensagem ainda. Seja o primeiro a publicar!", "data")
            for m in msgs:
                txt.insert("end", m["nome"], "autor")
                txt.insert("end", f"   {m['data']}\n", "data")
                txt.insert("end", m["texto"] + "\n", "corpo")
            txt.configure(state="disabled")
            txt.see("end")

        def publicar(_=None):
            try:
                self.repo.postar_mensagem(self.usuario, entrada.get())
            except ValueError as erro:
                messagebox.showwarning("Fórum", str(erro))
                return
            entrada.delete(0, "end")
            carregar()

        entrada.bind("<Return>", publicar)
        self.botao(envio, "Publicar", publicar).pack(side="right", padx=(0, 16))
        carregar()
        entrada.focus_set()

    # ------------------------------------------------------------ assistente
    def _pagina_assistente(self, corpo):
        c = self.c
        ext, inn = self.card(corpo, padding=0)
        ext.pack(fill="both", expand=True)

        chips = tk.Frame(inn, bg=c["surface"])
        chips.pack(fill="x", padx=16, pady=(14, 4))
        self.rotulo(chips, "Sugestões:", 9, "bold", c["muted"]).pack(side="left", padx=(4, 8))

        txt = tk.Text(inn, wrap="word", font=(FONTE, 10), bg=c["surface"], fg=c["text"], relief="flat",
                      padx=16, pady=10, cursor="arrow", highlightthickness=0)
        txt.tag_configure("rot_user", justify="right", font=(FONTE, 8, "bold"), foreground=c["muted"],
                          spacing1=10)
        txt.tag_configure("user", justify="right", background=c["primary"], foreground=c["on_primary"],
                          lmargin1=260, lmargin2=260, rmargin=4, spacing3=4)
        txt.tag_configure("rot_bot", font=(FONTE, 8, "bold"), foreground=c["muted"], spacing1=10)
        txt.tag_configure("bot", background=c["soft"], foreground=c["text"], lmargin1=4, lmargin2=4,
                          rmargin=260, spacing3=4)

        envio = tk.Frame(inn, bg=c["soft"])
        envio.pack(side="bottom", fill="x")
        moldura = tk.Frame(envio, bg=c["input"], highlightthickness=1, highlightbackground=c["border"])
        moldura.pack(side="left", fill="x", expand=True, padx=(16, 8), pady=12)
        entrada = tk.Entry(moldura, font=(FONTE, 11), bg=c["input"], fg=c["text"], relief="flat",
                           insertbackground=c["text"])
        entrada.pack(fill="x", padx=10, pady=8)
        txt.pack(fill="both", expand=True)

        if not self.chat:
            self.chat.append(("bot", "Olá! Sou o assistente acadêmico. Posso ajudar com dicas de estudo, "
                                     "provas, PIM, estágio, Python, IA e matemática."))

        def desenhar():
            txt.configure(state="normal")
            txt.delete("1.0", "end")
            for autor, msg in self.chat:
                if autor == "user":
                    txt.insert("end", "Você\n", "rot_user")
                    txt.insert("end", f"{msg}\n", "user")
                else:
                    txt.insert("end", "Assistente I.A\n", "rot_bot")
                    txt.insert("end", f"{msg}\n", "bot")
            txt.configure(state="disabled")
            txt.see("end")

        def enviar(pergunta=None):
            pergunta = (pergunta or entrada.get()).strip()
            if not pergunta:
                return
            self.chat.append(("user", pergunta))
            self.chat.append(("bot", responder(pergunta)))
            entrada.delete(0, "end")
            desenhar()

        for s in SUGESTOES:
            tk.Button(chips, text=s, command=lambda q=s: enviar(q), font=(FONTE, 9), bg=c["soft"],
                      fg=c["text"], activebackground=c["border"], activeforeground=c["text"], relief="flat",
                      bd=0, padx=10, pady=4, cursor="hand2").pack(side="left", padx=3)

        entrada.bind("<Return>", lambda e: enviar())
        self.botao(envio, "Enviar", enviar).pack(side="right", padx=(0, 16))
        desenhar()
        entrada.focus_set()

    # ------------------------------------------------------------- materiais
    def _pagina_materiais(self, corpo):
        c = self.c
        topo = tk.Frame(corpo, bg=c["bg"])
        topo.pack(fill="x", pady=(0, 14))
        self.rotulo(topo, "Área:", 10, "bold").pack(side="left", padx=(0, 8))
        cb = ttk.Combobox(topo, values=list(MATERIAIS), state="readonly", font=(FONTE, 11), width=26)
        cb.set(list(MATERIAIS)[0])
        cb.pack(side="left")

        grade = tk.Frame(corpo, bg=c["bg"])
        grade.pack(fill="both", expand=True)

        def mostrar(_=None):
            for w in grade.winfo_children():
                w.destroy()
            for i, (tipo, itens) in enumerate(MATERIAIS[cb.get()].items()):
                grade.columnconfigure(i, weight=1, uniform="col")
                ext, inn = self.card(grade)
                ext.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))
                self.rotulo(inn, tipo.upper(), 9, "bold", c["primary"]).pack(anchor="w", pady=(0, 10))
                for item in itens:
                    linha = tk.Frame(inn, bg=c["soft"])
                    linha.pack(fill="x", pady=4)
                    self.rotulo(linha, item, 10, wraplength=220, justify="left").pack(anchor="w", padx=12,
                                                                                       pady=10)

        cb.bind("<<ComboboxSelected>>", mostrar)
        mostrar()

    # ----------------------------------------------------------------- notas
    def _pagina_notas(self, corpo):
        if self.perfil() == "aluno":
            self._notas_aluno(corpo)
        else:
            self._notas_professor(corpo)

    def _notas_aluno(self, corpo):
        c = self.c
        notas = self.repo.notas_do_aluno(self.usuario)
        media = self.repo.media(notas)
        resumo = tk.Frame(corpo, bg=c["bg"])
        resumo.pack(fill="x", pady=(0, 14))
        ext, inn = self.card(resumo, padding=16)
        ext.pack(side="left")
        self.rotulo(inn, "SUA MÉDIA", 8, "bold", c["muted"]).pack(anchor="w")
        self.rotulo(inn, f"{media:.2f}".replace(".", ",") if media is not None else "—", 22, "bold",
                    c["primary"]).pack(anchor="w")

        ext, inn = self.card(corpo, padding=0)
        ext.pack(fill="both", expand=True)
        mold, tv = self.tabela(inn, ("Disciplina", "Nota", "Data", "Professor"), (300, 80, 140, 200), 12)
        mold.pack(fill="both", expand=True)
        self.preencher(tv, [(n["disciplina"], f"{n['nota']:.1f}".replace(".", ","), n["data"],
                             n["professor"]) for n in notas])
        if not notas:
            self.rotulo(inn, "Nenhuma nota registrada ainda.", 10, cor=c["muted"]).pack(pady=12)

    def _notas_professor(self, corpo):
        c = self.c
        corpo.columnconfigure(1, weight=1)
        corpo.rowconfigure(0, weight=1)

        ext, form = self.card(corpo)
        ext.grid(row=0, column=0, sticky="nsw", padx=(0, 16))
        self.rotulo(form, "Lançar nota", 13, "bold").pack(anchor="w")
        alunos = self.repo.alunos()
        opcoes = [f"{nome}  <{email}>" for email, nome in alunos]
        cb = self.combo(form, "ALUNO", opcoes, largura=26)
        e_disc = self.entrada(form, "DISCIPLINA", largura=26)
        e_nota = self.entrada(form, "NOTA (0 A 10)", largura=26)

        direita = tk.Frame(corpo, bg=c["bg"])
        direita.grid(row=0, column=1, sticky="nsew")
        est_lbl = self.rotulo(direita, "", 10, cor=c["muted"])
        est_lbl.pack(anchor="w", pady=(0, 8))
        ext2, inn2 = self.card(direita, padding=0)
        ext2.pack(fill="both", expand=True)
        mold, tv = self.tabela(inn2, ("Aluno", "Disciplina", "Nota", "Data", "Professor"),
                               (150, 190, 60, 120, 140), 12)
        mold.pack(fill="both", expand=True)

        def carregar():
            linhas = [(self.repo.usuario(n["aluno"]).get("nome", n["aluno"]), n["disciplina"],
                       f"{n['nota']:.1f}".replace(".", ","), n["data"], n["professor"])
                      for n in self.repo.dados["notas"]]
            self.preencher(tv, linhas)
            est = self.repo.estatisticas()
            media = f"{est['media']:.2f}".replace(".", ",") if est["media"] is not None else "—"
            est_lbl.configure(text=f"Total de notas: {est['total']}    ·    Média geral: {media}    ·    "
                                   f"Alunos com notas: {est['alunos']}")

        def lancar():
            if cb.current() < 0:
                messagebox.showwarning("Notas", "Selecione um aluno.")
                return
            try:
                nota = self.repo.adicionar_nota(alunos[cb.current()][0], e_disc.get(), e_nota.get(),
                                                self.usuario)
            except ValueError as erro:
                messagebox.showwarning("Notas", str(erro))
                return
            messagebox.showinfo("Notas", f"Nota {nota:.1f} lançada para {alunos[cb.current()][1]}.")
            e_nota.delete(0, "end")
            carregar()

        def excluir():
            sel = tv.selection()
            if not sel:
                messagebox.showinfo("Notas", "Selecione uma nota na tabela.")
                return
            if messagebox.askyesno("Notas", "Excluir a nota selecionada?"):
                self.repo.remover_nota(int(sel[0]))
                carregar()

        self.botao(form, "Lançar nota", lancar).pack(fill="x", pady=(20, 8))
        self.botao(form, "Excluir selecionada", excluir, "perigo").pack(fill="x")
        if not alunos:
            self.rotulo(form, "Nenhum aluno cadastrado.", 9, cor=c["danger"]).pack(anchor="w", pady=8)
        carregar()

    # ------------------------------------------------------------ calendário
    def _pagina_calendario(self, corpo):
        c = self.c
        pode_editar = self.perfil() in ("professor", "administrador")
        if pode_editar:
            corpo.columnconfigure(1, weight=1)
            corpo.rowconfigure(0, weight=1)
            ext, form = self.card(corpo)
            ext.grid(row=0, column=0, sticky="nsw", padx=(0, 16))
            self.rotulo(form, "Novo evento", 13, "bold").pack(anchor="w")
            e_data = self.entrada(form, "DATA (DD/MM/AAAA)", largura=24)
            e_desc = self.entrada(form, "DESCRIÇÃO", largura=24)
            ext2, inn = self.card(corpo, padding=0)
            ext2.grid(row=0, column=1, sticky="nsew")
        else:
            ext2, inn = self.card(corpo, padding=0)
            ext2.pack(fill="both", expand=True)

        mold, tv = self.tabela(inn, ("Data", "Evento", "Situação"), (120, 360, 120), 12)
        mold.pack(fill="both", expand=True)
        tv.tag_configure("futuro", foreground=c["text"])
        tv.tag_configure("passado", foreground=c["muted"])
        eventos = []

        def carregar():
            eventos[:] = self.repo.eventos_ordenados()
            tv.delete(*tv.get_children())
            for i, ev in enumerate(eventos):
                futuro = ev["data"] >= hoje_iso()
                tv.insert("", "end", iid=str(i), values=(formatar_data(ev["data"]), ev["descricao"],
                                                         "Próximo" if futuro else "Realizado"),
                          tags=("futuro" if futuro else "passado",))

        if pode_editar:
            def adicionar():
                try:
                    self.repo.adicionar_evento(e_data.get(), e_desc.get())
                except ValueError as erro:
                    messagebox.showwarning("Calendário", str(erro))
                    return
                e_data.delete(0, "end")
                e_desc.delete(0, "end")
                carregar()

            def excluir():
                sel = tv.selection()
                if not sel:
                    messagebox.showinfo("Calendário", "Selecione um evento na tabela.")
                    return
                if messagebox.askyesno("Calendário", "Excluir o evento selecionado?"):
                    self.repo.remover_evento(eventos[int(sel[0])])
                    carregar()

            self.botao(form, "Adicionar evento", adicionar).pack(fill="x", pady=(20, 8))
            self.botao(form, "Excluir selecionado", excluir, "perigo").pack(fill="x")
        carregar()

    # -------------------------------------------------------------- arquivos
    def _pagina_arquivos(self, corpo):
        c = self.c
        topo = tk.Frame(corpo, bg=c["bg"])
        topo.pack(fill="x", pady=(0, 14))
        ext, inn = self.card(corpo, padding=0)
        ext.pack(fill="both", expand=True)
        mold, tv = self.tabela(inn, ("Arquivo", "Enviado por", "Data", "Tamanho"), (320, 200, 140, 100), 12)
        mold.pack(fill="both", expand=True)

        def carregar():
            linhas = []
            for a in self.repo.dados["arquivos"]:
                kb = a["tamanho"] / 1024
                tamanho = f"{kb:.1f} KB" if kb < 1024 else f"{kb / 1024:.1f} MB"
                linhas.append((a["nome"], self.repo.usuario(a["usuario"]).get("nome", a["usuario"]),
                               a["data"], tamanho.replace(".", ",")))
            self.preencher(tv, linhas)

        def enviar():
            caminho = filedialog.askopenfilename(
                title="Selecionar arquivo",
                filetypes=[("Todos os arquivos", "*.*"), ("PDF", "*.pdf"), ("Documentos", "*.docx *.txt")])
            if caminho:
                self.repo.registrar_arquivo(caminho, self.usuario)
                messagebox.showinfo("Arquivos", "Arquivo compartilhado com sucesso!")
                carregar()

        self.botao(topo, "+  Compartilhar arquivo", enviar).pack(side="left")
        self.rotulo(topo, "O sistema registra nome, autor, data e tamanho do arquivo.", 9,
                    cor=c["muted"]).pack(side="left", padx=14)
        carregar()

    # --------------------------------------------------------- administração
    def _pagina_admin(self, corpo):
        c = self.c
        topo = tk.Frame(corpo, bg=c["bg"])
        topo.pack(fill="x", pady=(0, 14))

        ext, inn = self.card(corpo, padding=0)
        ext.pack(fill="both", expand=True)
        mold, tv = self.tabela(inn, ("Nome", "E-mail", "Perfil", "Cadastro", "Último login"),
                               (200, 220, 110, 140, 140), 12)
        mold.pack(fill="both", expand=True)

        def carregar():
            self.preencher(tv, [(u["nome"], e, u["perfil"].capitalize(), u["data_cadastro"],
                                 u.get("ultimo_login") or "Nunca")
                                for e, u in self.repo.dados["usuarios"].items()])

        def backup():
            destino = filedialog.asksaveasfilename(title="Salvar backup", defaultextension=".json",
                                                   initialfile="backup_academico.json",
                                                   filetypes=[("JSON", "*.json")])
            if destino:
                try:
                    self.repo.exportar_backup(destino)
                except OSError as erro:
                    messagebox.showerror("Backup", f"Falha no backup: {erro}")
                    return
                messagebox.showinfo("Backup", "Backup dos dados realizado com sucesso!")

        def restaurar():
            origem = filedialog.askopenfilename(title="Selecionar backup", filetypes=[("JSON", "*.json")])
            if not origem or not messagebox.askyesno(
                    "Restaurar", "Os dados atuais serão substituídos pelo backup. Continuar?"):
                return
            try:
                self.repo.restaurar_backup(origem)
            except (OSError, ValueError) as erro:
                messagebox.showerror("Restaurar", f"Falha na restauração: {erro}")
                return
            messagebox.showinfo("Restaurar", "Dados restaurados com sucesso!")
            if self.usuario not in self.repo.dados["usuarios"]:
                self.usuario = None
            self.construir()

        self.botao(topo, "Fazer backup", backup).pack(side="left")
        self.botao(topo, "Restaurar backup", restaurar, "secundario").pack(side="left", padx=8)
        est = self.repo.estatisticas()
        self.rotulo(topo, f"{len(self.repo.dados['usuarios'])} usuários · {est['total']} notas · "
                          f"{len(self.repo.dados['arquivos'])} arquivos", 10, cor=c["muted"]).pack(side="right")
        carregar()


def iniciar():
    App().mainloop()
