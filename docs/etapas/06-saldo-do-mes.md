# Etapa 6: saldo do mês

`GET /saldo?mes=2026-12` responde, em centavos:

```json
{
  "mes": "2026-12",
  "receitas_centavos": 500000,
  "despesas_centavos": 170000,
  "saldo_centavos": 330000
}
```

Sem o `mes`, vale o mês atual. O saldo pode ser negativo.

## Como a conta é feita

A busca filtra por usuário e por mês, como na listagem. A novidade é que **o banco faz a soma**:

```python
select(Lancamento.tipo, func.sum(Lancamento.valor_centavos))
...
.group_by(Lancamento.tipo)
```

- **`group_by`**: separa os lançamentos em dois montes, receitas e despesas.
- **`func.sum`**: soma cada monte.

Num mês sem receitas, esse monte nem aparece. Por isso o código usa `somas.get(Tipo.RECEITA, 0)`: "pegue a soma das receitas ou, se não houver, use 0".

Os testes estão em `api/test_saldo.py`.
