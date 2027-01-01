from pathlib import Path
from unittest.mock import patch

import pytest
import yaml
from rest_framework.authentication import SessionAuthentication
from rest_framework.throttling import ScopedRateThrottle, SimpleRateThrottle
from rest_framework.views import APIView

from presentation.api.authentication import UnauthenticatedMixin
from presentation.api.openapi_schema import format_rate, rate_limits_markdown
from presentation.api.token_views import TokenRefreshView
from presentation.api.views import ChangelogJsonView
from presentation.ingestion.views.offers import OffersListView
from presentation.ingestion.views.organismes import OrganismesUpsertView

_RATES = {
    "anon": "5/minute",
    "documentation": "60/minute",
    "user": "120/minute",
    "api_key": "70000/hour",
    "api_key_daily": "100000/day",
    "auth_rejection": "10/minute",
}


def _table(*rows: str) -> str:
    lines = [
        "**Limites d'appels**",
        "",
        "| Appel | Limite | Décompte |",
        "|---|---|---|",
        *rows,
    ]
    return "\n".join(lines)


class TestFormatRate:
    @pytest.mark.parametrize(
        "rate, expected",
        [
            ("5/minute", "5 appels par minute"),
            ("1/second", "1 appel par seconde"),
            ("70000/hour", "70 000 appels par heure"),
            ("100000/day", "100 000 appels par jour"),
        ],
    )
    def test_formats_drf_rate_in_french(self, rate, expected):
        assert format_rate(rate) == expected


@patch.object(SimpleRateThrottle, "THROTTLE_RATES", _RATES)
class TestRateLimitsMarkdown:
    def test_jwt_and_api_key_view_only_documents_jwt(self):
        assert rate_limits_markdown(OffersListView()) == _table(
            "| Avec un jeton JWT | 120 appels par minute | par utilisateur |",
            "| Authentification refusée | 10 appels par minute | par adresse IP |",
        )

    def test_rejects_api_key_only_view(self):
        with pytest.raises(ValueError, match="exclude=True"):
            rate_limits_markdown(OrganismesUpsertView())

    def test_documentation_view(self):
        assert rate_limits_markdown(ChangelogJsonView()) == _table(
            "| Sans authentification | 60 appels par minute | par adresse IP |",
        )

    def test_unauthenticated_view_rejecting_authentication(self):
        assert rate_limits_markdown(TokenRefreshView()) == _table(
            "| Sans authentification | 5 appels par minute | par adresse IP |",
            "| Authentification refusée | 10 appels par minute | par adresse IP |",
        )

    def test_omits_disabled_rate(self):
        rates = {**_RATES, "auth_rejection": None}

        with patch.object(SimpleRateThrottle, "THROTTLE_RATES", rates):
            markdown = rate_limits_markdown(OffersListView())

        assert "Authentification refusée" not in markdown

    def test_rejects_undocumented_throttle(self):
        class View(UnauthenticatedMixin, APIView):
            throttle_classes = [ScopedRateThrottle]

        with pytest.raises(ValueError, match="ScopedRateThrottle"):
            rate_limits_markdown(View())

    def test_rejects_undocumented_authentication(self):
        class View(APIView):
            authentication_classes = [SessionAuthentication]

        with pytest.raises(ValueError, match="SessionAuthentication"):
            rate_limits_markdown(View())


def _public_schema():
    return yaml.safe_load(
        Path("presentation/static/api/schema.yaml").read_text(encoding="utf-8")
    )


_TOKEN_OR_DETAIL = {
    "anyOf": [
        {"$ref": "#/components/schemas/TokenError"},
        {"$ref": "#/components/schemas/DetailError"},
    ]
}
_MISSING = "Erreur-AuthentificationAbsente"
_JWT = ["Erreur-JetonJWTInvalide", "Erreur-IPInterditeAvecJWT"]


@pytest.mark.parametrize(
    "method, path, schema, examples",
    [
        ("get", "/api/v1/organismes", _TOKEN_OR_DETAIL, [_MISSING, *_JWT]),
        ("get", "/api/v1/offres", _TOKEN_OR_DETAIL, [_MISSING, *_JWT]),
    ],
)
def test_401_follows_authentication_modes(method, path, schema, examples):
    public_schema = _public_schema()
    operation = public_schema["paths"][path][method]
    content = _unauthorized(public_schema, operation)["content"]

    assert content["application/json"]["schema"] == schema
    assert list(content["application/json"]["examples"]) == examples


def test_unauthenticated_operation_has_no_401():
    assert "401" not in _public_schema()["paths"]["/api/guide.md"]["get"]["responses"]


def _unauthorized(public_schema, operation):
    response = operation["responses"].get("401", {})
    if "$ref" in response:
        name = response["$ref"].rsplit("/", 1)[-1]
        return public_schema["components"]["responses"][name]
    return response


def test_every_authenticated_public_operation_documents_its_401():
    public_schema = _public_schema()
    undocumented = [
        f"{method.upper()} {path}"
        for path, operations in public_schema["paths"].items()
        for method, operation in operations.items()
        if any(operation.get("security", []))
        and not _unauthorized(public_schema, operation)
        .get("content", {})
        .get("application/json", {})
        .get("examples")
    ]

    assert undocumented == []


def test_every_public_operation_documents_its_rate_limits():
    schema = _public_schema()

    undocumented = [
        f"{method.upper()} {path}"
        for path, operations in schema["paths"].items()
        for method, operation in operations.items()
        if "**Limites d'appels**" not in operation.get("description", "")
    ]

    assert undocumented == []


def test_public_schema_never_mentions_the_internal_api_key():
    content = Path("presentation/static/api/schema.yaml").read_text(encoding="utf-8")

    assert "ApiKey" not in content
    assert "Api-Key" not in content
    assert "clé d'api" not in content.lower().replace("''", "'")


def test_organismes_only_documents_the_list():
    assert list(_public_schema()["paths"]["/api/v1/organismes"]) == ["get"]
