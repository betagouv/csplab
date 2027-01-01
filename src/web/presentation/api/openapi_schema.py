from dataclasses import dataclass
from enum import Enum

from drf_spectacular.openapi import AutoSchema as SpectacularAutoSchema
from drf_spectacular.plumbing import ResolvedComponent, build_examples_list
from rest_framework.authentication import BaseAuthentication
from rest_framework.throttling import BaseThrottle, SimpleRateThrottle
from rest_framework.views import APIView

from infrastructure.authentication.api_key_authentication import (
    ApiKeyAuthentication,
    ApiKeyRateThrottle,
    NonApiKeyUserRateThrottle,
)
from infrastructure.authentication.ip_restricted_jwt_authentication import (
    IpRestrictedJWTAuthentication,
)
from infrastructure.authentication.rate_throttle import (
    ClientIpAnonRateThrottle,
    DocumentationRateThrottle,
)
from infrastructure.authentication.rejection import AuthRejectionRateThrottle
from presentation.api.openapi_examples import (
    INVALID_JWT,
    JWT_IP_NOT_ALLOWED,
    MISSING_CREDENTIALS,
)
from presentation.api.openapi_hooks import PUBLIC_PATH
from presentation.api.serializers import (
    ApiErrorSerializer,
    DetailErrorSerializer,
    TokenErrorSerializer,
)


class Caller(Enum):
    JWT = "Avec un jeton JWT"
    ANONYMOUS = "Sans authentification"


@dataclass(frozen=True)
class _ThrottleDoc:
    throttle_class: type[SimpleRateThrottle]
    callers: frozenset[Caller]
    counted: str


# Subclasses first: the first isinstance match wins.
_THROTTLE_DOCS = [
    _ThrottleDoc(DocumentationRateThrottle, frozenset(Caller), "par adresse IP"),
    _ThrottleDoc(
        ClientIpAnonRateThrottle, frozenset({Caller.ANONYMOUS}), "par adresse IP"
    ),
    _ThrottleDoc(NonApiKeyUserRateThrottle, frozenset({Caller.JWT}), "par utilisateur"),
]

_AUTHENTICATION_CALLERS = {
    IpRestrictedJWTAuthentication: Caller.JWT,
}


_UNAUTHORIZED_EXAMPLES = {
    Caller.JWT: [INVALID_JWT, JWT_IP_NOT_ALLOWED],
}

_PERIODS = {"s": "seconde", "m": "minute", "h": "heure", "d": "jour"}


def format_rate(rate: str) -> str:
    count, period = rate.split("/")
    formatted_count = f"{int(count):,}".replace(",", " ")
    noun = "appel" if int(count) == 1 else "appels"
    return f"{formatted_count} {noun} par {_PERIODS[period[0]]}"


def _throttle_doc(throttle: BaseThrottle) -> _ThrottleDoc:
    for doc in _THROTTLE_DOCS:
        if isinstance(throttle, doc.throttle_class):
            return doc
    raise ValueError(
        f"{type(throttle).__name__} is not documented: add it to _THROTTLE_DOCS."
    )


def _callers(authenticators: list[BaseAuthentication]) -> list[Caller]:
    if not authenticators:
        return [Caller.ANONYMOUS]
    callers = []
    for authenticator in authenticators:
        if isinstance(authenticator, ApiKeyAuthentication):
            continue
        caller = _AUTHENTICATION_CALLERS.get(type(authenticator))
        if caller is None:
            raise ValueError(
                f"{type(authenticator).__name__} is not documented: "
                "add it to _AUTHENTICATION_CALLERS."
            )
        callers.append(caller)
    if not callers:
        raise ValueError(
            "This route only accepts the internal API key: "
            "exclude it with @extend_schema(exclude=True)."
        )
    return callers


def rate_limits_markdown(view: APIView) -> str:
    authenticators = view.get_authenticators()
    throttles = [
        throttle
        for throttle in view.get_throttles()
        if not isinstance(throttle, ApiKeyRateThrottle)
    ]
    rows = []
    for caller in _callers(authenticators):
        for throttle in throttles:
            doc = _throttle_doc(throttle)
            if caller in doc.callers and throttle.rate:
                rows.append((caller.value, format_rate(throttle.rate), doc.counted))
    # Raised by reject() itself, before the view throttles.
    rejection_rate = AuthRejectionRateThrottle.THROTTLE_RATES.get(
        AuthRejectionRateThrottle.scope
    )
    rejects = authenticators or getattr(view, "throttles_auth_rejection", False)
    if rejects and rejection_rate:
        rows.append(
            ("Authentification refusée", format_rate(rejection_rate), "par adresse IP")
        )
    if not rows:
        return ""
    lines = [
        "**Limites d'appels**",
        "",
        "| Appel | Limite | Décompte |",
        "|---|---|---|",
        *(f"| {caller} | {rate} | {counted} |" for caller, rate, counted in rows),
    ]
    return "\n".join(lines)


class AutoSchema(SpectacularAutoSchema):
    def get_operation(self, path, path_regex, path_prefix, method, registry):
        operation = super().get_operation(
            path, path_regex, path_prefix, method, registry
        )
        if operation is None or not path.startswith(PUBLIC_PATH):
            return operation
        description = operation.get("description", "").rstrip()
        operation["description"] = "\n\n".join(
            part for part in (description, rate_limits_markdown(self.view)) if part
        )
        callers = _callers(self.view.get_authenticators())
        if callers != [Caller.ANONYMOUS]:
            responses = {**operation["responses"], "401": self._unauthorized(callers)}
            operation["responses"] = dict(sorted(responses.items()))
        return operation

    def _unauthorized(self, callers: list[Caller]) -> dict:
        examples = [
            MISSING_CREDENTIALS,
            *(e for caller in callers for e in _UNAUTHORIZED_EXAMPLES[caller]),
        ]
        refs = [
            self.resolve_serializer(s, "response").ref
            for s in (TokenErrorSerializer, DetailErrorSerializer)
        ]
        component = ResolvedComponent(
            name="Unauthorized"
            + "".join(c.name.title().replace("_", "") for c in callers),
            type=ResolvedComponent.RESPONSE,
            object=tuple(callers),
            schema={
                "description": "Authentification absente ou refusée.",
                "content": {
                    "application/json": {
                        "schema": {"anyOf": refs},
                        "examples": build_examples_list(examples),
                    }
                },
            },
        )
        self.registry.register_on_missing(component)
        return component.ref


def _ats_errors(path: str, has_input: bool, is_paginated: bool) -> dict[str, str]:
    errors = {}
    if has_input:
        errors["400"] = "Données envoyées invalides."
    errors["401"] = "Non authentifié."
    errors["403"] = "Accès refusé."
    if "{" in path or is_paginated:
        errors["404"] = "Ressource introuvable."
    errors["429"] = "Trop de requêtes."
    errors["500"] = "Erreur inattendue."
    return errors


class AtsAutoSchema(AutoSchema):
    def get_operation(self, path, path_regex, path_prefix, method, registry):
        operation = super().get_operation(
            path, path_regex, path_prefix, method, registry
        )
        if operation is None:
            return operation
        error_schema = self.resolve_serializer(ApiErrorSerializer, "response").ref
        responses = operation["responses"]
        paginated = {p["name"] for p in self._get_pagination_parameters()}
        has_filter = any(
            p["in"] == "query" and p["name"] not in paginated
            for p in operation.get("parameters", [])
        )
        has_input = "requestBody" in operation or has_filter
        for code, description in _ats_errors(path, has_input, bool(paginated)).items():
            response = {
                "description": description,
                "content": {"application/json": {"schema": error_schema}},
            }
            if code == "429":
                response["headers"] = {
                    "Retry-After": {"$ref": "#/components/headers/Retry-After"}
                }
            responses.setdefault(code, response)
        return operation
