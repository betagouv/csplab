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
    OffreNotFound,
    RecrutementEtapeIncoherents,
)
from domain.candidate.exceptions.document_errors import FichierDeposeIncomplet
from domain.commons.errors.organisme_errors import OrganismeNexistePas
from domain.identite.errors.agent_errors import ProfilAgentNexistePas
from domain.identite.errors.organisme_errors import OrganismeSiretExisteDeja
from domain.identite.errors.organisme_permission_errors import (
    OperationOrganismeRefusee,
    OrganismeInaccessible,
    OrganismePermissionError,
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
    SIRET_ALREADY_EXISTS = "siret_already_exists"
    AGENT_ALREADY_ATTACHED = "agent_already_attached"
    AGENT_REVOKED = "agent_revoked"
    OWN_ROLE_NOT_MODIFIABLE = "own_role_not_modifiable"
    ETAPE_NAME_ALREADY_USED = "etape_name_already_used"
    INVALID_ETAPES_CONFIGURATION = "invalid_etapes_configuration"
    ETAPE_HAS_CANDIDATURES = "etape_has_candidatures"
    UNKNOWN_ETAPE = "unknown_etape"
    MOTIF_REFUS_REQUIRED = "motif_refus_required"
    TAG_ALREADY_ASSIGNED = "tag_already_assigned"
    TAG_ALREADY_EXISTS = "tag_already_exists"
    AGENT_ALREADY_TAGGED = "agent_already_tagged"
    CANDIDATURE_NOT_REFUSED = "candidature_not_refused"


@dataclass(frozen=True)
class AtsError:
    status: int
    code: ErrorCode
    message: str
    fields: dict[str, list[str]] | None = None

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


def _flatten(detail: Any, path: str = "") -> dict[str, list[str]]:
    if isinstance(detail, dict):
        flat: dict[str, list[str]] = {}
        for key, child in detail.items():
            flat.update(_flatten(child, f"{path}.{key}" if path else str(key)))
        return flat
    messages = detail if isinstance(detail, list) else [detail]
    return {path: [str(message) for message in messages]}


def _fields(exc: DRFValidationError) -> dict[str, list[str]]:
    if isinstance(exc.detail, dict):
        return _flatten(exc.detail)
    return _flatten({api_settings.NON_FIELD_ERRORS_KEY: exc.detail})


def _drf_code(exc: exceptions.APIException) -> ErrorCode:
    codes = exc.get_codes()
    try:
        return ErrorCode(codes if isinstance(codes, str) else exc.default_code)
    except ValueError:
        return ErrorCode.ERROR


_STATUS_BY_EXCEPTION: tuple[tuple[type[Exception], int, ErrorCode], ...] = (
    (CandidatureInaccessible, 404, ErrorCode.NOT_FOUND),
    (OffreNotFound, 404, ErrorCode.NOT_FOUND),
    (OrganismeInaccessible, 404, ErrorCode.NOT_FOUND),
    (OrganismePermissionError, 403, ErrorCode.PERMISSION_DENIED),
    (OperationOrganismeRefusee, 403, ErrorCode.PERMISSION_DENIED),
    (OrganismeNexistePas, 404, ErrorCode.NOT_FOUND),
    (ProfilAgentNexistePas, 404, ErrorCode.NOT_FOUND),
    (AgentNonRattache, 404, ErrorCode.NOT_FOUND),
    (AgentDejaRattache, 409, ErrorCode.AGENT_ALREADY_ATTACHED),
    (AgentOrganismeRevoque, 409, ErrorCode.AGENT_REVOKED),
    (RoleOrganismePropreNonModifiable, 403, ErrorCode.OWN_ROLE_NOT_MODIFIABLE),
    (OrganismeSiretExisteDeja, 409, ErrorCode.SIRET_ALREADY_EXISTS),
    (RecrutementInexistant, 404, ErrorCode.NOT_FOUND),
    (NomEtapeDejaUtilise, 409, ErrorCode.ETAPE_NAME_ALREADY_USED),
    (ConfigurationEtapesInvalide, 400, ErrorCode.INVALID_ETAPES_CONFIGURATION),
    (RecrutementEtapeIncoherents, 400, ErrorCode.INVALID_ETAPES_CONFIGURATION),
    (SupressionEtapeImpossible, 400, ErrorCode.ETAPE_HAS_CANDIDATURES),
    (RecrutementEtapeInexistante, 400, ErrorCode.UNKNOWN_ETAPE),
    (MotifRefusRequis, 400, ErrorCode.MOTIF_REFUS_REQUIRED),
    (NoteIntrouvable, 404, ErrorCode.NOT_FOUND),
    (TagNotFound, 404, ErrorCode.NOT_FOUND),
    (TagNotOnNote, 404, ErrorCode.NOT_FOUND),
    (TagOrganismeMismatch, 404, ErrorCode.NOT_FOUND),
    (TagAlreadyOnNote, 409, ErrorCode.TAG_ALREADY_ASSIGNED),
    (AgentNonMembreRecrutement, 404, ErrorCode.NOT_FOUND),
    (TagNotOnCandidature, 404, ErrorCode.NOT_FOUND),
    (TagNotOnMember, 404, ErrorCode.NOT_FOUND),
    (TagAlreadyOnCandidature, 409, ErrorCode.TAG_ALREADY_ASSIGNED),
    (TagAlreadyOnMember, 409, ErrorCode.AGENT_ALREADY_TAGGED),
    (TagAlreadyExists, 409, ErrorCode.TAG_ALREADY_EXISTS),
    (RecrutementCandidatureInexistante, 404, ErrorCode.NOT_FOUND),
    (CandidatureNonRefusee, 409, ErrorCode.CANDIDATURE_NOT_REFUSED),
    (ConversationInexistante, 404, ErrorCode.NOT_FOUND),
    (RecrutementDocumentInexistant, 404, ErrorCode.NOT_FOUND),
    (RecrutementDocumentTypeNonAutorise, 415, ErrorCode.UNSUPPORTED_MEDIA_TYPE),
    (CsrfFailed, 403, ErrorCode.CSRF_FAILED),
    (Http404, 404, ErrorCode.NOT_FOUND),
    (DjangoPermissionDenied, 403, ErrorCode.PERMISSION_DENIED),
)


_FIELD_BY_EXCEPTION: tuple[tuple[type[Exception], str, str], ...] = (
    (
        TagCategoryMismatch,
        "tag_uuid",
        "Cette étiquette ne peut pas être posée ici.",
    ),
    (
        FichierDeposeIncomplet,
        "documents",
        "Un fichier déposé doit avoir un nom, un type et une taille",
    ),
)


_FIXED_MESSAGES: dict[ErrorCode, str] = {
    ErrorCode.PERMISSION_DENIED: "Accès refusé.",
    ErrorCode.NOT_FOUND: "Ressource introuvable.",
    ErrorCode.SIRET_ALREADY_EXISTS: "Un organisme avec ce SIRET existe déjà.",
    ErrorCode.AGENT_ALREADY_ATTACHED: "Cet agent est déjà rattaché à l'organisme.",
    ErrorCode.AGENT_REVOKED: "Cet agent a été retiré de l'organisme.",
    ErrorCode.OWN_ROLE_NOT_MODIFIABLE: (
        "Vous ne pouvez pas modifier votre propre rôle. "
        "Adressez-vous à un autre superviseur."
    ),
    ErrorCode.ETAPE_NAME_ALREADY_USED: (
        "Une étape portant ce nom existe déjà dans le processus."
    ),
    ErrorCode.INVALID_ETAPES_CONFIGURATION: (
        "La configuration des étapes est invalide."
    ),
    ErrorCode.ETAPE_HAS_CANDIDATURES: (
        "Des candidatures sont en cours à une étape à supprimer."
    ),
    ErrorCode.UNKNOWN_ETAPE: "Cette étape n'existe pas dans ce recrutement.",
    ErrorCode.MOTIF_REFUS_REQUIRED: (
        "Un motif de refus est obligatoire pour cette étape."
    ),
    ErrorCode.TAG_ALREADY_ASSIGNED: "Cette étiquette est déjà posée.",
    ErrorCode.TAG_ALREADY_EXISTS: (
        "Une étiquette portant ce nom existe déjà dans cette catégorie."
    ),
    ErrorCode.AGENT_ALREADY_TAGGED: "Ce membre porte déjà une étiquette.",
    ErrorCode.CANDIDATURE_NOT_REFUSED: "Cette candidature n'est pas refusée.",
    ErrorCode.UNSUPPORTED_MEDIA_TYPE: (
        "Ce format de fichier n'est pas pris en charge."
    ),
}


def _message(code: ErrorCode, text: str) -> str:
    return _FIXED_MESSAGES.get(code, text or code.value)


def ats_error_for(exc: Exception) -> AtsError | None:
    for exception_type, field, text in _FIELD_BY_EXCEPTION:
        if isinstance(exc, exception_type):
            exc = DRFValidationError({field: [text]})
            break
    if isinstance(exc, DRFValidationError):
        fields = _fields(exc)
        flat = DRFValidationError(fields) if isinstance(exc.detail, dict) else exc
        return AtsError(400, ErrorCode.INVALID, validation_message(flat), fields)
    for exception_type, status, code in _STATUS_BY_EXCEPTION:
        if isinstance(exc, exception_type):
            return AtsError(status, code, _message(code, str(exc)))
    if isinstance(exc, exceptions.APIException):
        code = _drf_code(exc)
        return AtsError(exc.status_code, code, _message(code, str(exc.detail)))
    return None
