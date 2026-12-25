# Etapa 1: banco no Docker e conexão da API

O PostgreSQL roda num container, e a API já consegue conversar com ele. Ainda não há tabelas; elas começam na Etapa 2.

## Arquivos

| Arquivo | O que faz |
|---|---|
| `compose.yaml` | Diz ao Docker como subir o PostgreSQL 18. |
| `api/db/01-criar-banco-de-teste.sql` | Cria o banco dos testes. Roda sozinho só na primeira vez que o banco sobe. |
| `api/requirements.txt` | Ganhou SQLAlchemy, psycopg e Alembic. |
| `api/banco.py` | Faz a conexão da API com o banco. |
| `api/conftest.py` | Prepara o banco de teste. O pytest lê esse arquivo sozinho. |
| `api/test_banco.py` | Prova que a conexão funciona, com um `SELECT 1`. |

São dois bancos: `controle_financeiro` (os seus dados) e `controle_financeiro_teste` (só dos testes).

## As peças do `banco.py`

- **`URL_DO_BANCO`**: o endereço do banco. Na VPS virá da variável `DATABASE_URL`.
- **`engine`**: cuida das conexões com o banco.
- **`Session`**: uma conversa com o banco, em que você lê, grava e confirma com `commit`.
- **`Base`**: a classe da qual toda tabela vai herdar.
- **`obter_sessao`**: abre uma sessão para cada requisição e fecha no fim.
- **`Sessao`**: atalho para uma rota pedir a sessão, escrevendo `sessao: Sessao` nos parâmetros.

## A ideia do `conftest.py`

Uma *fixture* é algo que o pytest prepara e entrega ao teste. Quando um teste tem o parâmetro `sessao`, ele recebe a fixture de mesmo nome.

A nossa desfaz (`rollback`) tudo o que o teste gravou. Assim, um teste nunca atrapalha o outro.

## Comandos

Com o Docker Desktop aberto, na raiz do projeto:

```
docker compose up -d db     # liga o banco
docker compose ps           # mostra se está "healthy"
docker compose down         # desliga e mantém os dados
docker compose down -v      # desliga e APAGA os dados
```

Para rodar os testes, com o banco ligado:

```
cd api
.venv\Scripts\python -m pytest -v
```
