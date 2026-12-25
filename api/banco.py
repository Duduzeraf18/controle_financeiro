import os
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

# Na VPS o endereço vem da variável de ambiente; no PC vale o padrão
URL_DO_BANCO = os.environ.get(
    "DATABASE_URL",
    "postgresql+psycopg://postgres:postgres@localhost:5432/controle_financeiro",
)

engine = create_engine(URL_DO_BANCO)
SessionLocal = sessionmaker(bind=engine)


# Toda tabela do projeto será uma classe que herda de Base
class Base(DeclarativeBase):
    pass


# Abre uma sessão para cada requisição e fecha no fim
def obter_sessao() -> Iterator[Session]:
    with SessionLocal() as sessao:
        yield sessao


# Atalho para as rotas: basta declarar o parâmetro "sessao: Sessao"
Sessao = Annotated[Session, Depends(obter_sessao)]
