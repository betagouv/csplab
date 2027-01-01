from uuid import uuid4

import pytest
from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.http import Http404
from rest_framework import exceptions, status
from rest_framework.request import Request
from rest_framework.test import APIRequestFactory

from application.recruteur.errors.application_errors_recruteur import (
    CandidatureInaccessible,
    RecrutementEtapeIncoherents,
)
from domain.candidate.exceptions.document_errors import FichierDeposeIncomplet
from domain.commons.errors.organisme_errors import OrganismeNexistePas
from domain.identite.errors.agent_errors import ProfilAgentNexistePas
from domain.identite.errors.organisme_errors import OrganismeSiretExisteDeja
from domain.identite.errors.organisme_permission_errors import (
    AccesOrganismeRefuse,
    AccesRecrutementInconnu,
    AccesRecrutementRefuse,
    OperationOrganismeRefusee,
    OrganismeInaccessible,
)
from domain.recruteur.errors.note_errors import NoteIntrouvable
from domain.recruteur.errors.organisme_agent_errors import (
    AgentDejaRattache,
    AgentNonRattache,
    AgentOrganismeRevoque,
    RoleOrganismePropreNonModifiable,
)
from domain.recruteur.errors.organisme_recruteur_errors import (
    ConfigurationEtapesInvalide,
    NomEtapeDejaUtilise,
)
from domain.recruteur.errors.recrutement_agent_errors import AgentNonMembreRecrutement
from domain.recruteur.errors.recrutement_errors import (
    CandidatureNonRefusee,
    ConversationInexistante,
    MotifRefusRequis,
    RecrutementCandidatureInexistante,
    RecrutementDocumentInexistant,
    RecrutementDocumentTypeNonAutorise,
    RecrutementEtapeInexistante,
    RecrutementInexistant,
    SupressionEtapeImpossible,
)
from domain.recruteur.errors.tag_errors import (
    TagAlreadyExists,
    TagAlreadyOnCandidature,
    TagAlreadyOnMember,
    TagAlreadyOnNote,
    TagCategoryMismatch,
    TagNotFound,
    TagNotOnCandidature,
    TagNotOnMember,
    TagNotOnNote,
    TagOrganismeMismatch,
)
from infrastructure.authentication.session_authentication import (
    CsrfFailed,
    SessionApiAuthentication,
)
from presentation.api.errors import ErrorCode, ats_error_for

REFUSED = (403, "permission_denied", "Accès refusé.")
ABSENT = (404, "not_found", "Ressource introuvable.")


@pytest.mark.parametrize(
    ("exc", "status_code", "code", "message"),
    [
        pytest.param(AccesOrganismeRefuse(uuid4()), *REFUSED, id="acces-organisme"),
        pytest.param(AccesRecrutementRefuse(uuid4()), *REFUSED, id="acces-recrutement"),
        pytest.param(AccesRecrutementInconnu(), *REFUSED, id="recrutement-inconnu"),
        pytest.param(OperationOrganismeRefusee(), *REFUSED, id="operation-refusee"),
        pytest.param(DjangoPermissionDenied(), *REFUSED, id="django-403"),
        pytest.param(DjangoPermissionDenied("Non"), *REFUSED, id="django-403-text"),
        pytest.param(exceptions.PermissionDenied("Forbidden."), *REFUSED, id="drf-403"),
        pytest.param(CandidatureInaccessible(), *ABSENT, id="candidature"),
        pytest.param(
            OrganismeInaccessible(uuid4()), *ABSENT, id="organisme-inaccessible"
        ),
        pytest.param(OrganismeNexistePas("organisme-42"), *ABSENT, id="organisme"),
        pytest.param(ProfilAgentNexistePas(uuid4()), *ABSENT, id="profil-agent"),
        pytest.param(AgentNonRattache(uuid4(), uuid4()), *ABSENT, id="agent"),
        pytest.param(Http404(), *ABSENT, id="http404"),
        pytest.param(Http404("Recrutement 42"), *ABSENT, id="http404-text"),
        pytest.param(exceptions.NotFound("Not found."), *ABSENT, id="drf-404"),
        pytest.param(
            AgentDejaRattache(uuid4(), uuid4()),
            409,
            "agent_already_attached",
            "Cet agent est déjà rattaché à l'organisme.",
            id="agent-deja-rattache",
        ),
        pytest.param(
            AgentOrganismeRevoque(uuid4(), uuid4()),
            409,
            "agent_revoked",
            "Cet agent a été retiré de l'organisme.",
            id="agent-revoque",
        ),
        pytest.param(
            RoleOrganismePropreNonModifiable(uuid4()),
            403,
            "own_role_not_modifiable",
            "Vous ne pouvez pas modifier votre propre rôle. "
            "Adressez-vous à un autre superviseur.",
            id="role-organisme-propre",
        ),
        pytest.param(
            OrganismeSiretExisteDeja("12345678901234"),
            409,
            "siret_already_exists",
            "Un organisme avec ce SIRET existe déjà.",
            id="siret-existe",
        ),
        pytest.param(RecrutementInexistant(uuid4()), *ABSENT, id="recrutement"),
        pytest.param(
            NomEtapeDejaUtilise(),
            409,
            "etape_name_already_used",
            "Une étape portant ce nom existe déjà dans le processus.",
            id="nom-etape-deja-utilise",
        ),
        pytest.param(
            ConfigurationEtapesInvalide("La première étape"),
            400,
            "invalid_etapes_configuration",
            "La configuration des étapes est invalide.",
            id="configuration-etapes",
        ),
        pytest.param(
            RecrutementEtapeIncoherents(recrutement_id=uuid4(), etape_id=uuid4()),
            400,
            "invalid_etapes_configuration",
            "La configuration des étapes est invalide.",
            id="etape-incoherente",
        ),
        pytest.param(
            SupressionEtapeImpossible(uuid4(), 2),
            400,
            "etape_has_candidatures",
            "Des candidatures sont en cours à une étape à supprimer.",
            id="etape-avec-candidatures",
        ),
        pytest.param(
            RecrutementEtapeInexistante(uuid4(), uuid4()),
            400,
            "unknown_etape",
            "Cette étape n'existe pas dans ce recrutement.",
            id="etape-inconnue",
        ),
        pytest.param(
            MotifRefusRequis(uuid4()),
            400,
            "motif_refus_required",
            "Un motif de refus est obligatoire pour cette étape.",
            id="motif-refus-requis",
        ),
        pytest.param(NoteIntrouvable(uuid4()), *ABSENT, id="note"),
        pytest.param(TagNotFound(uuid4()), *ABSENT, id="etiquette"),
        pytest.param(TagNotOnNote(uuid4()), *ABSENT, id="etiquette-non-posee"),
        pytest.param(
            TagOrganismeMismatch(uuid4(), "note"),
            *ABSENT,
            id="etiquette-autre-organisme",
        ),
        pytest.param(
            TagAlreadyOnNote(uuid4()),
            409,
            "tag_already_assigned",
            "Cette étiquette est déjà posée.",
            id="etiquette-deja-posee",
        ),
        pytest.param(
            AgentNonMembreRecrutement(uuid4(), uuid4()), *ABSENT, id="non-membre"
        ),
        pytest.param(
            TagNotOnCandidature(uuid4()), *ABSENT, id="etiquette-hors-candidature"
        ),
        pytest.param(TagNotOnMember(uuid4()), *ABSENT, id="etiquette-hors-membre"),
        pytest.param(
            TagAlreadyOnCandidature(uuid4()),
            409,
            "tag_already_assigned",
            "Cette étiquette est déjà posée.",
            id="etiquette-deja-sur-candidature",
        ),
        pytest.param(
            TagAlreadyOnMember(uuid4()),
            409,
            "agent_already_tagged",
            "Ce membre porte déjà une étiquette.",
            id="membre-deja-etiquete",
        ),
        pytest.param(
            TagAlreadyExists("Vivier"),
            409,
            "tag_already_exists",
            "Une étiquette portant ce nom existe déjà dans cette catégorie.",
            id="etiquette-existe",
        ),
        pytest.param(
            RecrutementCandidatureInexistante(uuid4()),
            *ABSENT,
            id="candidature-inexistante",
        ),
        pytest.param(ConversationInexistante(uuid4()), *ABSENT, id="conversation"),
        pytest.param(
            CandidatureNonRefusee(uuid4()),
            409,
            "candidature_not_refused",
            "Cette candidature n'est pas refusée.",
            id="candidature-non-refusee",
        ),
        pytest.param(RecrutementDocumentInexistant(uuid4()), *ABSENT, id="document"),
        pytest.param(
            RecrutementDocumentTypeNonAutorise(uuid4(), "text/html"),
            415,
            "unsupported_media_type",
            "Ce format de fichier n'est pas pris en charge.",
            id="document-type",
        ),
        pytest.param(
            exceptions.UnsupportedMediaType("text/plain"),
            415,
            "unsupported_media_type",
            "Ce format de fichier n'est pas pris en charge.",
            id="drf-415",
        ),
    ],
)
def test_service_errors_have_their_status_code_and_fixed_message(
    exc, status_code, code, message
):
    error = ats_error_for(exc)

    assert error is not None
    assert (error.status, error.body()) == (
        status_code,
        {"code": code, "message": message},
    )


@pytest.mark.parametrize(
    ("exc", "status_code", "code"),
    [
        (exceptions.NotAuthenticated(), 401, "not_authenticated"),
        (exceptions.MethodNotAllowed("PATCH"), 405, "method_not_allowed"),
        (CsrfFailed("CSRF Failed: token missing."), 403, "csrf_failed"),
    ],
)
def test_other_errors_keep_the_text_of_the_exception(exc, status_code, code):
    error = ats_error_for(exc)

    assert error is not None
    assert (error.status, error.code, error.message) == (status_code, code, str(exc))
    assert error.fields is None
    assert "fields" not in error.body()


@pytest.mark.parametrize(
    ("exc", "fields"),
    [
        pytest.param(
            exceptions.ValidationError({"siret": ["Ce champ est obligatoire."]}),
            {"siret": ["Ce champ est obligatoire."]},
            id="by-field",
        ),
        pytest.param(
            exceptions.ValidationError("Combinaison interdite."),
            {"non_field_errors": ["Combinaison interdite."]},
            id="without-field",
        ),
        pytest.param(
            exceptions.ValidationError({"contact": {"email": ["Invalide."]}}),
            {"contact.email": ["Invalide."]},
            id="nested-field",
        ),
        pytest.param(
            exceptions.ValidationError(
                {"documents": {0: ["Le fichier soumis est vide."]}}
            ),
            {"documents.0": ["Le fichier soumis est vide."]},
            id="list-child",
        ),
        pytest.param(
            exceptions.ValidationError(
                {"contact": {"non_field_errors": ["Combinaison interdite."]}}
            ),
            {"contact.non_field_errors": ["Combinaison interdite."]},
            id="nested-without-field",
        ),
    ],
)
def test_validation_error_flattens_fields(exc, fields):
    error = ats_error_for(exc)

    assert error is not None
    assert (error.status, error.code) == (status.HTTP_400_BAD_REQUEST, "invalid")
    assert error.fields == fields
    assert error.body()["fields"] == fields


def test_tag_of_another_category_is_an_error_on_the_tag_field():
    error = ats_error_for(TagCategoryMismatch(uuid4(), "note"))

    assert error is not None
    assert (error.status, error.body()) == (
        status.HTTP_400_BAD_REQUEST,
        {
            "code": "invalid",
            "message": "tag_uuid : Cette étiquette ne peut pas être posée ici.",
            "fields": {"tag_uuid": ["Cette étiquette ne peut pas être posée ici."]},
        },
    )


def test_incomplete_uploaded_file_is_an_error_on_the_documents_field():
    error = ats_error_for(FichierDeposeIncomplet())

    assert error is not None
    assert (error.status, error.code) == (status.HTTP_400_BAD_REQUEST, "invalid")
    assert error.fields == {"documents": [str(FichierDeposeIncomplet())]}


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
