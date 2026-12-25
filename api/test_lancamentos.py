import pytest

from lancamentos import CATEGORIAS_POR_TIPO, Categoria, Lancamento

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
