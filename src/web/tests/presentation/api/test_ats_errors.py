from uuid import uuid4

import pytest
from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.http import Http404
from rest_framework import exceptions, status
from rest_framework.request import Request
from rest_framework.test import APIRequestFactory

from application.recruteur.errors.application_errors_recruteur import (
    CandidatureInaccessible,
)
from domain.identite.errors.organisme_permission_errors import (
    AccesOrganismeRefuse,
    AccesRecrutementInconnu,
    AccesRecrutementRefuse,
    OperationOrganismeRefusee,
)
from infrastructure.authentication.session_authentication import (
    CsrfFailed,
    SessionApiAuthentication,
)
from presentation.api.errors import ErrorCode, ats_error_for


@pytest.mark.parametrize(
    "exc",
    [
        AccesOrganismeRefuse(uuid4()),
        AccesRecrutementRefuse(uuid4()),
        AccesRecrutementInconnu(),
        OperationOrganismeRefusee(),
    ],
)
def test_domain_refusals_are_permission_denied(exc):
    error = ats_error_for(exc)

    assert error is not None
    assert (error.status, error.code) == (403, "permission_denied")
    assert error.body() == {"code": "permission_denied", "message": "Accès refusé."}


def test_candidature_inaccessible_is_not_found():
    error = ats_error_for(CandidatureInaccessible())

    assert error is not None
    assert error.status == status.HTTP_404_NOT_FOUND
    assert error.body() == {"code": "not_found", "message": "Ressource introuvable."}


def test_validation_error_keeps_fields_without_flattening():
    exc = exceptions.ValidationError(
        {"siret": ["Ce champ est obligatoire."], "contact": {"email": ["Invalide."]}}
    )

    error = ats_error_for(exc)

    assert error is not None
    assert error.status == status.HTTP_400_BAD_REQUEST
    assert error.code == "invalid"
    assert error.fields == {
        "siret": ["Ce champ est obligatoire."],
        "contact": {"email": ["Invalide."]},
    }
    assert error.body()["fields"] == error.fields


def test_validation_error_without_field_goes_under_non_field_errors():
    error = ats_error_for(exceptions.ValidationError("Combinaison interdite."))

    assert error is not None
    assert error.fields == {"non_field_errors": ["Combinaison interdite."]}


def test_other_errors_have_no_fields():
    error = ats_error_for(exceptions.NotFound())

    assert error is not None
    assert error.fields is None
    assert "fields" not in error.body()


@pytest.mark.parametrize(
    ("exc", "status", "code"),
    [
        (exceptions.NotAuthenticated(), 401, "not_authenticated"),
        (exceptions.PermissionDenied(), 403, "permission_denied"),
        (exceptions.NotFound(), 404, "not_found"),
        (exceptions.MethodNotAllowed("PATCH"), 405, "method_not_allowed"),
        (Http404("Introuvable"), 404, "not_found"),
        (DjangoPermissionDenied(), 403, "permission_denied"),
        (CsrfFailed("CSRF Failed: token missing."), 403, "csrf_failed"),
    ],
)
def test_drf_exceptions_keep_their_status_and_code(exc, status, code):
    error = ats_error_for(exc)

    assert error is not None
    assert (error.status, error.code) == (status, code)


@pytest.mark.parametrize(
    ("exc", "message"),
    [
        (Http404("Recrutement 42 introuvable"), "Ressource introuvable."),
        (Http404(), "Ressource introuvable."),
        (exceptions.NotFound("Not found."), "Ressource introuvable."),
        (AccesOrganismeRefuse(uuid4()), "Accès refusé."),
        (DjangoPermissionDenied(), "Accès refusé."),
        (exceptions.PermissionDenied("Forbidden."), "Accès refusé."),
    ],
)
def test_refusal_and_absence_have_a_fixed_message(exc, message):
    error = ats_error_for(exc)

    assert error is not None
    assert error.message == message


def test_other_codes_keep_the_text_of_the_exception():
    error = ats_error_for(CsrfFailed("CSRF Failed: token missing."))

    assert error is not None
    assert error.message == "CSRF Failed: token missing."


def test_every_drf_exception_code_is_in_the_enum():
    drf_codes = {
        cls.default_code
        for cls in vars(exceptions).values()
        if isinstance(cls, type) and issubclass(cls, exceptions.APIException)
    }

    assert drf_codes <= set(ErrorCode)


def test_unknown_drf_code_falls_back_to_error():
    error = ats_error_for(exceptions.APIException("Oups", code="custom"))

    assert error is not None
    assert error.code == ErrorCode.ERROR


def test_unknown_exception_is_not_in_the_table():
    assert ats_error_for(RuntimeError("boom")) is None


def test_session_authentication_raises_csrf_failed_without_token():
    factory = APIRequestFactory(enforce_csrf_checks=True)
    request = Request(factory.post("/utilisateur/"))

    with pytest.raises(CsrfFailed):
        SessionApiAuthentication().enforce_csrf(request)
