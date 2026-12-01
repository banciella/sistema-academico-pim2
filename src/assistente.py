"""Assistente acadêmico: respostas por palavra-chave e recomendação de materiais."""
import unicodedata

MATERIAIS = {
    "Python": {
        "Livros": ["Python Crash Course", "Fluent Python", "Automate the Boring Stuff"],
        "Cursos": ["Python para Iniciantes", "Data Science com Python", "Web Development com Django"],
        "Artigos": ["Estruturas de Dados", "POO em Python", "Testes Unitários"],
    },
    "Inteligência Artificial": {
        "Livros": ["Hands-On Machine Learning", "Deep Learning", "Pattern Recognition"],
        "Cursos": ["Machine Learning Básico", "Deep Learning Avançado", "NLP com Python"],
        "Artigos": ["Redes Neurais Convolucionais", "Algoritmos Genéticos", "Reinforcement Learning"],
    },
    "Matemática": {
        "Livros": ["Cálculo I", "Álgebra Linear", "Estatística Aplicada"],
        "Cursos": ["Cálculo Diferencial", "Álgebra para Computação", "Probabilidade"],
        "Artigos": ["Teoria dos Grafos", "Otimização Matemática", "Análise Numérica"],
    },
}

RESPOSTAS = [
    (("como estudar", "estudar", "estudo"),
     "Crie um cronograma de estudos, use a técnica Pomodoro (25 min de estudo e 5 min de descanso) "
     "e revise o conteúdo regularmente."),
    (("python",),
     "Python é ótimo para começar! Pratique com projetos pequenos e participe de comunidades como a PyLadies."),
    (("inteligencia artificial", "machine learning", " ia ", "ia"),
     "IA envolve Machine Learning, Deep Learning e NLP. Comece com regressão linear e evolua para redes neurais."),
    (("matematica", "calculo", "algebra", "estatistica"),
     "Matemática é a base da computação. Foque em álgebra, cálculo, estatística e lógica."),
    (("prova", "avaliacao", "exame"),
     "Para as provas: revise os conceitos principais, resolva exercícios anteriores e descanse bem na véspera."),
    (("tcc", "pim", "trabalho"),
     "Para trabalhos longos: defina um tema claro, monte um cronograma e busque orientação com frequência."),
    (("estagio", "emprego", "curriculo", "linkedin"),
     "Para o estágio: atualize o LinkedIn, prepare um bom currículo e pratique entrevistas."),
    (("oi", "ola", "bom dia", "boa tarde", "boa noite"),
     "Olá! Sou o assistente acadêmico. Pergunte sobre estudos, provas, Python, IA, matemática, PIM ou estágio."),
]

DICA_GERAL = ("Estou aqui para ajudar! Algumas dicas gerais:\n"
              "• Organize seu tempo de estudo\n"
              "• Participe das discussões no fórum\n"
              "• Não hesite em pedir ajuda ao professor\n"
              "• Revise o material regularmente\n\n"
              "Tente perguntar sobre: como estudar, prova, Python, IA, matemática, PIM ou estágio.")

SUGESTOES = ["Como estudar?", "Dicas para prova", "Python", "Inteligência Artificial", "Estágio"]


def normalizar(texto):
    sem_acento = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in sem_acento if unicodedata.category(c) != "Mn")


def responder(pergunta):
    texto = f" {normalizar(pergunta)} "
    for chaves, resposta in RESPOSTAS:
        for chave in chaves:
            alvo = chave if chave.startswith(" ") else f" {chave}"
            if alvo in texto or (len(chave) > 3 and chave in texto):
                return _com_materiais(resposta, texto)
    return DICA_GERAL


def _com_materiais(resposta, texto):
    for area, chaves in (("Python", ("python",)),
                         ("Inteligência Artificial", (" ia ", "inteligencia artificial", "machine learning")),
                         ("Matemática", ("matematica", "calculo", "algebra", "estatistica"))):
        if any(chave in texto for chave in chaves):
            m = MATERIAIS[area]
            resposta += (f"\n\nRecomendações de {area}:\n• Livro: {m['Livros'][0]}\n"
                         f"• Curso: {m['Cursos'][0]}\n• Artigo: {m['Artigos'][0]}")
            break
    return resposta
