"""Persistência dos dados em JSON e regras de negócio do sistema."""
import datetime
import hashlib
import json
import os
import sys

if getattr(sys, "frozen", False):  # executável gerado pelo PyInstaller
    PASTA_PROJETO = os.path.dirname(sys.executable)
else:
    PASTA_PROJETO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARQUIVO_DADOS = os.path.join(PASTA_PROJETO, "dados", "dados_academicos.json")
PERFIS = ["aluno", "professor", "administrador"]
SENHA_DEMO = "123456"


def agora():
    return datetime.datetime.now().strftime("%d/%m/%Y %H:%M")


def hoje_iso():
    return datetime.date.today().isoformat()


def gerar_hash(senha):
    return hashlib.sha256(senha.encode("utf-8")).hexdigest()


def validar_email(email):
    if not email or "@" not in email or " " in email:
        return False
    usuario, dominio = email.rsplit("@", 1)
    return bool(usuario) and "." in dominio and not dominio.startswith(".") and not dominio.endswith(".")


def validar_senha(senha):
    return senha is not None and len(senha) >= 6


def converter_nota(texto):
    """Aceita '7', '7.5' ou '7,5'. Retorna float entre 0 e 10 ou lança ValueError."""
    try:
        nota = float(str(texto).strip().replace(",", "."))
    except ValueError:
        raise ValueError("Digite uma nota numérica, por exemplo 7,5.")
    if nota < 0 or nota > 10:
        raise ValueError("A nota deve estar entre 0 e 10.")
    return round(nota, 2)


def converter_data(texto):
    """Converte dd/mm/aaaa para aaaa-mm-dd."""
    try:
        return datetime.datetime.strptime(texto.strip(), "%d/%m/%Y").date().isoformat()
    except ValueError:
        raise ValueError("Use a data no formato dd/mm/aaaa, por exemplo 15/09/2025.")


def formatar_data(iso):
    try:
        return datetime.date.fromisoformat(iso).strftime("%d/%m/%Y")
    except ValueError:
        return iso


class Repositorio:
    def __init__(self, caminho=ARQUIVO_DADOS):
        self.caminho = caminho
        self.dados = self._estrutura_vazia()
        self.carregar()

    @staticmethod
    def _estrutura_vazia():
        return {"usuarios": {}, "mensagens": [], "notas": [], "eventos": [],
                "arquivos": [], "config": {"tema": "Claro"}}

    # ---------- arquivo ----------
    def carregar(self):
        if not os.path.exists(self.caminho):
            self._dados_iniciais()
            self.salvar()
            return
        with open(self.caminho, "r", encoding="utf-8") as f:
            conteudo = json.load(f)
        self.dados = self._mesclar(conteudo)

    def _mesclar(self, conteudo):
        base = self._estrutura_vazia()
        for chave, padrao in base.items():
            valor = conteudo.get(chave, padrao)
            base[chave] = valor if isinstance(valor, type(padrao)) else padrao
        return base

    def salvar(self):
        os.makedirs(os.path.dirname(self.caminho), exist_ok=True)
        temporario = self.caminho + ".tmp"
        with open(temporario, "w", encoding="utf-8") as f:
            json.dump(self.dados, f, ensure_ascii=False, indent=2)
        os.replace(temporario, self.caminho)

    def exportar_backup(self, destino):
        with open(destino, "w", encoding="utf-8") as f:
            json.dump(self.dados, f, ensure_ascii=False, indent=2)

    def restaurar_backup(self, origem):
        with open(origem, "r", encoding="utf-8") as f:
            conteudo = json.load(f)
        if not isinstance(conteudo, dict) or "usuarios" not in conteudo:
            raise ValueError("O arquivo escolhido não é um backup válido do sistema.")
        self.dados = self._mesclar(conteudo)
        self.salvar()

    def _dados_iniciais(self):
        """Contas e registros de demonstração para quem for testar o sistema."""
        self.dados = self._estrutura_vazia()
        for nome, email, perfil in [("Administrador do Sistema", "admin@unip.br", "administrador"),
                                    ("Prof. Ageu Alves", "professor@unip.br", "professor"),
                                    ("Ana Souza", "aluno@unip.br", "aluno"),
                                    ("Bruno Lima", "bruno@unip.br", "aluno")]:
            self.cadastrar_usuario(nome, email, SENHA_DEMO, perfil, salvar=False)
        for aluno, disciplina, nota in [("aluno@unip.br", "Programação Orientada a Objetos", 8.5),
                                        ("aluno@unip.br", "Banco de Dados", 7.0),
                                        ("aluno@unip.br", "Engenharia de Software", 9.0),
                                        ("bruno@unip.br", "Banco de Dados", 6.5)]:
            self.dados["notas"].append({"aluno": aluno, "disciplina": disciplina, "nota": nota,
                                        "data": agora(), "professor": "Prof. Ageu Alves"})
        ano = datetime.date.today().year
        for data, descricao in [(f"{ano}-08-04", "Início do semestre"),
                                (f"{ano}-09-22", "Prova bimestral"),
                                (f"{ano}-11-10", "Entrega do PIM"),
                                (f"{ano}-12-05", "Prova final"),
                                (f"{ano}-12-19", "Término do semestre")]:
            self.dados["eventos"].append({"data": data, "descricao": descricao})
        self.dados["mensagens"].append({"autor": "professor@unip.br", "nome": "Prof. Ageu Alves",
                                        "texto": "Bem-vindos ao fórum! Usem este espaço para tirar dúvidas da disciplina.",
                                        "data": agora()})

    # ---------- usuários ----------
    def cadastrar_usuario(self, nome, email, senha, perfil, salvar=True):
        nome = (nome or "").strip()
        email = (email or "").strip().lower()
        if len(nome) < 3:
            raise ValueError("Digite o nome completo.")
        if not validar_email(email):
            raise ValueError("E-mail inválido.")
        if not validar_senha(senha):
            raise ValueError("A senha deve ter pelo menos 6 caracteres.")
        if perfil not in PERFIS:
            raise ValueError("Escolha um perfil válido.")
        if email in self.dados["usuarios"]:
            raise ValueError("Já existe um usuário com este e-mail.")
        self.dados["usuarios"][email] = {"nome": nome, "senha": gerar_hash(senha), "perfil": perfil,
                                         "data_cadastro": agora(), "ultimo_login": None}
        if salvar:
            self.salvar()

    def autenticar(self, email, senha):
        email = (email or "").strip().lower()
        usuario = self.dados["usuarios"].get(email)
        if not usuario or usuario["senha"] != gerar_hash(senha or ""):
            return None
        usuario["ultimo_login_anterior"] = usuario.get("ultimo_login")
        usuario["ultimo_login"] = agora()
        self.salvar()
        return email

    def usuario(self, email):
        return self.dados["usuarios"].get(email, {})

    def alunos(self):
        return sorted(((e, u["nome"]) for e, u in self.dados["usuarios"].items() if u["perfil"] == "aluno"),
                      key=lambda x: x[1])

    # ---------- fórum ----------
    def postar_mensagem(self, email, texto):
        texto = (texto or "").strip()
        if not texto:
            raise ValueError("Escreva uma mensagem antes de publicar.")
        self.dados["mensagens"].append({"autor": email, "nome": self.usuario(email).get("nome", email),
                                        "texto": texto, "data": agora()})
        self.salvar()

    def mensagens_de(self, email):
        return [m for m in self.dados["mensagens"] if m["autor"] == email]

    # ---------- notas ----------
    def adicionar_nota(self, aluno, disciplina, nota_texto, professor_email):
        if self.usuario(aluno).get("perfil") != "aluno":
            raise ValueError("Selecione um aluno.")
        disciplina = (disciplina or "").strip()
        if not disciplina:
            raise ValueError("Informe a disciplina.")
        nota = converter_nota(nota_texto)
        self.dados["notas"].append({"aluno": aluno, "disciplina": disciplina, "nota": nota, "data": agora(),
                                    "professor": self.usuario(professor_email).get("nome", professor_email)})
        self.salvar()
        return nota

    def remover_nota(self, indice):
        del self.dados["notas"][indice]
        self.salvar()

    def notas_do_aluno(self, aluno):
        return [n for n in self.dados["notas"] if n["aluno"] == aluno]

    @staticmethod
    def media(notas):
        return sum(n["nota"] for n in notas) / len(notas) if notas else None

    def estatisticas(self):
        notas = self.dados["notas"]
        return {"total": len(notas), "media": self.media(notas),
                "alunos": len({n["aluno"] for n in notas})}

    # ---------- calendário ----------
    def adicionar_evento(self, data_br, descricao):
        descricao = (descricao or "").strip()
        if not descricao:
            raise ValueError("Informe a descrição do evento.")
        self.dados["eventos"].append({"data": converter_data(data_br), "descricao": descricao})
        self.salvar()

    def remover_evento(self, evento):
        self.dados["eventos"].remove(evento)
        self.salvar()

    def eventos_ordenados(self):
        return sorted(self.dados["eventos"], key=lambda e: e["data"])

    def proximos_eventos(self, limite=4):
        return [e for e in self.eventos_ordenados() if e["data"] >= hoje_iso()][:limite]

    # ---------- arquivos ----------
    def registrar_arquivo(self, caminho, email):
        self.dados["arquivos"].append({"nome": os.path.basename(caminho), "usuario": email,
                                       "data": agora(), "tamanho": os.path.getsize(caminho)})
        self.salvar()

    def arquivos_de(self, email):
        return [a for a in self.dados["arquivos"] if a["usuario"] == email]

    # ---------- configuração ----------
    def salvar_tema(self, tema):
        self.dados["config"]["tema"] = tema
        self.salvar()
