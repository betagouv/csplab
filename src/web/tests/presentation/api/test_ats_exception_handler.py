import logging
from types import SimpleNamespace
from uuid import uuid4

import pytest
from ddd.domain_errors import DomainError
from django.db import IntegrityError
from rest_framework import exceptions, status
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory
from rest_framework.views import APIView

from application.exceptions import ApplicationError
from application.recruteur.errors.application_errors_recruteur import (
    CandidatureInaccessible,
)
from domain.identite.errors.organisme_permission_errors import AccesOrganismeRefuse
from infrastructure.authentication.session_authentication import SESSION_AUTH_SCHEME
from infrastructure.exceptions.exceptions import DatabaseError, ExternalApiError
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin

ACTIVE_USER = SimpleNamespace(is_active=True, is_authenticated=True)


class RaisingView(AtsErrorsMixin, SessionApiMixin, APIView):
    throttle_classes: list = []
    error: Exception = RuntimeError("boom")

    def get(self, request):
        raise self.error

    def post(self, request):
        return Response()


class PlainView(SessionApiMixin, APIView):
    throttle_classes: list = []

    def get(self, request):
        raise RuntimeError("boom")


def call(view, method="get", user=ACTIVE_USER, enforce_csrf=False, **view_kwargs):
    factory = APIRequestFactory(enforce_csrf_checks=enforce_csrf)
    request = getattr(factory, method)("/ats/")
    if user is not None:
        request.user = user
    return view.as_view(**view_kwargs)(request)


def raising(error: Exception):
    return call(RaisingView, error=error)


def test_unauthenticated_call_answers_401_with_session_scheme():
    response = call(RaisingView, user=None)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.data["code"] == "not_authenticated"
    assert response["WWW-Authenticate"] == SESSION_AUTH_SCHEME
    assert response["Clear-Site-Data"] == '"cache"'


def test_domain_refusal_answers_403_permission_denied():
    exc = AccesOrganismeRefuse(uuid4())

    response = raising(exc)

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.data == {"code": "permission_denied", "message": "Accès refusé."}


def ats_records(caplog):
    return [
        (record.levelno, record.getMessage())
        for record in caplog.records
        if record.name.endswith(".ATS")
    ]


@pytest.mark.parametrize(
    "exc",
    [AccesOrganismeRefuse(uuid4()), CandidatureInaccessible()],
)
def test_refusal_and_absence_are_logged_with_their_text(caplog, exc):
    with caplog.at_level(logging.INFO):
        raising(exc)

    assert ats_records(caplog) == [(logging.INFO, f"{type(exc).__name__}: {exc}")]


@pytest.mark.parametrize(
    "exc",
    [exceptions.ValidationError("Invalide."), exceptions.Throttled(wait=30)],
)
def test_other_handled_errors_are_not_logged(caplog, exc):
    with caplog.at_level(logging.INFO):
        raising(exc)

    assert ats_records(caplog) == []


def test_throttled_call_keeps_retry_after():
    response = raising(exceptions.Throttled(wait=30))

    assert response.status_code == status.HTTP_429_TOO_MANY_REQUESTS
    assert response["Retry-After"] == "30"


def test_csrf_failure_answers_403_with_its_own_code():
    response = call(RaisingView, method="post", enforce_csrf=True)

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.data["code"] == "csrf_failed"


def test_unexpected_exception_is_logged_and_answers_500_server_error(caplog):
    exc = RuntimeError("boom")

    with caplog.at_level(logging.ERROR):
        response = raising(exc)

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert response.data == {
        "code": "server_error",
        "message": "Une erreur inattendue est survenue.",
    }
    assert [record.exc_info[1] for record in caplog.records if record.exc_info] == [exc]


def test_view_without_the_mixin_keeps_the_global_handler():
    with pytest.raises(RuntimeError):
        call(PlainView)


def raise_error(error: Exception) -> None:
    raise error


def raise_from(error: Exception, cause: Exception) -> None:
    raise error from cause


class GlobalHandlerView(SessionApiMixin, APIView):
    throttle_classes: list = []
    error: Exception = RuntimeError("boom")
    cause: Exception | None = None

    def get(self, request):
        if self.cause is not None:
            raise_from(self.error, self.cause)
        raise_error(self.error)


def call_global_handler(caplog, error, cause=None):
    web_logger = logging.getLogger("web")
    web_logger.addHandler(caplog.handler)
    try:
        response = call(GlobalHandlerView, error=error, cause=cause)
    finally:
        web_logger.removeHandler(caplog.handler)
    return response, [
        (record.name, record.levelno, record.getMessage()) for record in caplog.records
    ]


@pytest.fixture
def marker():
    return "mq" + uuid4().hex[:6]


@pytest.mark.parametrize(
    "error_class, logger_name",
    [
        (DomainError, "web.DOMAIN"),
        (ApplicationError, "web.APPLICATION"),
        (DatabaseError, "web.INFRASTRUCTURE"),
    ],
    ids=["domain", "application", "infrastructure"],
)
def test_global_handler_answers_a_generic_body_and_logs_the_error_type(
    caplog, marker, error_class, logger_name
):
    error = error_class(marker, details={"field": [marker]})
    assert marker in error.message
    assert error.details == {"field": [marker]}

    response, records = call_global_handler(caplog, error)

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
    assert response.data == {
        "status": "error",
        "message": "Une erreur inattendue est survenue.",
    }
    line = raise_error.__code__.co_firstlineno + 1
    expected = (
        f"{error.error_type} in GlobalHandlerView "
        f"(test_ats_exception_handler.py:{line}, raise_error)"
    )
    assert records == [(logger_name, logging.ERROR, expected)]


@pytest.mark.parametrize("external_status", [None, status.HTTP_404_NOT_FOUND])
def test_global_handler_never_answers_the_status_of_an_external_api(
    caplog, external_status
):
    error = ExternalApiError("boom", status_code=external_status)

    response, _ = call_global_handler(caplog, error)

    assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR


def test_global_handler_logs_the_cause_class_only(caplog, marker):
    cause = IntegrityError(marker)
    assert marker in str(cause)

    _, records = call_global_handler(caplog, DatabaseError(), cause=cause)

    line = raise_from.__code__.co_firstlineno + 1
    expected = (
        "InfrastructureError::DatabaseError in GlobalHandlerView "
        f"(test_ats_exception_handler.py:{line}, raise_from) "
        "caused by IntegrityError"
    )
    assert records == [("web.INFRASTRUCTURE", logging.ERROR, expected)]
