# Projeto pessoal Controle Financeiro

**Autor:** Eduardo Fernandes

**Data:** 18/12/2026

Projeto com o objetivo de organizar as finanças do casal através de dados imputados pelo casal.
Cada pessoa terá seu usuário pessoal e poderá criar um grupo e convidar o seu parceiro que atualmente divide as despesas e gastos.

Em resumo, a ideia é controlar receitas e despesas.

## V1

- Entrar com a conta Google ou Microsoft.
- Área pessoal: o usuário lança receitas e despesas (valor, data, categoria, descrição), e só você vê.
- Grupos: uma pessoal cria o grupo e convida outras; os membros veem e lançam no grupo.
- Saldo do mês: receitas menos despesas, na área pessoal e em cada grupo.

## Como

- Telas: Expo (React Native + TypeScript).
- Servidor: FastAPI (Python) + PostgreSQL, no Docker do seu PC; na publicação, vai para a sua VPS.
- Login: o Google ou a Microsoft confirmam quem é a pessoa, e o servidor confere essa confirmação. Não guardamos senha.
- Testes: cada rota do servidor tem teste de "quem pode ver o quê".

## Regras de negócio

- O usuário deverá logar com sua conta Google ou Microsoft;
- Será concedido automaticamente privilégios de admin do grupo
- Só o admin convida e remove pessoas do grupo.
- Cada usuário mesmo estando em um grupo poderá ter um controle de contas privado;
- Cada usuário, além do nome terá o seu id que deve ser tratado como PK;
- O convite para o grupo é feito por um link com prazo de validade, gerado pelo admin; quem abrir o link, já logado, entra no grupo;
- Só quem lançou pode editar ou apagar o lançamento, inclusive dentro do grupo;
- As categorias são fixas (por enquanto): Moradia, Reforma, Transporte, Saúde, Lazer, Salário;
- Quando uma das pessoas sair do grupo, o histórico de movimentações efetuados pelos usuários removidos deverá permanecer ainda contendo o nome.
- O nome do usuário que não está mais no grupo deve ser destacado por um tom de cor diferente;
