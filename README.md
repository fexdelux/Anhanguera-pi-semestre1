# Biblioteca acadêmica

Sistema de console do **Projeto Integrado Síntese - Dados**, curso de Ciência de Dados da Anhanguera. Aluno: Fernando Henrique da Silva Nascimento de Souza. Professora: Vanice Dalto. Mediador: João Santos.

A aplicação demonstra orientação a objetos, cadastros, consultas e regras de empréstimo e devolução. Usa **Python 3.13**, **Textual** para as telas e **PostgreSQL 17** para persistência. Apenas o banco roda no Docker; o aplicativo roda diretamente no computador, sem ambiente virtual e sem contêiner.

## Iniciar

Pré-requisitos: Python 3.13 e Docker Desktop iniciado com contêineres Linux. No terminal, abra esta pasta `codigo` e execute:

```powershell
python -m pip install -r requirements.txt
```

O `.env` local já foi preparado. Em uma nova cópia do projeto, crie-o a partir do exemplo e confira os valores antes de iniciar:

```powershell
Copy-Item .env.example .env
```

Não sobrescreva um `.env` que já tenha suas configurações. Depois:

```powershell
docker compose up -d --wait
python main.py
```

O menu pode ser operado pelo teclado e pelo mouse no terminal. Recomenda-se uma janela com **120 colunas e 40 linhas** ou maior.

## Menus

```text
Principal
  1. Cadastros
     1. Usuários
        Cadastrar / Consultar / Alterar / Excluir / Voltar
     2. Livros
        Cadastrar / Consultar / Alterar / Excluir / Voltar
     0. Voltar
  2. Empréstimos
     1. Registrar empréstimo
     2. Registrar devolução
     3. Consultar empréstimos em aberto
     4. Consultar histórico
     0. Voltar
  0. Sair
```

- **Tab / Shift+Tab:** mover o foco; **Enter:** acionar o botão em foco; **setas:** selecionar uma linha na tabela.
- **Esc:** voltar ou cancelar o formulário. **Ctrl+Q:** pedir confirmação para sair.
- Nos cadastros: **F2** cadastrar, **F3** consultar, **F4** alterar e **F8** excluir.
- Usuários: busca por nome ou identificação. Livros: todos, título, autor, ano ou disponíveis; selecione o critério e clique em Consultar.
- Para alterar, excluir ou devolver, selecione a linha correspondente primeiro.
- Salvar confirma o formulário. Cancelar não grava. Empréstimos mostram usuário e livro para confirmação adicional; exclusões e devoluções também pedem confirmação.

## Demonstração

O seed cadastra os leitores fictícios `LEITOR001` e `LEITOR002` e três livros. Consulte Livros para verificar os códigos e as cópias disponíveis.

1. Em Empréstimos, registre `LEITOR001` e um código de livro disponível.
2. Confira a redução da disponibilidade e a lista Em aberto.
3. Selecione o empréstimo e registre a devolução.
4. Consulte Histórico para ver a situação Devolvido.
5. Cadastre novos usuários e livros para exercitar alteração e exclusão.

Cada empréstimo representa **uma cópia**. A última cópia não pode ser emprestada duas vezes. Devoluções repetidas são rejeitadas. Empréstimo e disponibilidade são gravados na mesma transação; falhas desfazem a operação. Livros e usuários com qualquer empréstimo no histórico não podem ser excluídos. Identificação do usuário e código do livro não são editáveis. As cópias são definidas no cadastro; depois só mudam por empréstimo ou devolução.

## Banco e configurações

O `.env` contém `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`, `POSTGRES_USER` e `POSTGRES_PASSWORD`. O Python lê esse arquivo com a biblioteca padrão; variáveis do ambiente têm prioridade. Use linhas `CHAVE=valor`, sem interpolação de variáveis. Os valores do exemplo são somente para demonstração local.

O banco é publicado apenas em `127.0.0.1`, porta padrão do projeto **5433**, evitando conflito com PostgreSQL na porta 5432. O host é usado pelo aplicativo; o Compose usa a porta para publicar o banco. No DBeaver, utilize os mesmos valores do `.env`.

Tabelas: `usuarios` (identificação, nome, contato), `livros` (código, título, autor, ano, cópias disponíveis) e `emprestimos` (id, usuário, livro, ativo). Não há dimensões, auditoria, multas, reservas ou controle individual de exemplares. Nome e título no histórico são consultados dos cadastros atuais.

Os arquivos `scripts/SQL/01_tabelas.sql` e `02_seed.sql` são executados automaticamente pelo PostgreSQL, em ordem, **somente na primeira inicialização de um volume vazio**. Reiniciar o contêiner não reaplica os scripts e não apaga os dados. Não execute o seed novamente sobre o banco já populado.

```powershell
docker compose ps
docker compose logs banco
docker compose stop
docker compose up -d --wait
```

O volume `dados_postgres` conserva os dados. Não remova o volume se quiser manter o acervo. Alterar usuário, senha ou banco no `.env` não altera automaticamente um volume já inicializado.

## Arquivos

```text
main.py                 Inicialização e verificação da conexão
principal.py            Aplicação Textual
configuracao.py         Leitura do .env
banco.py                Conexões com PostgreSQL
biblioteca.py           Regras de negócio e SQL parametrizado
entidades/              Livro, Usuario e Emprestimo
telas/                  Menus, cadastros, circulação e estilo
scripts/SQL/            Criação das tabelas e seed
tests/                  Testes de regras e navegação
compose.yaml            Apenas o serviço PostgreSQL
```

As entidades usam `dataclasses`. A classe `Biblioteca` concentra as operações e independe das telas. As únicas dependências diretas externas são Textual e Psycopg; não há ORM nem biblioteca adicional para `.env`.

## Testes

Com o banco iniciado:

```powershell
python -m unittest discover -s tests -v
```

Os testes usam PostgreSQL real em esquemas temporários exclusivos e removem somente esses esquemas ao finalizar. Não alteram os dados de demonstração. Incluem CRUD, filtros, integridade do histórico, rollback, concorrência da última cópia, devolução concorrente e navegação automatizada no Textual. Essa navegação é executada sem abrir uma janela de terminal; não substitui prints reais para o relatório.

## Código e documentação

Repositório definido: [fexdelux/Anhanguera-pi-semestre1](https://github.com/fexdelux/Anhanguera-pi-semestre1). A publicação deve ser conferida separadamente.

A prévia Word v3, na pasta trabalhos, apresenta a implementação com Textual e PostgreSQL e os prints reais fornecidos pelo aluno. As versões anteriores foram preservadas como histórico. Os diagramas devem ser conferidos com o esquema SQL antes da entrega.

Referências técnicas: [Textual](https://textual.textualize.io/), [Psycopg](https://www.psycopg.org/psycopg3/docs/) e [imagem oficial PostgreSQL](https://hub.docker.com/_/postgres).

