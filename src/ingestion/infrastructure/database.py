import re
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, create_engine, make_url

from api.config import settings

_ALEMBIC_INI = Path(__file__).parent.parent / "alembic.ini"
SCALINGO_DATABASE_CA = "/usr/share/ca-certificates/Scalingo/scalingo-database.pem"


def sync_database_url(url: str, on_scalingo: bool) -> str:
    sync_url = re.sub(
        r"^(?:postgresql|postgres|psql)(?:\+\w+)?://", "postgresql+psycopg2://", url
    )
    if not on_scalingo:
        return sync_url
    verified = make_url(sync_url).update_query_dict(
        {"sslmode": "verify-full", "sslrootcert": SCALINGO_DATABASE_CA}
    )
    return verified.render_as_string(hide_password=False)


def _sync_url(url: str) -> str:
    return sync_database_url(url, on_scalingo=bool(settings.scalingo_application_id))


def make_engine(database_url: str) -> Engine:
    return create_engine(_sync_url(database_url))


def alembic_config(database_url: str) -> Config:
    alembic_cfg = Config(str(_ALEMBIC_INI))
    alembic_cfg.set_main_option(
        "sqlalchemy.url", _sync_url(database_url).replace("%", "%%")
    )
    return alembic_cfg


def run_migrations(database_url: str) -> None:
    command.upgrade(alembic_config(database_url), "head")
