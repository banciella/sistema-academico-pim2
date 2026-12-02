# Sistema Acadêmico Colaborativo com Apoio de I.A

Projeto Integrado Multidisciplinar (PIM II) do curso de Análise e Desenvolvimento de Sistemas da UNIP.

Aplicação de desktop em Python com interface gráfica em Tkinter. Ela centraliza as informações acadêmicas de alunos, professores e administradores em um só lugar.

## Funcionalidades

- Cadastro e login com perfis: aluno, professor e administrador
- Dashboard pessoal com média, notas, mensagens e próximos eventos
- Fórum acadêmico, com filtro para ver só as suas mensagens
- Assistente I.A com respostas por palavra-chave e sugestões rápidas
- Recomendação de materiais (livros, cursos e artigos) por área
- Notas: o professor lança e exclui; o aluno consulta a própria média
- Calendário acadêmico: o professor e o administrador cadastram eventos
- Registro de arquivos compartilhados
- Administração: lista de usuários, backup e restauração em JSON
- Temas Claro, Escuro e Azul
- Dados salvos em JSON e senhas guardadas como hash SHA-256

## Como executar

Requisito: Python 3.10 ou superior (o Tkinter já vem junto no Windows).

1. Clique em **Code > Download ZIP** nesta página e extraia o arquivo.
2. Abra a pasta extraída no terminal (ou no VS Code).
3. Execute:

python main.py

Não precisa instalar bibliotecas: o projeto usa só a biblioteca padrão do Python.
## Contas de teste

Criadas automaticamente na primeira execução. A senha de todas é `123456`.

| Perfil | E-mail |
|---|---|
| Administrador | admin@unip.br |
| Professor | professor@unip.br |
| Aluno | aluno@unip.br |

Para voltar aos dados iniciais, apague o arquivo `dados/dados_academicos.json`.

## Estrutura

```
main.py              Ponto de entrada
src/repositorio.py   Persistência em JSON e regras de negócio
src/assistente.py    Assistente I.A e materiais recomendados
src/interface.py     Telas em Tkinter
dados/               Arquivo de dados gerado na execução
```

## Equipe

Guilherme Bonfim dos Santos · João Vitor Franco Silva · Antônio José Santana Lazaro da Costa · Felipe Comenale Banciella · Gustavo de Farias Tenório Souza · Gustavo de Carvalho Pereira

Orientação: Prof. Ageu Alves · UNIP · São Paulo, 2025
