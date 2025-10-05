import os
import sys
from logging.config import fileConfig

from sqlalchemy import engine_from_config, pool
from alembic import context
from app.models import User, Report

# Add project root (one level up from alembic/) to sys.path
project_root = os.path.realpath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Interpret the config file for Python logging.
config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# --- Load DATABASE_URL from environment (optional .env) ---
# (install python-dotenv if you want to load a .env file)
try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(project_root, ".env"))
except Exception:
    # dotenv is optional; safe to ignore if not installed
    pass

database_url = os.environ.get("DATABASE_URL")
if database_url:
    # override sqlalchemy.url from env
    config.set_main_option("sqlalchemy.url", database_url)

# --- Import your app's Base and all modules that define models ----
# IMPORTANT: import every module that defines SQLAlchemy models so Base.metadata
# gets populated before we set target_metadata.
from app.database import Base    # <- adjust if your Base lives elsewhere

# import model modules (adjust paths to match your project)
# e.g., if you have app/models.py:
try:
    import app.models
except Exception:
    pass

# if you have modular models, import them explicitly:
# import app.users.models
# import app.reports.models
# import app.other_module.models

# Now set target metadata for Alembic autogenerate
target_metadata = Base.metadata


# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
