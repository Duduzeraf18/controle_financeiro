import os
from collections.abc import Callable, Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session

from banco import Base, obter_sessao
from main import app
from usuarios import Usuario, usuario_atual

URL_DO_BANCO_DE_TESTE = os.environ.get(
    "DATABASE_URL_TESTE",
    "postgresql+psycopg://postgres:postgres@localhost:5432/controle_financeiro_teste",
)


# Roda uma vez por execução do pytest: recria as tabelas do zero
@pytest.fixture(scope="session")
def engine_de_teste() -> Iterator[Engine]:
    engine = create_engine(URL_DO_BANCO_DE_TESTE)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


# Roda a cada teste: tudo que o teste gravar é desfeito no fim,
# mesmo que o código testado tenha feito commit
@pytest.fixture
def sessao(engine_de_teste: Engine) -> Iterator[Session]:
    with engine_de_teste.connect() as conexao:
        transacao = conexao.begin()
        with Session(bind=conexao, join_transaction_mode="create_savepoint") as sessao:
            yield sessao
        transacao.rollback()


def gravar_usuario(sessao: Session, nome: str) -> Usuario:
    usuario = Usuario(nome=nome)
    sessao.add(usuario)
    sessao.commit()
    return usuario


@pytest.fixture
def ana(sessao: Session) -> Usuario:
    return gravar_usuario(sessao, "Ana")


@pytest.fixture
def bruno(sessao: Session) -> Usuario:
    return gravar_usuario(sessao, "Bruno")


# Um "navegador" de mentira que chama a API usando o banco de teste
@pytest.fixture
def cliente(sessao: Session) -> Iterator[TestClient]:
    app.dependency_overrides[obter_sessao] = lambda: sessao
    yield TestClient(app)
    app.dependency_overrides.clear()


# entrar_como(ana) faz a API achar que quem está usando é a Ana
@pytest.fixture
def entrar_como(cliente: TestClient) -> Callable[[Usuario], None]:
    def entrar(usuario: Usuario) -> None:
        app.dependency_overrides[usuario_atual] = lambda: usuario

    return entrar


# lancar() cria um lançamento de exemplo; lancar(valor_centavos=500) muda só o valor
@pytest.fixture
def lancar(cliente: TestClient) -> Callable[..., dict]:
    def criar(**mudancas) -> dict:
        exemplo = {
            "tipo": "despesa",
            "valor_centavos": 15000,
            "data": "2026-12-10",
            "categoria": "Moradia",
            "descricao": "Aluguel",
        }
        resposta = cliente.post("/lancamentos", json={**exemplo, **mudancas})
        assert resposta.status_code == 201
        return resposta.json()

    return criar
