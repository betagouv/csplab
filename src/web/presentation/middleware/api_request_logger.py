import hashlib
import logging
from datetime import datetime, timezone
from typing import Callable, Optional
from uuid import uuid4

from django.conf import settings
from django.db import DatabaseError
from django.http import HttpRequest, HttpResponse
from rest_framework_simplejwt.authentication import JWTStatelessUserAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError

from config.logger_names import LoggerName
from domain.ingestion.entities.api_log import ApiLog
from domain.ingestion.repositories.api_log_repository_interface import IApiLogRepository
from infrastructure.authentication.jwt_token import get_validated_jwt
from infrastructure.di.shared.shared_container import SharedContainer
from infrastructure.django_apps.utils.ip import get_client_ip

# Fallback for a missing client IP: ApiLogModel.ip_address is NOT NULL.
UNSPECIFIED_IP = "0.0.0.0"  # noqa: S104

# Sizes of the ApiLogModel.path and ApiLogModel.method columns.
PATH_MAX_LENGTH = 2048
METHOD_MAX_LENGTH = 10

logger = logging.getLogger(LoggerName.INGESTION.value)

_jwt_auth = JWTStatelessUserAuthentication()


def _decode_jwt_user_id(request: HttpRequest) -> Optional[str]:
    validated_token = get_validated_jwt(request, _jwt_auth)
    if validated_token is None:
        return None
    try:
        user = _jwt_auth.get_user(validated_token)
    except (InvalidToken, TokenError):
        return None
    return str(user.pk)


def _extract_token_info(
    request: HttpRequest,
) -> tuple[Optional[str], Optional[str]]:
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        return _decode_jwt_user_id(request), "jwt"
    if auth_header.startswith("Api-Key "):
        raw_key = auth_header[len("Api-Key ") :]
        return hashlib.sha256(raw_key.encode()).hexdigest(), "api_key"
    return None, None


def _is_logged(request: HttpRequest) -> bool:
    match = getattr(request, "resolver_match", None)
    view_class = getattr(match.func, "view_class", None) if match else None
    return getattr(view_class, "log_api_request", True)


class ApiRequestLoggerMiddleware:
    def __init__(
        self,
        get_response: Callable[[HttpRequest], HttpResponse],
        repository: Optional[IApiLogRepository] = None,
    ) -> None:
        self.get_response = get_response
        self._repository = repository or SharedContainer().api_log_repository()

    def __call__(self, request: HttpRequest) -> HttpResponse:
        response = self.get_response(request)

        if request.path.startswith(settings.PUBLIC_API_PREFIX) and _is_logged(request):
            token, token_type = _extract_token_info(request)
            api_log = ApiLog(
                id=uuid4(),
                timestamp=datetime.now(tz=timezone.utc),
                path=request.path[:PATH_MAX_LENGTH],
                ip_address=get_client_ip(request) or UNSPECIFIED_IP,
                method=(request.method or "")[:METHOD_MAX_LENGTH],
                status_code=response.status_code,
                auth_token=token,
                token_type=token_type,
            )
            try:
                self._repository.save(api_log)
            except DatabaseError as exc:
                logger.error(
                    "ApiRequestLoggerMiddleware: api log not saved (%s, sqlstate=%s)",
                    type(exc).__name__,
                    getattr(exc.__cause__, "sqlstate", None),
                )

        return response
