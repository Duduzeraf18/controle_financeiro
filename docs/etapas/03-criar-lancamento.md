# Etapa 3: criar lançamento

A API recebe um lançamento, confere os dados e grava no banco, no nome de quem está usando.

## Arquivos

| Arquivo | O que faz |
|---|---|
| `api/lancamentos.py` | Tabela, categorias, conferência dos dados e a rota. |
| `api/main.py` | Ganhou o `include_router`, que liga a rota ao servidor. |
| `api/conftest.py` | Ganhou `lancar`, que cria um lançamento de exemplo nos testes. |
| `api/test_lancamentos.py` | Confere o que deve ser aceito e o que deve ser recusado. |

## O caminho de um lançamento

1. O app envia os dados para `POST /lancamentos`:

   ```json
   {
     "tipo": "despesa",
     "valor_centavos": 15000,
     "data": "2026-12-10",
     "categoria": "Moradia",
     "descricao": "Aluguel"
   }
   ```

2. **`LancamentoEntrada`** confere tudo. Se algo estiver errado, a API responde `422` e nada é gravado.
3. **`criar_lancamento`** (a rota) grava na tabela, usando o `id` do usuário atual.
4. **`LancamentoSaida`** define o que volta: os mesmos dados, mais o `id` do lançamento. O código `201` quer dizer "criado".

## A rota

```python
def criar_lancamento(entrada: LancamentoEntrada, sessao: Sessao, usuario: UsuarioAtual):
    lancamento = Lancamento(**entrada.model_dump(), usuario_id=usuario.id)
    sessao.add(lancamento)
    sessao.commit()
    return lancamento
```

- Os três parâmetros chegam prontos: o FastAPI lê os dados enviados, abre a sessão e descobre o usuário.
- `entrada.model_dump()` transforma os dados num dicionário, e o `**` espalha cada item como um parâmetro: `tipo=..., valor_centavos=...`.
- `add` e `commit` são os mesmos da Etapa 2.

## Regras conferidas

- O valor é em centavos, inteiro e maior que zero (R$ 150,00 = `15000`).
- A data precisa existir (30 de fevereiro é recusado).
- A descrição é opcional, com até 200 caracteres.
- A categoria precisa combinar com o tipo:
  - Receita: Salário, Vale alimentação, Décimo Terceiro, Bonificação, Outros
  - Despesa: Moradia, Reforma, Transporte, Gasolina, Manutenção da Moto, Manutenção do Carro, Internet, Água, Luz, Comida, Saúde, Lazer

Para criar uma categoria, mude dois lugares no `lancamentos.py`: a lista `Categoria` e o `CATEGORIAS_POR_TIPO`.

## Ainda não funciona no navegador

As tabelas só existem no banco de teste. No banco principal elas serão criadas na Etapa 7, com o Alembic. Até lá, quem prova que funciona são os testes.
