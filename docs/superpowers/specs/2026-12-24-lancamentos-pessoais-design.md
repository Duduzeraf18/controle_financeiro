# Lançamentos pessoais (servidor) — desenho

**Data:** 24/12/2026

## Por quê

Ter o primeiro pedaço do dia a dia funcionando (lançar receitas e despesas e ver o saldo do mês) sem esperar o login, que é o passo mais trabalhoso (credenciais no Google/Microsoft e provável necessidade de *development build* em vez do Expo Go). Quando o login chegar, só a peça "quem está usando" muda.

## Objetivos

- PostgreSQL rodando no Docker (só o banco), como em `docs/projeto.md`.
- API para o usuário criar, listar (por mês), editar e apagar os **próprios** lançamentos.
- Saldo do mês: receitas menos despesas.
- Testes de "quem pode ver o quê": um usuário não vê, não edita e não apaga o lançamento de outro.
- Testável pelo navegador em `/docs`.

## Fora do escopo (agora)

- Login Google/Microsoft, grupos, convites, telas no app.
- Campo de grupo no lançamento (entra com os grupos, por migração).

## Abordagens consideradas

1. **Login primeiro** — destrava tudo de verdade, mas é o passo mais lento e depende de configuração externa; nada visível por um bom tempo.
2. **Lançamentos primeiro, com usuário provisório** (escolhida) — entrega algo útil logo; o usuário vem de uma única peça que o login substitui depois, sem retrabalho no resto.
3. **Lançamentos + telas no mesmo passo** — mais visível, mas PR grande; preferimos PRs pequenos como os anteriores.

## Regras

- Lançamento: tipo (`receita` | `despesa`), valor, data, categoria, descrição (opcional), autor.
- Categorias fixas, separadas por tipo (decidido em 25/12/2026). Receita: Salário, Vale Alimentação, Décimo Terceiro, Bonificação, Outros. Despesa: Moradia, Reforma, Transporte, Gasolina, Manutenção da Moto, Manutenção do Carro, Internet, Água, Luz, Comida, Saúde, Lazer, Outros. Categoria do outro tipo é recusada.
- Valor guardado e trafegado em **centavos** (inteiro, maior que zero). Ex.: R$ 150,00 = `15000`.
- Só o autor edita ou apaga. Lançamento de outra pessoa responde como **não encontrado** (404): na área pessoal, os outros nem sabem que ele existe.
- Listagem e saldo são sempre do usuário atual, filtrados por mês (`AAAA-MM`; padrão: mês corrente).

## Decisões de construção (minhas, corrigíveis)

- `compose.yaml` na raiz com um serviço `db` (Postgres 18) e um volume; um segundo banco só para os testes.
- SQLAlchemy 2 + Alembic (migrações) + psycopg 3. Endereço do banco por variável de ambiente, com padrão para o ambiente local.
- Usuário provisório: a dependência "usuário atual" devolve um usuário fixo de desenvolvimento (criado se não existir). Nos testes ela é trocada para Ana ou Bruno.
- Usuário por enquanto só tem `id` (inteiro, chave primária) e `nome`.
- Rotas: `POST /lancamentos`, `GET /lancamentos?mes=`, `PUT /lancamentos/{id}`, `DELETE /lancamentos/{id}`, `GET /saldo?mes=`.
- Testes rodam contra Postgres de verdade (precisam do Docker ligado).

## Fica a critério de quem constrói

Organização dos arquivos dentro de `api/`, nomes internos, mensagens de erro de validação.
