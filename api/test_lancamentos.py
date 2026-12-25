import datetime

import pytest

from lancamentos import (
    CATEGORIAS_POR_TIPO,
    Categoria,
    Lancamento,
    intervalo_do_mes,
)

ALUGUEL = {
    "tipo": "despesa",
    "valor_centavos": 15000,
    "data": "2026-12-10",
    "categoria": "Moradia",
    "descricao": "Aluguel",
}


def test_criar_lancamento_devolve_201_com_os_dados(cliente, entrar_como, ana):
    entrar_como(ana)
    resposta = cliente.post("/lancamentos", json=ALUGUEL)
    assert resposta.status_code == 201
    corpo = resposta.json()
    assert isinstance(corpo.pop("id"), int)
    assert corpo == ALUGUEL


def test_lancamento_fica_no_nome_de_quem_lancou(cliente, entrar_como, ana, bruno, sessao):
    entrar_como(bruno)
    id_criado = cliente.post("/lancamentos", json=ALUGUEL).json()["id"]
    assert sessao.get(Lancamento, id_criado).usuario_id == bruno.id


def test_descricao_e_opcional(cliente, entrar_como, ana):
    entrar_como(ana)
    sem_descricao = {k: v for k, v in ALUGUEL.items() if k != "descricao"}
    resposta = cliente.post("/lancamentos", json=sem_descricao)
    assert resposta.status_code == 201
    assert resposta.json()["descricao"] is None


# Cada linha da lista vira um teste separado
@pytest.mark.parametrize(
    "mudanca",
    [
        {"tipo": "receita", "categoria": "Salário"},
        {"categoria": "Saúde"},
        {"tipo": "receita", "categoria": "Outros"},
        {"tipo": "despesa", "categoria": "Outros"},
        {"valor_centavos": 3_000_000_000},
        {"descricao": "x" * 200},
    ],
)
def test_dados_validos_sao_aceitos(cliente, entrar_como, ana, mudanca):
    entrar_como(ana)
    assert cliente.post("/lancamentos", json={**ALUGUEL, **mudanca}).status_code == 201


@pytest.mark.parametrize(
    "mudanca",
    [
        {"valor_centavos": 0},
        {"valor_centavos": -100},
        {"valor_centavos": 150.5},
        {"valor_centavos": 10**19},
        {"tipo": "transferencia"},
        {"categoria": "Mercado"},
        {"categoria": "Saude"},
        {"tipo": "receita", "categoria": "Moradia"},
        {"tipo": "despesa", "categoria": "Salário"},
        {"data": "2026-02-30"},
        {"descricao": "x" * 201},
    ],
)
def test_dados_invalidos_sao_recusados(cliente, entrar_como, ana, mudanca):
    entrar_como(ana)
    assert cliente.post("/lancamentos", json={**ALUGUEL, **mudanca}).status_code == 422


# Avisa se alguém criar uma categoria e esquecer de ligá-la a um tipo
@pytest.mark.parametrize("categoria", list(Categoria))
def test_toda_categoria_pode_ser_lancada(cliente, entrar_como, ana, categoria):
    entrar_como(ana)
    tipos = [tipo for tipo, lista in CATEGORIAS_POR_TIPO.items() if categoria in lista]
    assert tipos, f"{categoria} não está em CATEGORIAS_POR_TIPO"
    for tipo in tipos:
        dados = {**ALUGUEL, "tipo": tipo, "categoria": categoria}
        assert cliente.post("/lancamentos", json=dados).status_code == 201


def test_intervalo_do_mes_vira_o_ano():
    dezembro = (datetime.date(2026, 12, 1), datetime.date(2027, 1, 1))
    fevereiro = (datetime.date(2026, 2, 1), datetime.date(2026, 3, 1))
    assert intervalo_do_mes("2026-12") == dezembro
    assert intervalo_do_mes("2026-02") == fevereiro


def test_listar_traz_so_o_mes_pedido_do_mais_novo_ao_mais_antigo(
    cliente, entrar_como, ana, lancar
):
    entrar_como(ana)
    for dia in ["2026-11-30", "2026-12-01", "2026-12-31", "2027-01-01"]:
        lancar(data=dia)
    dezembro = cliente.get("/lancamentos", params={"mes": "2026-12"}).json()
    assert [item["data"] for item in dezembro] == ["2026-12-31", "2026-12-01"]
    janeiro = cliente.get("/lancamentos", params={"mes": "2027-01"}).json()
    assert [item["data"] for item in janeiro] == ["2027-01-01"]


def test_no_mesmo_dia_o_ultimo_lancado_vem_primeiro(cliente, entrar_como, ana, lancar):
    entrar_como(ana)
    primeiro = lancar()
    segundo = lancar()
    lista = cliente.get("/lancamentos", params={"mes": "2026-12"}).json()
    assert lista == [segundo, primeiro]


def test_listar_sem_mes_usa_o_mes_corrente(cliente, entrar_como, ana, lancar):
    entrar_como(ana)
    hoje = datetime.date.today()
    de_hoje = lancar(data=hoje.isoformat())
    lancar(data="2020-01-15")
    assert cliente.get("/lancamentos").json() == [de_hoje]


@pytest.mark.parametrize("mes", ["2026-13", "2026-00", "12/2026", "2026-1", "abc", "", "0000-01", "9999-12"])
def test_mes_mal_formatado_e_recusado(cliente, entrar_como, ana, mes):
    entrar_como(ana)
    assert cliente.get("/lancamentos", params={"mes": mes}).status_code == 422


def test_bruno_nao_ve_lancamento_da_ana(cliente, entrar_como, ana, bruno, lancar):
    entrar_como(ana)
    da_ana = lancar()
    entrar_como(bruno)
    do_bruno = lancar()
    assert cliente.get("/lancamentos", params={"mes": "2026-12"}).json() == [do_bruno]
    entrar_como(ana)
    assert cliente.get("/lancamentos", params={"mes": "2026-12"}).json() == [da_ana]


NAO_ENCONTRADO = {"detail": "Lançamento não encontrado"}


def test_autor_edita_o_proprio_lancamento(cliente, entrar_como, ana, lancar):
    entrar_como(ana)
    criado = lancar()
    novo = {
        "tipo": "receita",
        "valor_centavos": 16000,
        "data": "2026-12-11",
        "categoria": "Salário",
        "descricao": None,
    }
    resposta = cliente.put(f"/lancamentos/{criado['id']}", json=novo)
    assert resposta.status_code == 200
    assert resposta.json() == {**novo, "id": criado["id"]}
    lista = cliente.get("/lancamentos", params={"mes": "2026-12"}).json()
    assert lista == [{**novo, "id": criado["id"]}]


@pytest.mark.parametrize("mudanca", [{"valor_centavos": 0}, {"categoria": "Salário"}])
def test_editar_confere_os_dados_como_criar(cliente, entrar_como, ana, lancar, mudanca):
    entrar_como(ana)
    criado = lancar()
    resposta = cliente.put(f"/lancamentos/{criado['id']}", json={**ALUGUEL, **mudanca})
    assert resposta.status_code == 422
    assert cliente.get("/lancamentos", params={"mes": "2026-12"}).json() == [criado]


def test_autor_apaga_so_o_lancamento_pedido(cliente, entrar_como, ana, lancar):
    entrar_como(ana)
    fica = lancar()
    sai = lancar()
    resposta = cliente.delete(f"/lancamentos/{sai['id']}")
    assert resposta.status_code == 204
    assert resposta.content == b""
    assert cliente.get("/lancamentos", params={"mes": "2026-12"}).json() == [fica]


def test_bruno_nao_edita_nem_apaga_lancamento_da_ana(
    cliente, entrar_como, ana, bruno, lancar
):
    entrar_como(ana)
    da_ana = lancar()
    entrar_como(bruno)
    editar = cliente.put(
        f"/lancamentos/{da_ana['id']}", json={**ALUGUEL, "valor_centavos": 1}
    )
    apagar = cliente.delete(f"/lancamentos/{da_ana['id']}")
    assert (editar.status_code, editar.json()) == (404, NAO_ENCONTRADO)
    assert (apagar.status_code, apagar.json()) == (404, NAO_ENCONTRADO)
    entrar_como(ana)
    assert cliente.get("/lancamentos", params={"mes": "2026-12"}).json() == [da_ana]


# O segundo número é grande demais para a coluna id
@pytest.mark.parametrize("id_inexistente", [999999, 10**12])
def test_lancamento_inexistente_da_404(cliente, entrar_como, ana, id_inexistente):
    entrar_como(ana)
    editar = cliente.put(f"/lancamentos/{id_inexistente}", json=ALUGUEL)
    apagar = cliente.delete(f"/lancamentos/{id_inexistente}")
    assert (editar.status_code, editar.json()) == (404, NAO_ENCONTRADO)
    assert (apagar.status_code, apagar.json()) == (404, NAO_ENCONTRADO)
