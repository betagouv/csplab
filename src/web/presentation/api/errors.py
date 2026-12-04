from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.http import Http404
from rest_framework import exceptions
from rest_framework.exceptions import ValidationError as DRFValidationError
from rest_framework.settings import api_settings

from application.recruteur.errors.application_errors_recruteur import (
    CandidatureInaccessible,
)
from domain.identite.errors.organisme_permission_errors import (
    OperationOrganismeRefusee,
    OrganismeInaccessible,
    OrganismePermissionError,
)
from infrastructure.authentication.session_authentication import CsrfFailed


class ErrorCode(StrEnum):
    INVALID = "invalid"
    NOT_AUTHENTICATED = "not_authenticated"
    AUTHENTICATION_FAILED = "authentication_failed"
    PERMISSION_DENIED = "permission_denied"
    CSRF_FAILED = "csrf_failed"
    NOT_FOUND = "not_found"
    METHOD_NOT_ALLOWED = "method_not_allowed"
    NOT_ACCEPTABLE = "not_acceptable"
    UNSUPPORTED_MEDIA_TYPE = "unsupported_media_type"
    PARSE_ERROR = "parse_error"
    THROTTLED = "throttled"
    SERVER_ERROR = "server_error"
    ERROR = "error"


@dataclass(frozen=True)
class AtsError:
    status: int
    code: ErrorCode
    message: str
    fields: dict[str, Any] | None = None

    def body(self) -> dict[str, Any]:
        body: dict[str, Any] = {"code": self.code, "message": self.message}
        if self.fields is not None:
            body["fields"] = self.fields
        return body


def validation_message(exc: DRFValidationError) -> str:
    detail = exc.detail
    if isinstance(detail, dict):
        return " ".join(
            f"{field} : {message}"
            for field, messages in detail.items()
            for message in (messages if isinstance(messages, list) else [messages])
        )
    if isinstance(detail, list):
        return " ".join(str(message) for message in detail)
    return str(detail)


def _fields(exc: DRFValidationError) -> dict[str, Any]:
    if isinstance(exc.detail, dict):
        return exc.detail
    return {api_settings.NON_FIELD_ERRORS_KEY: exc.detail}


def _drf_code(exc: exceptions.APIException) -> ErrorCode:
    codes = exc.get_codes()
    try:
        return ErrorCode(codes if isinstance(codes, str) else exc.default_code)
    except ValueError:
        return ErrorCode.ERROR


_STATUS_BY_EXCEPTION: tuple[tuple[type[Exception], int, ErrorCode], ...] = (
    (CandidatureInaccessible, 404, ErrorCode.NOT_FOUND),
    (OrganismeInaccessible, 404, ErrorCode.NOT_FOUND),
    (OrganismePermissionError, 403, ErrorCode.PERMISSION_DENIED),
    (OperationOrganismeRefusee, 403, ErrorCode.PERMISSION_DENIED),
    (CsrfFailed, 403, ErrorCode.CSRF_FAILED),
    (Http404, 404, ErrorCode.NOT_FOUND),
    (DjangoPermissionDenied, 403, ErrorCode.PERMISSION_DENIED),
)


_FIXED_MESSAGES: dict[ErrorCode, str] = {
    ErrorCode.PERMISSION_DENIED: "Accès refusé.",
    ErrorCode.NOT_FOUND: "Ressource introuvable.",
}


def _message(code: ErrorCode, text: str) -> str:
    return _FIXED_MESSAGES.get(code, text or code.value)


def ats_error_for(exc: Exception) -> AtsError | None:
    if isinstance(exc, DRFValidationError):
        return AtsError(400, ErrorCode.INVALID, validation_message(exc), _fields(exc))
    for exception_type, status, code in _STATUS_BY_EXCEPTION:
        if isinstance(exc, exception_type):
            return AtsError(status, code, _message(code, str(exc)))
    if isinstance(exc, exceptions.APIException):
        code = _drf_code(exc)
        return AtsError(exc.status_code, code, _message(code, str(exc.detail)))
    return None
