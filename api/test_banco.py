from sqlalchemy import text


def test_banco_de_teste_responde(sessao):
    assert sessao.execute(text("SELECT 1")).scalar() == 1
