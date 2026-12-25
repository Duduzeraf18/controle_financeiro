# Etapa 4: listar os lançamentos do mês

A API devolve os lançamentos de um mês, só os de quem está usando.

## Como se usa

- `GET /lancamentos?mes=2026-12`: os lançamentos de dezembro de 2026.
- `GET /lancamentos`: os do mês atual.

Vêm do mais novo para o mais antigo. No mesmo dia, o último lançado aparece primeiro. Mês escrito errado, como `2026-13`, recebe `422`.

`POST` e `GET` usam o mesmo endereço: `POST` envia algo para gravar, `GET` só pede para ver.

## A busca

```python
select(Lancamento)
.where(Lancamento.usuario_id == usuario.id)
.where(Lancamento.data >= inicio, Lancamento.data < fim)
.order_by(Lancamento.data.desc(), Lancamento.id.desc())
```

1. **`select`**: quero lançamentos.
2. **Primeiro `where`**: só os meus. **É esta linha que impede o Bruno de ver os da Ana.**
3. **Segundo `where`**: só os deste mês.
4. **`order_by`**: a ordem. `desc` é do maior para o menor, ou seja, do mais novo para o mais antigo.

## As funções do mês, em `api/lancamentos.py`

- **`MesParam`**: confere o formato `AAAA-MM`.
- **`resolver_mes`**: se o mês não foi informado, usa o de hoje.
- **`intervalo_do_mes`**: transforma `2026-12` em duas datas, 01/12/2026 e 01/01/2027. A busca pega da primeira até **antes** da segunda, e assim não importa se o mês tem 28, 30 ou 31 dias.

## Testes

Em `api/test_lancamentos.py`. Os principais:

- 31/12 aparece só em dezembro, e 01/01 só em janeiro.
- O Bruno não vê os lançamentos da Ana, nem ela os dele.
