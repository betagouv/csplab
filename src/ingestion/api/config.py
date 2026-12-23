import os
from pathlib import Path
from uuid import UUID

from pydantic import HttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict

from domain.value_objects.talentsoft_credential import TalentsoftCredential


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=None)

    sentry_dsn: HttpUrl | None = None
    sentry_profiles_sample_rate: float | None = 0.1
    sentry_traces_sample_rate: float | None = 0.1

    # JSON list of {"client_id", "client_secret", "base_url", "role"}, e.g.
    # TALENTSOFT_CREDENTIALS='[{"client_id":"...","client_secret":"...",
    # "base_url":"...","role":"front"}]'
    # "front" credentials get an active TalentsoftFrontClient registered; "back"
    # credentials are only used to verify webhook signatures.
    talentsoft_credentials: list[TalentsoftCredential] = []
    # Source ID for the DGAFP Talentsoft instance, used to guard imports that
    # must only ever run against that source (e.g. organisations import).
    talentsoft_dgafp_source_id: UUID | None = None

    gipcdg_api_key: str | None = None
    # https://emploi-territorial.fr/api
    gipcdg_collectivites_api_url: HttpUrl = HttpUrl(
        "https://emploi-territorial.fr/api/cdg/collectivites?limit=1000"
    )

    # https://api-lannuaire.service-public.fr/api/explore/v2.1/console
    dila_export_url: HttpUrl = HttpUrl(
        "https://api-lannuaire.service-public.fr/api/explore/v2.1/catalog/datasets/"
        "api-lannuaire-administration/exports/csv"
    )

    # https://recherche-entreprises.api.gouv.fr/docs/ - used to find a DILA
    # organisme's SIRET when it is missing from the DILA export.
    recherche_entreprises_api_url: HttpUrl = HttpUrl(
        "https://recherche-entreprises.api.gouv.fr/search"
    )
    recherche_entreprises_rate_limit_per_second: float = 7.0
    # Beyond this age, a cached DILA SIRET lookup is retried via the
    # Recherche Entreprises API instead of being reused as-is.
    dila_siret_lookup_max_age_days: int = 30
    # Minimum name similarity for a public candidate found by name to be
    # retained as a DILA service's SIRET.
    dila_siret_min_score: float = 0.85
    # Overrides the versioned mapping data/dila_sirets.csv.
    dila_sirets_csv_path: Path | None = None

    web_base_url: str | None = None
    web_api_key: str | None = None

    database_url: str | None = None
    redis_url: str | None = None

    healthcheck_token: str | None = None
    container_version: str | None = None
    scalingo_application_id: str | None = None

    log_level: str = "INFO"


class TestSettings(Settings):
    model_config = SettingsConfigDict(env_file=None)

    sentry_profiles_sample_rate: float | None = 0.0
    sentry_traces_sample_rate: float | None = 0.0


def get_settings() -> Settings:
    """Get settings based on environment."""
    if os.getenv("TESTING", "false").lower() == "true":
        return TestSettings()
    return Settings()


settings = get_settings()
