# Etapa 5: editar e apagar

Só quem lançou pode editar ou apagar.

## Como se usa

- `PUT /lancamentos/7`: troca **todos** os dados do lançamento 7 pelos enviados.
- `DELETE /lancamentos/7`: apaga o lançamento 7. Responde `204`, que quer dizer "feito, sem nada para mostrar".

Editar passa pela mesma conferência de criar: valor zero ou categoria errada recebem `422`.

## A função que protege: `buscar_do_usuario`

As duas rotas começam por ela, em `api/lancamentos.py`:

```python
if lancamento is None or lancamento.usuario_id != usuario.id:
    raise HTTPException(status_code=404, detail="Lançamento não encontrado")
```

Se o lançamento não existe **ou** é de outra pessoa, ela para tudo e responde `404`. O `raise` interrompe a rota, então nada é alterado.

A resposta é igual nos dois casos de propósito. Se fosse "você não tem permissão", o Bruno descobriria que aquele lançamento existe.

## Editar e apagar

- **Editar:** o `for` passa por cada campo recebido, e o `setattr` troca o valor antigo pelo novo. Depois, `commit`.
- **Apagar:** `sessao.delete(lancamento)` e `commit`.
