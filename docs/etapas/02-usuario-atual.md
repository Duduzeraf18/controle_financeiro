# Etapa 2: usuário e "quem está usando"

A API já sabe dizer quem é o usuário atual. Como ainda não há login, é sempre o mesmo usuário de mentira.

## Arquivos

| Arquivo | O que faz |
|---|---|
| `api/usuarios.py` | A tabela de usuários e a função `usuario_atual`. |
| `api/test_usuarios.py` | Prova que o usuário de mentira é criado uma vez só. |
| `api/conftest.py` | Ganhou a Ana, o Bruno e um jeito de trocar de usuário nos testes. |

## A função `usuario_atual`

```python
def usuario_atual(sessao: Sessao) -> Usuario:
    usuario = sessao.scalar(select(Usuario).where(Usuario.nome == NOME_USUARIO_DEV))
    if usuario is None:
        usuario = Usuario(nome=NOME_USUARIO_DEV)
        sessao.add(usuario)
        sessao.commit()
    return usuario
```

1. **Procura** no banco o usuário com aquele nome. Se não achar, recebe `None` (nada).
2. **Se veio `None`, cria:** `Usuario(...)` monta o objeto, `add` coloca na fila para gravar e `commit` grava de verdade.
3. **Devolve** o usuário, achado ou criado.

Na segunda chamada ele já existe, então o `if` é pulado. É isso que o teste confere.

## O atalho `UsuarioAtual`

Uma rota que precisa saber quem está usando só declara o parâmetro:

```python
def minha_rota(usuario: UsuarioAtual):
```

O FastAPI vê o `Depends(usuario_atual)`, chama a função e entrega o resultado. Quando o login chegar, só a função muda; as rotas continuam iguais.

## As peças novas do `conftest.py`

- **`ana` e `bruno`**: dois usuários gravados no banco de teste.
- **`cliente`**: um navegador de mentira, que chama a API usando o banco de teste.
- **`entrar_como`**: `entrar_como(ana)` faz a API achar que quem está usando é a Ana.

Com elas, dá para testar quem pode ver o quê:

```python
entrar_como(ana)      # a Ana cria um lançamento
entrar_como(bruno)    # o Bruno não pode ver
```
