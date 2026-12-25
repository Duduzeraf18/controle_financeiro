# controle_financeiro

Controle de receitas e despesas do casal. A visão do projeto está em [docs/projeto.md](docs/projeto.md).

## Como rodar a API

Precisa do Docker Desktop aberto e do Python 3.14.

**Só na primeira vez**, dentro de `api/`:

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

**No dia a dia:**

1. Na raiz do projeto, ligue o banco:

   ```
   docker compose up -d db
   ```

2. Dentro de `api/`, crie ou atualize as tabelas:

   ```
   .venv\Scripts\python -m alembic upgrade head
   ```

3. Ainda em `api/`, ligue a API:

   ```
   .venv\Scripts\python -m fastapi dev main.py
   ```

4. Abra <http://127.0.0.1:8000/docs> para usar. Para desligar a API, aperte `Ctrl+C` no terminal.

Os valores são em centavos: R$ 150,00 = `15000`.

## Testes

Com o banco ligado, dentro de `api/`:

```
.venv\Scripts\python -m pytest
```
