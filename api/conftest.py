import os
from collections.abc import Iterator

import pytest
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session

from banco import Base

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
