import datetime
from enum import StrEnum
from typing import Annotated, Self

from fastapi import APIRouter, Query
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import BigInteger, CheckConstraint, ForeignKey, String, select
from sqlalchemy.orm import Mapped, mapped_column

from banco import Base, Sessao
from usuarios import UsuarioAtual

# O maior número que cabe na coluna valor_centavos
MAIOR_VALOR = 2**63 - 1


class Tipo(StrEnum):
    RECEITA = "receita"
    DESPESA = "despesa"


class Categoria(StrEnum):
    # Receita
    SALARIO = "Salário"
    VALE_ALIMENTACAO = "Vale alimentação"
    DECIMO_TERCEIRO = "Décimo Terceiro"
    BONIFICACAO = "Bonificação"
    OUTROS = "Outros"
    # Despesa
    MORADIA = "Moradia"
    REFORMA = "Reforma"
    TRANSPORTE = "Transporte"
    GASOLINA = "Gasolina"
    MANUTENCAO_MOTO = "Manutenção da Moto"
    MANUTENCAO_CARRO = "Manutenção do Carro"
    INTERNET = "Internet"
    AGUA = "Água"
    LUZ = "Luz"
    COMIDA = "Comida"
    SAUDE = "Saúde"
    LAZER = "Lazer"


# Quais categorias valem para cada tipo
CATEGORIAS_POR_TIPO = {
    Tipo.RECEITA: [
        Categoria.SALARIO,
        Categoria.VALE_ALIMENTACAO,
        Categoria.DECIMO_TERCEIRO,
        Categoria.BONIFICACAO,
        Categoria.OUTROS,
    ],
    Tipo.DESPESA: [
        Categoria.MORADIA,
        Categoria.REFORMA,
        Categoria.TRANSPORTE,
        Categoria.GASOLINA,
        Categoria.MANUTENCAO_MOTO,
        Categoria.MANUTENCAO_CARRO,
        Categoria.INTERNET,
        Categoria.AGUA,
        Categoria.LUZ,
        Categoria.COMIDA,
        Categoria.SAUDE,
        Categoria.LAZER,
    ],
}


class Lancamento(Base):
    __tablename__ = "lancamentos"
    # O próprio banco recusa valor zero ou negativo
    __table_args__ = (CheckConstraint("valor_centavos > 0", name="valor_positivo"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    # Quem lançou: aponta para um id da tabela usuarios
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"), index=True)
    tipo: Mapped[str] = mapped_column(String(10))
    # Em centavos, sem vírgula: R$ 150,00 = 15000
    valor_centavos: Mapped[int] = mapped_column(BigInteger)
    data: Mapped[datetime.date]
    categoria: Mapped[str] = mapped_column(String(20))
    # "| None" quer dizer que pode ficar vazia
    descricao: Mapped[str | None] = mapped_column(String(200))


# O que a API recebe. O que não encaixar aqui é recusado com erro 422
class LancamentoEntrada(BaseModel):
    tipo: Tipo
    valor_centavos: int = Field(gt=0, le=MAIOR_VALOR)
    data: datetime.date
    categoria: Categoria
    descricao: str | None = Field(default=None, max_length=200)

    # Roda depois que cada campo, sozinho, já foi conferido
    @model_validator(mode="after")
    def categoria_combina_com_o_tipo(self) -> Self:
        if self.categoria not in CATEGORIAS_POR_TIPO[self.tipo]:
            raise ValueError(f"A categoria {self.categoria} não vale para {self.tipo}")
        return self


# O que a API devolve
class LancamentoSaida(BaseModel):
    # Permite montar esta resposta a partir de uma linha da tabela
    model_config = ConfigDict(from_attributes=True)

    id: int
    tipo: Tipo
    valor_centavos: int
    data: datetime.date
    categoria: Categoria
    descricao: str | None


# Mês no formato AAAA-MM, de 1000 a 2999. Fora disso, erro 422
MesParam = Annotated[
    str | None,
    Query(pattern=r"^[12][0-9]{3}-(0[1-9]|1[0-2])$", description="AAAA-MM"),
]


# Sem mês informado, vale o mês de hoje
def resolver_mes(mes: str | None) -> str:
    return mes or datetime.date.today().strftime("%Y-%m")


# "2026-12" vira (01/12/2026, 01/01/2027): do primeiro dia até antes do segundo
def intervalo_do_mes(mes: str) -> tuple[datetime.date, datetime.date]:
    inicio = datetime.date.fromisoformat(f"{mes}-01")
    if inicio.month == 12:
        return inicio, datetime.date(inicio.year + 1, 1, 1)
    return inicio, datetime.date(inicio.year, inicio.month + 1, 1)


router = APIRouter()


@router.post("/lancamentos", status_code=201, response_model=LancamentoSaida)
def criar_lancamento(
    entrada: LancamentoEntrada, sessao: Sessao, usuario: UsuarioAtual
) -> Lancamento:
    lancamento = Lancamento(**entrada.model_dump(), usuario_id=usuario.id)
    sessao.add(lancamento)
    sessao.commit()
    return lancamento


@router.get("/lancamentos", response_model=list[LancamentoSaida])
def listar_lancamentos(
    sessao: Sessao, usuario: UsuarioAtual, mes: MesParam = None
) -> list[Lancamento]:
    inicio, fim = intervalo_do_mes(resolver_mes(mes))
    busca = (
        select(Lancamento)
        .where(Lancamento.usuario_id == usuario.id)
        .where(Lancamento.data >= inicio, Lancamento.data < fim)
        .order_by(Lancamento.data.desc(), Lancamento.id.desc())
    )
    return list(sessao.scalars(busca))
