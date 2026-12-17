import secrets
from collections.abc import Callable
from typing import Any

from django.conf import settings
from rest_framework.authentication import BaseAuthentication
from rest_framework.permissions import (
    SAFE_METHODS,
    AllowAny,
    BasePermission,
    IsAuthenticated,
)
from rest_framework.response import Response

from config.exception_handler import ats_exception_handler
from infrastructure.authentication.api_key_authentication import (
    ApiKeyAuthentication,
)
from infrastructure.authentication.ip_restricted_jwt_authentication import (
    IpRestrictedJWTAuthentication,
)
from infrastructure.authentication.session_authentication import (
    SessionApiAuthentication,
)
from presentation.api.openapi_schema import AtsAutoSchema


class PublicApiMixin:
    authentication_classes = [IpRestrictedJWTAuthentication, ApiKeyAuthentication]
    permission_classes = [IsAuthenticated]


class PublicJwtOnlyMixin:
    authentication_classes = [IpRestrictedJWTAuthentication]
    permission_classes = [IsAuthenticated]


class PublicApiKeyOnlyMixin:
    authentication_classes = [ApiKeyAuthentication]
    permission_classes = [IsAuthenticated]


class PublicJwtReadApiKeyWriteMixin:
    permission_classes = [IsAuthenticated]

    def get_authenticators(self):
        request = getattr(self, "request", None)
        if request is not None and request.method not in SAFE_METHODS:
            return [ApiKeyAuthentication()]
        return [IpRestrictedJWTAuthentication()]


class SessionApiMixin:
    authentication_classes = [SessionApiAuthentication]
    permission_classes = [IsAuthenticated]


class AtsErrorsMixin:
    schema = AtsAutoSchema()

    def get_exception_handler(
        self,
    ) -> Callable[[Exception, dict[str, Any]], Response | None]:
        return ats_exception_handler


class UnauthenticatedMixin:
    authentication_classes: list[type[BaseAuthentication]] = []
    permission_classes = [AllowAny]


class HasHealthcheckToken(BasePermission):
    def has_permission(self, request, view):
        expected = settings.HEALTHCHECK_TOKEN
        received = request.headers.get("X-Healthcheck-Token", "")
        return bool(expected) and secrets.compare_digest(
            received.encode(), expected.encode()
        )


class HealthcheckTokenMixin:
    authentication_classes: list[type[BaseAuthentication]] = []
    permission_classes = [HasHealthcheckToken]
