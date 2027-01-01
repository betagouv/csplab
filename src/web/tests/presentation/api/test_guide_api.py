import pytest
import yaml
from django.conf import settings

_HTTP_METHODS = {"get", "post", "put", "patch", "delete"}


def _operations() -> list[tuple[str, str, dict]]:
    schema = yaml.safe_load((settings.STATIC_DIR / "api" / "schema.yaml").read_text())
    return [
        (method.upper(), path, operation)
        for path, operations in schema["paths"].items()
        for method, operation in operations.items()
        if method in _HTTP_METHODS
    ]


def _guide() -> str:
    return (settings.STATIC_DIR / "api" / "guide_api.md").read_text()


@pytest.mark.parametrize(
    "route", [f"{method} {path}" for method, path, _ in _operations()]
)
def test_guide_mentions_every_partner_route(route):
    assert f"`{route}`" in _guide()


@pytest.mark.parametrize(
    "mention",
    [
        "clé d'API",
        "Api-Key",
        "ApiKey",
        "PUT /api/v1/organismes",
        "/api/v1/concours/upload",
        "/api/v1/organismes/creer_modifier",
        "/api/v1/sources",
        "/api/v1/talentsoft_organisme",
    ],
)
def test_docs_never_mention_internal_access(mention):
    api_docs = settings.STATIC_DIR / "api"

    mentioned_in = [
        path.name for path in api_docs.rglob("*.md") if mention in path.read_text()
    ]

    assert mentioned_in == []
