# Etapa 7: criar as tabelas com o Alembic

As tabelas agora existem no banco principal, e a API pode ser usada pelo navegador. O passo a passo está no [README](../../README.md).

## O que é uma migração

É um arquivo que descreve uma mudança nas tabelas. O Alembic aplica as que faltam, em ordem, e anota no banco onde parou. Assim, o seu PC e a VPS ficam com as mesmas tabelas, sem perder os dados.

## Arquivos, em `api/`

| Arquivo | O que faz |
|---|---|
| `alembic.ini` | Configuração do Alembic. |
| `migracoes/env.py` | Diz qual é o banco e quais são as tabelas do projeto. |
| `migracoes/versions/` | As migrações. A primeira cria `usuarios` e `lancamentos`. |

## Quando você mudar uma tabela

Por exemplo, ao acrescentar uma coluna na classe `Lancamento`. Dentro de `api/`:

1. Gere a migração:

   ```
   .venv\Scripts\python -m alembic revision --autogenerate -m "o que mudou"
   ```

2. **Leia o arquivo criado** em `migracoes/versions/`. O Alembic compara as classes com o banco e pode errar: renomear uma coluna, por exemplo, ele entende como apagar uma e criar outra, e os dados se perdem.

3. Aplique:

   ```
   .venv\Scripts\python -m alembic upgrade head
   ```

Criar uma categoria nova **não** precisa de migração, porque a coluna guarda um texto qualquer de até 20 letras. Já trocar o nome de uma categoria exige corrigir os lançamentos que usam o nome antigo.
