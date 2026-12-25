from typing import Annotated

from fastapi import Depends
from sqlalchemy import String, select
from sqlalchemy.orm import Mapped, mapped_column

from banco import Base, Sessao

NOME_USUARIO_DEV = "Usuário de desenvolvimento"


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome: Mapped[str] = mapped_column(String(100))


# Provisório: devolve sempre o mesmo usuário. O login vai substituir esta função
def usuario_atual(sessao: Sessao) -> Usuario:
    usuario = sessao.scalar(select(Usuario).where(Usuario.nome == NOME_USUARIO_DEV))
    if usuario is None:
        usuario = Usuario(nome=NOME_USUARIO_DEV)
        sessao.add(usuario)
        sessao.commit()
    return usuario


# Atalho para as rotas: basta declarar o parâmetro "usuario: UsuarioAtual"
UsuarioAtual = Annotated[Usuario, Depends(usuario_atual)]
