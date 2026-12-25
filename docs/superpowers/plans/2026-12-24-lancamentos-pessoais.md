# Lançamentos pessoais (servidor) — Plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Objetivo:** API para o usuário criar, listar por mês, editar e apagar os próprios lançamentos e ver o saldo do mês, com os dados num PostgreSQL rodando no Docker.

**Arquitetura:** Módulos planos em `api/`, seguindo o padrão atual (`main.py` + `test_*.py` lado a lado). `banco.py` cuida da conexão, `usuarios.py` do usuário e da peça "usuário atual", e `lancamentos.py` do modelo, dos formatos e das rotas. Os testes rodam contra um banco Postgres separado (`controle_financeiro_teste`), e cada teste é desfeito no fim (transação com savepoint).

**Tecnologias:** FastAPI 0.168.3, SQLAlchemy 2, psycopg 3, Alembic, PostgreSQL 18 (Docker Compose), pytest 9.2.0, Python 3.14 (o `api/.venv` que já existe).

**Desenho:** [docs/superpowers/specs/2026-12-24-lancamentos-pessoais-design.md](../specs/2026-12-24-lancamentos-pessoais-design.md)

## Restrições gerais

- Comandos Python sempre a partir de `api/`, com o Python do venv: `.venv/Scripts/python -m ...`. Comandos `docker compose` a partir da raiz do repositório.
- Nomes do domínio em português (rotas, campos, funções, testes), como no `/saude` atual. Termos técnicos do SQLAlchemy ficam em inglês (`engine`, `SessionLocal`, `Base`).
- Tipos aceitos, exatamente assim: `receita`, `despesa`.
- Categorias aceitas, exatamente assim. Receita: `Salário`, `Vale Alimentação`, `Décimo Terceiro`, `Bonificação`, `Outros`. Despesa: `Moradia`, `Reforma`, `Transporte`, `Gasolina`, `Manutenção da Moto`, `Manutenção do Carro`, `Internet`, `Água`, `Luz`, `Comida`, `Saúde`, `Lazer`, `Outros`. Categoria do outro tipo responde `422`.
- O valor anda em centavos: campo `valor_centavos`, inteiro maior que zero, coluna `BigInteger`.
- O mês vem no formato `AAAA-MM`. Sem mês, vale o mês corrente pela data do servidor.
- Lançamento de outra pessoa ou inexistente: `404` com `{"detail": "Lançamento não encontrado"}`.
- `descricao` é opcional e tem no máximo 200 caracteres.
- No Docker roda só o banco (`compose.yaml`, serviço `db`, imagem `postgres:18`).
- As dependências novas vão para `api/requirements.txt` com versão exata (`==`).
- Commits com prefixo convencional em português (`feat:`, `test:`, `docs:`, `chore:`), feitos só dos arquivos da tarefa e terminando com a linha `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Foco da revisão

1. Lançamento no último dia do mês (31/12) e no primeiro do mês seguinte (01/01): cada um aparece só no próprio mês. Teste na Tarefa 4.
2. `mes` mal formatado (`2026-13`, `12/2026`, `2026-1`) responde `422`, nunca `500`. Testes nas Tarefas 4 e 6.
3. Mês sem nenhum lançamento: o saldo vem como zeros, não `null` nem erro. Teste na Tarefa 6.
4. Valor acima de 2³¹ centavos (um zero digitado a mais, por exemplo `3000000000`) é aceito, sem estourar a coluna. Teste na Tarefa 3.
5. Descrição com 201 caracteres responde `422` (e a de 200 passa), em vez de erro do banco. Teste na Tarefa 3.

---

### Tarefa 1: Banco no Docker e sessão da API

**Arquivos:**
- Criar: `compose.yaml`
- Criar: `api/db/01-criar-banco-de-teste.sql`
- Criar: `api/banco.py`
- Criar: `api/conftest.py`
- Criar: `api/test_banco.py`
- Modificar: `api/requirements.txt`

**Interfaces:**
- Produz (`banco.py`):
  - `URL_DO_BANCO: str`, lida de `DATABASE_URL`, com padrão `postgresql+psycopg://postgres:postgres@localhost:5432/controle_financeiro`.
  - `engine`, `SessionLocal` e `class Base(DeclarativeBase)`.
  - `obter_sessao() -> Iterator[Session]`, dependência do FastAPI.
  - `Sessao = Annotated[Session, Depends(obter_sessao)]`.
- Produz (`conftest.py`):
  - Fixture de sessão `engine_de_teste`: aponta para `DATABASE_URL_TESTE`, com padrão `postgresql+psycopg://postgres:postgres@localhost:5432/controle_financeiro_teste`, e roda `Base.metadata.drop_all` + `create_all` no início.
  - Fixture `sessao -> Session`: cada teste roda numa transação desfeita no fim.

- [ ] **Passo 1: Instalar as dependências e fixar as versões**

Rode `.venv/Scripts/python -m pip install sqlalchemy "psycopg[binary]" alembic`. Depois acrescente ao `requirements.txt`, com `==`, as versões instaladas de `SQLAlchemy`, `psycopg`, `psycopg-binary` e `alembic` (veja em `.venv/Scripts/python -m pip freeze`).

- [ ] **Passo 2: Escrever o `compose.yaml` e o script do banco de teste**

O `compose.yaml` tem o serviço `db` com:
- imagem `postgres:18` e variáveis `POSTGRES_USER=postgres`, `POSTGRES_PASSWORD=postgres`, `POSTGRES_DB=controle_financeiro`;
- porta `"5432:5432"` e healthcheck `pg_isready -U postgres`;
- volume nomeado `dados-postgres` montado em `/var/lib/postgresql`. É esse caminho mesmo: a partir do Postgres 18 a imagem espera o volume ali, não em `.../data`;
- `./api/db` montado em `/docker-entrypoint-initdb.d:ro`.

`api/db/01-criar-banco-de-teste.sql` contém `CREATE DATABASE controle_financeiro_teste;`.

- [ ] **Passo 3: Subir o banco e conferir**

Se o Docker Desktop estiver parado, abra-o primeiro. Rode `docker compose up -d db` e depois `docker compose exec db psql -U postgres -c "\l"`.
Esperado: a lista mostra `controle_financeiro` e `controle_financeiro_teste`. Se a porta 5432 já estiver ocupada por um Postgres instalado no Windows, pare e avise.

- [ ] **Passo 4: Escrever o teste que falha** (`api/test_banco.py`)

```python
from sqlalchemy import text

def test_banco_de_teste_responde(sessao):
    assert sessao.execute(text("SELECT 1")).scalar() == 1
```

- [ ] **Passo 5: Rodar e ver falhar**

Rode `.venv/Scripts/python -m pytest test_banco.py -v`.
Esperado: ERROR com `fixture 'sessao' not found`.

- [ ] **Passo 6: Implementar `banco.py` e `conftest.py`**

A fixture `sessao` segue a receita do SQLAlchemy 2 para "entrar numa transação externa":
- `conexao = engine_de_teste.connect()` e `transacao = conexao.begin()`;
- `Session(bind=conexao, join_transaction_mode="create_savepoint")`;
- no fim, `sessao.close()`, `transacao.rollback()` e `conexao.close()`.

Com isso, os `commit()` das rotas viram savepoints e tudo é desfeito ao final de cada teste.

- [ ] **Passo 7: Rodar e ver passar**

Rode `.venv/Scripts/python -m pytest -v`.
Esperado: `test_banco_de_teste_responde` e `test_saude_responde_ok` passam.

- [ ] **Passo 8: Commit**

Mensagem: `feat: banco PostgreSQL no Docker e sessão da API`.

---

### Tarefa 2: Usuário e a peça "usuário atual"

**Arquivos:**
- Criar: `api/usuarios.py`
- Criar: `api/test_usuarios.py`
- Modificar: `api/conftest.py`

**Interfaces:**
- Usa: `Base`, `Sessao`, `obter_sessao` (Tarefa 1); fixture `sessao`.
- Produz (`usuarios.py`):
  - `class Usuario(Base)`: tabela `usuarios`, com `id: Mapped[int]` (chave primária) e `nome: Mapped[str]` (`String(100)`).
  - `NOME_USUARIO_DEV = "Usuário de desenvolvimento"`.
  - `usuario_atual(sessao: Sessao) -> Usuario`: busca o usuário com `nome == NOME_USUARIO_DEV` e o cria (com commit) se não existir.
  - `UsuarioAtual = Annotated[Usuario, Depends(usuario_atual)]`.
- Produz (`conftest.py`):
  - fixtures `ana` e `bruno` (`Usuario` gravados na `sessao`);
  - fixture `cliente -> TestClient`: troca `obter_sessao` pela `sessao` do teste e limpa `app.dependency_overrides` no fim;
  - fixture `entrar_como(cliente) -> Callable[[Usuario], None]`: troca `usuario_atual` por `lambda: usuario`.

- [ ] **Passo 1: Escrever o teste que falha** (`api/test_usuarios.py`)

```python
from sqlalchemy import func, select
from usuarios import NOME_USUARIO_DEV, Usuario, usuario_atual

def test_usuario_atual_cria_o_usuario_de_desenvolvimento_uma_vez_so(sessao):
    primeiro = usuario_atual(sessao)
    segundo = usuario_atual(sessao)
    assert primeiro.id == segundo.id
    assert primeiro.nome == NOME_USUARIO_DEV == "Usuário de desenvolvimento"
    assert sessao.scalar(select(func.count()).select_from(Usuario)) == 1
```

- [ ] **Passo 2: Rodar e ver falhar**

Rode `.venv/Scripts/python -m pytest test_usuarios.py -v`.
Esperado: FAIL com `ModuleNotFoundError: No module named 'usuarios'`.

- [ ] **Passo 3: Implementar `usuarios.py` e as fixtures novas do `conftest.py`**

O `conftest.py` passa a importar `from main import app` e `from usuarios import Usuario, usuario_atual`, para que os modelos entrem no `Base.metadata` antes do `create_all`.

- [ ] **Passo 4: Rodar e ver passar**

Rode `.venv/Scripts/python -m pytest -v`.
Esperado: os 3 testes passam.

- [ ] **Passo 5: Commit**

Mensagem: `feat: usuário e peça provisória de usuário atual`.

---

### Tarefa 3: Criar lançamento

**Arquivos:**
- Criar: `api/lancamentos.py`
- Criar: `api/test_lancamentos.py`
- Modificar: `api/main.py` (`app.include_router(lancamentos.router)`)
- Modificar: `api/conftest.py` (fixture `lancar`)

**Interfaces:**
- Usa: `Base`, `Sessao` (Tarefa 1); `Usuario`, `UsuarioAtual` (Tarefa 2); fixtures `cliente`, `entrar_como`, `ana`, `bruno`.
- Produz (`lancamentos.py`):
  - `class Tipo(StrEnum)`: `RECEITA="receita"` e `DESPESA="despesa"`.
  - `class Categoria(StrEnum)`: `MORADIA="Moradia"`, `REFORMA="Reforma"`, `TRANSPORTE="Transporte"`, `SAUDE="Saúde"`, `LAZER="Lazer"` e `SALARIO="Salário"`.
  - `CATEGORIAS_POR_TIPO: dict[Tipo, list[Categoria]]`: diz quais categorias valem para cada tipo; `LancamentoEntrada` recusa a combinação errada.
  - `class Lancamento(Base)`, tabela `lancamentos`, com as colunas:
    - `id` (int, chave primária);
    - `usuario_id` (FK `usuarios.id`, com índice);
    - `tipo` (`String(10)`);
    - `valor_centavos` (`BigInteger`, com `CheckConstraint("valor_centavos > 0")`);
    - `data` (`Date`);
    - `categoria` (`String(20)`);
    - `descricao` (`String(200)`, pode ser nula).

    As colunas guardam o texto dos enums.
  - `class LancamentoEntrada(BaseModel)`: `tipo: Tipo`, `valor_centavos: int = Field(gt=0)`, `data: date`, `categoria: Categoria`, `descricao: str | None = Field(default=None, max_length=200)`.
  - `class LancamentoSaida(LancamentoEntrada)`: acrescenta `id: int`, com `model_config = ConfigDict(from_attributes=True)`.
  - `router = APIRouter()` e `POST /lancamentos -> LancamentoSaida` (status 201), gravando com `usuario_id` do usuário atual.
- Produz (`conftest.py`):
  - fixture `lancar(cliente) -> Callable[..., dict]`: faz POST de `{"tipo": "despesa", "valor_centavos": 15000, "data": "2026-12-10", "categoria": "Moradia", "descricao": "Aluguel"}` com as mudanças passadas por parâmetro, confere `201` e devolve o JSON.

- [ ] **Passo 1: Escrever os testes que falham** (`api/test_lancamentos.py`)

```python
import pytest

ALUGUEL = {"tipo": "despesa", "valor_centavos": 15000, "data": "2026-12-10",
           "categoria": "Moradia", "descricao": "Aluguel"}

def test_criar_lancamento_devolve_201_com_os_dados(cliente, entrar_como, ana):
    entrar_como(ana)
    resposta = cliente.post("/lancamentos", json=ALUGUEL)
    assert resposta.status_code == 201
    corpo = resposta.json()
    assert isinstance(corpo.pop("id"), int)
    assert corpo == ALUGUEL

def test_descricao_e_opcional(cliente, entrar_como, ana):
    entrar_como(ana)
    sem = {k: v for k, v in ALUGUEL.items() if k != "descricao"}
    resposta = cliente.post("/lancamentos", json=sem)
    assert resposta.status_code == 201
    assert resposta.json()["descricao"] is None

def test_receita_com_salario_e_aceita(cliente, entrar_como, ana):
    entrar_como(ana)
    resposta = cliente.post("/lancamentos", json={**ALUGUEL, "tipo": "receita", "categoria": "Salário"})
    assert resposta.status_code == 201

def test_valor_grande_e_aceito(cliente, entrar_como, ana):            # Foco 4
    entrar_como(ana)
    resposta = cliente.post("/lancamentos", json={**ALUGUEL, "valor_centavos": 3_000_000_000})
    assert resposta.status_code == 201

@pytest.mark.parametrize("mudanca", [
    {"valor_centavos": 0}, {"valor_centavos": -100}, {"valor_centavos": 150.5},
    {"categoria": "Mercado"}, {"categoria": "Saude"}, {"tipo": "transferencia"},
    {"tipo": "receita", "categoria": "Moradia"}, {"tipo": "despesa", "categoria": "Salário"},
    {"descricao": "x" * 201},                                         # Foco 5
])
def test_dados_invalidos_sao_recusados(cliente, entrar_como, ana, mudanca):
    entrar_como(ana)
    assert cliente.post("/lancamentos", json={**ALUGUEL, **mudanca}).status_code == 422

def test_descricao_com_200_caracteres_passa(cliente, entrar_como, ana):  # Foco 5
    entrar_como(ana)
    resposta = cliente.post("/lancamentos", json={**ALUGUEL, "descricao": "x" * 200})
    assert resposta.status_code == 201
```

- [ ] **Passo 2: Rodar e ver falhar**

Rode `.venv/Scripts/python -m pytest test_lancamentos.py -v`.
Esperado: FAIL com `404 != 201` nos testes de criação.

- [ ] **Passo 3: Implementar `lancamentos.py`, registrar o router no `main.py` e criar a fixture `lancar`**

- [ ] **Passo 4: Rodar e ver passar**

Rode `.venv/Scripts/python -m pytest -v`.
Esperado: todos passam.

- [ ] **Passo 5: Commit**

Mensagem: `feat: criar lançamento pessoal`.

---

### Tarefa 4: Listar lançamentos do mês

**Arquivos:**
- Modificar: `api/lancamentos.py`
- Modificar: `api/test_lancamentos.py`

**Interfaces:**
- Usa: o que foi produzido na Tarefa 3, mais a fixture `lancar`.
- Produz (`lancamentos.py`):
  - `MesParam = Annotated[str | None, Query(pattern=r"^\d{4}-(0[1-9]|1[0-2])$", description="AAAA-MM")]`.
  - `resolver_mes(mes: str | None) -> str`: devolve o mês recebido ou, sem mês, `date.today().strftime("%Y-%m")`.
  - `intervalo_do_mes(mes: str) -> tuple[date, date]`: devolve o primeiro dia do mês e o primeiro dia do mês seguinte (intervalo semiaberto).
  - `GET /lancamentos?mes= -> list[LancamentoSaida]`: só os do usuário atual, no intervalo, ordenados por `data` desc e depois `id` desc.

- [ ] **Passo 1: Escrever os testes que falham** (acrescentar em `api/test_lancamentos.py`, com `from datetime import date` e `from lancamentos import intervalo_do_mes` no topo)

```python
def test_intervalo_do_mes_vira_o_ano():
    assert intervalo_do_mes("2026-12") == (date(2026, 12, 1), date(2027, 1, 1))
    assert intervalo_do_mes("2026-02") == (date(2026, 2, 1), date(2026, 3, 1))

def test_listar_traz_so_o_mes_pedido_do_mais_novo_ao_mais_antigo(cliente, entrar_como, ana, lancar):  # Foco 1
    entrar_como(ana)
    for dia in ["2026-11-30", "2026-12-01", "2026-12-31", "2027-01-01"]:
        lancar(data=dia)
    dezembro = cliente.get("/lancamentos", params={"mes": "2026-12"}).json()
    assert [l["data"] for l in dezembro] == ["2026-12-31", "2026-12-01"]
    janeiro = cliente.get("/lancamentos", params={"mes": "2027-01"}).json()
    assert [l["data"] for l in janeiro] == ["2027-01-01"]

def test_listar_sem_mes_usa_o_mes_corrente(cliente, entrar_como, ana, lancar):
    entrar_como(ana)
    lancar(data=date.today().isoformat())
    assert len(cliente.get("/lancamentos").json()) == 1

@pytest.mark.parametrize("mes", ["2026-13", "12/2026", "2026-1", "abc"])  # Foco 2
def test_mes_mal_formatado_e_recusado(cliente, entrar_como, ana, mes):
    entrar_como(ana)
    assert cliente.get("/lancamentos", params={"mes": mes}).status_code == 422

def test_bruno_nao_ve_lancamento_da_ana(cliente, entrar_como, ana, bruno, lancar):
    entrar_como(ana)
    lancar()
    entrar_como(bruno)
    assert cliente.get("/lancamentos", params={"mes": "2026-12"}).json() == []
```

- [ ] **Passo 2: Rodar e ver falhar**

Rode `.venv/Scripts/python -m pytest test_lancamentos.py -v`.
Esperado: FAIL com `ImportError` de `intervalo_do_mes` e `405` no GET.

- [ ] **Passo 3: Implementar `MesParam`, `resolver_mes`, `intervalo_do_mes` e o `GET /lancamentos`**

- [ ] **Passo 4: Rodar e ver passar**

Rode `.venv/Scripts/python -m pytest -v`.
Esperado: todos passam.

- [ ] **Passo 5: Commit**

Mensagem: `feat: listar lançamentos pessoais do mês`.

---

### Tarefa 5: Editar e apagar (só o autor)

**Arquivos:**
- Modificar: `api/lancamentos.py`
- Modificar: `api/test_lancamentos.py`

**Interfaces:**
- Usa: o que foi produzido nas Tarefas 3 e 4.
- Produz (`lancamentos.py`):
  - `buscar_do_usuario(sessao: Session, lancamento_id: int, usuario: Usuario) -> Lancamento`: levanta `HTTPException(404, "Lançamento não encontrado")` se o lançamento não existir ou for de outro usuário.
  - `PUT /lancamentos/{lancamento_id} -> LancamentoSaida` (corpo: `LancamentoEntrada`, troca todos os campos).
  - `DELETE /lancamentos/{lancamento_id}`: status 204, sem corpo.

- [ ] **Passo 1: Escrever os testes que falham** (acrescentar em `api/test_lancamentos.py`)

```python
NAO_ENCONTRADO = {"detail": "Lançamento não encontrado"}

def test_autor_edita_o_proprio_lancamento(cliente, entrar_como, ana, lancar):
    entrar_como(ana)
    criado = lancar()
    novo = {**ALUGUEL, "valor_centavos": 16000, "categoria": "Reforma"}
    resposta = cliente.put(f"/lancamentos/{criado['id']}", json=novo)
    assert resposta.status_code == 200
    assert resposta.json() == {**novo, "id": criado["id"]}
    assert cliente.get("/lancamentos", params={"mes": "2026-12"}).json() == [{**novo, "id": criado["id"]}]

def test_editar_valida_como_criar(cliente, entrar_como, ana, lancar):
    entrar_como(ana)
    criado = lancar()
    assert cliente.put(f"/lancamentos/{criado['id']}", json={**ALUGUEL, "valor_centavos": 0}).status_code == 422

def test_autor_apaga_o_proprio_lancamento(cliente, entrar_como, ana, lancar):
    entrar_como(ana)
    criado = lancar()
    resposta = cliente.delete(f"/lancamentos/{criado['id']}")
    assert resposta.status_code == 204
    assert cliente.get("/lancamentos", params={"mes": "2026-12"}).json() == []

def test_bruno_nao_edita_nem_apaga_lancamento_da_ana(cliente, entrar_como, ana, bruno, lancar):
    entrar_como(ana)
    criado = lancar()
    entrar_como(bruno)
    editar = cliente.put(f"/lancamentos/{criado['id']}", json={**ALUGUEL, "valor_centavos": 1})
    apagar = cliente.delete(f"/lancamentos/{criado['id']}")
    assert (editar.status_code, editar.json()) == (404, NAO_ENCONTRADO)
    assert (apagar.status_code, apagar.json()) == (404, NAO_ENCONTRADO)
    entrar_como(ana)
    assert cliente.get("/lancamentos", params={"mes": "2026-12"}).json() == [criado]

def test_lancamento_inexistente_da_404(cliente, entrar_como, ana):
    entrar_como(ana)
    assert cliente.put("/lancamentos/999999", json=ALUGUEL).json() == NAO_ENCONTRADO
    assert cliente.delete("/lancamentos/999999").status_code == 404
```

- [ ] **Passo 2: Rodar e ver falhar**

Rode `.venv/Scripts/python -m pytest test_lancamentos.py -v`.
Esperado: FAIL com `405 Method Not Allowed` no PUT e no DELETE.

- [ ] **Passo 3: Implementar `buscar_do_usuario`, o `PUT` e o `DELETE`**

- [ ] **Passo 4: Rodar e ver passar**

Rode `.venv/Scripts/python -m pytest -v`.
Esperado: todos passam.

- [ ] **Passo 5: Commit**

Mensagem: `feat: editar e apagar lançamento, só pelo autor`.

---

### Tarefa 6: Saldo do mês

**Arquivos:**
- Modificar: `api/lancamentos.py`
- Criar: `api/test_saldo.py`

**Interfaces:**
- Usa: `MesParam`, `resolver_mes` e `intervalo_do_mes` (Tarefa 4), mais a fixture `lancar`.
- Produz (`lancamentos.py`):
  - `class SaldoDoMes(BaseModel)`: `mes: str`, `receitas_centavos: int`, `despesas_centavos: int`, `saldo_centavos: int`.
  - `GET /saldo?mes= -> SaldoDoMes`: só os lançamentos do usuário atual no mês; soma vazia vale `0`.

- [ ] **Passo 1: Escrever os testes que falham** (`api/test_saldo.py`)

```python
from datetime import date

def test_saldo_do_mes(cliente, entrar_como, ana, lancar):
    entrar_como(ana)
    lancar(tipo="receita", valor_centavos=500000, categoria="Salário", data="2026-12-05")
    lancar(tipo="despesa", valor_centavos=150000, categoria="Moradia", data="2026-12-10")
    lancar(tipo="despesa", valor_centavos=20000, categoria="Lazer", data="2026-12-31")
    lancar(tipo="despesa", valor_centavos=99999, categoria="Lazer", data="2027-01-01")
    assert cliente.get("/saldo", params={"mes": "2026-12"}).json() == {
        "mes": "2026-12", "receitas_centavos": 500000,
        "despesas_centavos": 170000, "saldo_centavos": 330000}

def test_saldo_pode_ser_negativo(cliente, entrar_como, ana, lancar):
    entrar_como(ana)
    lancar(tipo="receita", valor_centavos=1000, categoria="Salário")
    lancar(tipo="despesa", valor_centavos=3000)
    assert cliente.get("/saldo", params={"mes": "2026-12"}).json()["saldo_centavos"] == -2000

def test_saldo_de_mes_vazio_e_zero(cliente, entrar_como, ana):           # Foco 3
    entrar_como(ana)
    assert cliente.get("/saldo", params={"mes": "2026-12"}).json() == {
        "mes": "2026-12", "receitas_centavos": 0, "despesas_centavos": 0, "saldo_centavos": 0}

def test_saldo_nao_conta_lancamentos_de_outra_pessoa(cliente, entrar_como, ana, bruno, lancar):
    entrar_como(bruno)
    lancar(tipo="receita", valor_centavos=800000, categoria="Salário")
    entrar_como(ana)
    assert cliente.get("/saldo", params={"mes": "2026-12"}).json()["saldo_centavos"] == 0

def test_saldo_sem_mes_usa_o_mes_corrente(cliente, entrar_como, ana):
    entrar_como(ana)
    assert cliente.get("/saldo").json()["mes"] == date.today().strftime("%Y-%m")

def test_saldo_com_mes_mal_formatado_e_recusado(cliente, entrar_como, ana):  # Foco 2
    entrar_como(ana)
    assert cliente.get("/saldo", params={"mes": "2026-13"}).status_code == 422
```

- [ ] **Passo 2: Rodar e ver falhar**

Rode `.venv/Scripts/python -m pytest test_saldo.py -v`.
Esperado: FAIL com `404` em `/saldo`.

- [ ] **Passo 3: Implementar `SaldoDoMes` e o `GET /saldo`**

- [ ] **Passo 4: Rodar e ver passar**

Rode `.venv/Scripts/python -m pytest -v`.
Esperado: todos passam.

- [ ] **Passo 5: Commit**

Mensagem: `feat: saldo do mês na área pessoal`.

---

### Tarefa 7: Migrações, instruções de uso e teste pelo navegador

**Arquivos:**
- Criar: `api/alembic.ini` e `api/migracoes/` (via `alembic init`)
- Criar: `api/migracoes/versions/<gerado>_usuarios_e_lancamentos.py`
- Modificar: `README.md`

**Interfaces:**
- Usa: `URL_DO_BANCO` e `Base` (Tarefa 1); os modelos `Usuario` (Tarefa 2) e `Lancamento` (Tarefa 3).

- [ ] **Passo 1: Iniciar o Alembic**

Rode `.venv/Scripts/python -m alembic init migracoes`. Depois, no `migracoes/env.py`:
- faça `config.set_main_option("sqlalchemy.url", URL_DO_BANCO)`;
- importe `usuarios` e `lancamentos`, para registrar os modelos;
- defina `target_metadata = Base.metadata`.

Confira se o `alembic.ini` tem `prepend_sys_path = .`.

- [ ] **Passo 2: Gerar a primeira migração e aplicar no banco de desenvolvimento**

Rode `.venv/Scripts/python -m alembic revision --autogenerate -m "usuarios e lancamentos"` e depois `.venv/Scripts/python -m alembic upgrade head`.
Revise o arquivo gerado: precisa criar `usuarios` e `lancamentos` com a FK, o índice em `usuario_id` e o `CHECK valor_centavos > 0`.
Confira com `docker compose exec db psql -U postgres -d controle_financeiro -c "\dt"`. Esperado: `usuarios`, `lancamentos` e `alembic_version`.

- [ ] **Passo 3: Testar pelo navegador**

Rode `.venv/Scripts/python -m fastapi dev main.py` e abra `http://127.0.0.1:8000/docs`.
- Esperado: `POST /lancamentos` com o exemplo do aluguel devolve 201.
- `GET /lancamentos?mes=2026-12` mostra o lançamento.
- `GET /saldo?mes=2026-12` mostra `saldo_centavos: -15000`.

- [ ] **Passo 4: Escrever a seção "Como rodar" no `README.md`**

Quatro passos curtos:
1. Abrir o Docker Desktop e rodar `docker compose up -d db`.
2. Em `api/`, rodar `.venv/Scripts/python -m alembic upgrade head`.
3. Rodar `.venv/Scripts/python -m fastapi dev main.py` e abrir `/docs`.
4. Para os testes, rodar `.venv/Scripts/python -m pytest` (precisa do banco ligado).

Inclua uma linha avisando que os valores andam em centavos (R$ 150,00 = `15000`).

- [ ] **Passo 5: Rodar a suíte inteira**

Rode `.venv/Scripts/python -m pytest -v`.
Esperado: todos passam.

- [ ] **Passo 6: Commit**

Mensagem: `chore: migrações com Alembic e instruções de uso`.
