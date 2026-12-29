from sqlalchemy import make_url

from api.config import settings
from infrastructure.database import (
    SCALINGO_DATABASE_CA,
    alembic_config,
    sync_database_url,
)

SCALINGO_URL = "postgres://user:p%40ss@db.example.com:30954/app?sslmode=prefer"


def test_off_scalingo_keeps_the_url_and_switches_to_psycopg2():
    local_url = "psql://user:pass@localhost:5432/ingestion"

    assert (
        sync_database_url(local_url, on_scalingo=False)
        == "postgresql+psycopg2://user:pass@localhost:5432/ingestion"
    )


def test_scalingo_verifies_the_server_certificate():
    url = make_url(sync_database_url(SCALINGO_URL, on_scalingo=True))

    assert url.drivername == "postgresql+psycopg2"
    assert url.query == {"sslmode": "verify-full", "sslrootcert": SCALINGO_DATABASE_CA}


def test_scalingo_keeps_credentials_host_and_database():
    url = make_url(sync_database_url(SCALINGO_URL, on_scalingo=True))

    assert (url.username, url.password, url.host, url.port, url.database) == (
        "user",
        "p@ss",
        "db.example.com",
        30954,
        "app",
    )


def test_alembic_config_keeps_the_percent_encoded_scalingo_url(monkeypatch):
    monkeypatch.setattr(settings, "scalingo_application_id", "app-id")

    url = alembic_config(SCALINGO_URL).get_main_option("sqlalchemy.url")

    assert url == sync_database_url(SCALINGO_URL, on_scalingo=True)
