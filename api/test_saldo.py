import datetime


def test_saldo_do_mes(cliente, entrar_como, ana, lancar):
    entrar_como(ana)
    lancar(tipo="receita", valor_centavos=500000, categoria="Salário", data="2026-12-05")
    lancar(tipo="despesa", valor_centavos=150000, categoria="Moradia", data="2026-12-10")
    lancar(tipo="despesa", valor_centavos=20000, categoria="Lazer", data="2026-12-31")
    # Este é de janeiro, então não entra na conta
    lancar(tipo="despesa", valor_centavos=99999, categoria="Lazer", data="2027-01-01")
    assert cliente.get("/saldo", params={"mes": "2026-12"}).json() == {
        "mes": "2026-12",
        "receitas_centavos": 500000,
        "despesas_centavos": 170000,
        "saldo_centavos": 330000,
    }


def test_saldo_pode_ser_negativo(cliente, entrar_como, ana, lancar):
    entrar_como(ana)
    lancar(tipo="receita", valor_centavos=1000, categoria="Salário")
    lancar(tipo="despesa", valor_centavos=3000)
    saldo = cliente.get("/saldo", params={"mes": "2026-12"}).json()
    assert saldo["saldo_centavos"] == -2000


def test_saldo_de_mes_vazio_e_zero(cliente, entrar_como, ana):
    entrar_como(ana)
    assert cliente.get("/saldo", params={"mes": "2026-12"}).json() == {
        "mes": "2026-12",
        "receitas_centavos": 0,
        "despesas_centavos": 0,
        "saldo_centavos": 0,
    }


def test_saldo_nao_conta_lancamentos_de_outra_pessoa(
    cliente, entrar_como, ana, bruno, lancar
):
    entrar_como(bruno)
    lancar(tipo="receita", valor_centavos=800000, categoria="Salário")
    entrar_como(ana)
    saldo = cliente.get("/saldo", params={"mes": "2026-12"}).json()
    assert saldo["receitas_centavos"] == 0


def test_saldo_sem_mes_usa_o_mes_corrente(cliente, entrar_como, ana, lancar):
    entrar_como(ana)
    hoje = datetime.date.today()
    lancar(valor_centavos=700, data=hoje.isoformat())
    saldo = cliente.get("/saldo").json()
    assert saldo["mes"] == hoje.strftime("%Y-%m")
    assert saldo["despesas_centavos"] == 700


def test_saldo_com_mes_mal_formatado_e_recusado(cliente, entrar_como, ana):
    entrar_como(ana)
    assert cliente.get("/saldo", params={"mes": "2026-13"}).status_code == 422
