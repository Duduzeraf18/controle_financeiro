from logging.config import fileConfig

from alembic import context

# Importar os dois arquivos registra as tabelas na Base
import lancamentos  # noqa: F401
import usuarios  # noqa: F401
from banco import URL_DO_BANCO, Base, engine

if context.config.config_file_name is not None:
    fileConfig(context.config.config_file_name)

# O Alembic compara estas classes com o que existe no banco
target_metadata = Base.metadata


# Só mostra o SQL na tela, sem mexer no banco (alembic upgrade head --sql)
def run_migrations_offline() -> None:
    context.configure(
        url=URL_DO_BANCO,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


# Conecta e aplica as mudanças
def run_migrations_online() -> None:
    with engine.connect() as conexao:
        context.configure(connection=conexao, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
