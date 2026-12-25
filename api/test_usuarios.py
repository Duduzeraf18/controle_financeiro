from sqlalchemy import func, select
from usuarios import NOME_USUARIO_DEV, Usuario, usuario_atual

def test_usuario_atual_cria_uma_vez_so(sessao):
    primeiro = usuario_atual(sessao)
    segundo = usuario_atual(sessao)


    assert primeiro.nome == NOME_USUARIO_DEV
    assert primeiro.id == segundo.id
    assert sessao.scalar(select(func.count()).select_from(Usuario)) == 1