from uuid import UUID

from application.identite.context_services.permission_service import (
    PermissionService,
)
from application.recruteur.errors.application_errors_recruteur import OffreNotFound
from domain.identite.value_objects.permission_action import PermissionAction
from infrastructure.django_apps.commons.models import AuditLogModel, AuditLogQuerySet
from infrastructure.django_apps.referentiel.models.offer import OfferModel
from infrastructure.django_apps.users.models import UserModel


def list_offre_logs(
    *, organisme_id: UUID, offre_id: UUID, utilisateur: UserModel
) -> AuditLogQuerySet:
    PermissionService().authorize(
        action=PermissionAction.LIST_OFFRE_LOGS,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
    )

    if not OfferModel.objects.by_organisme(organisme_id).filter(pk=offre_id).exists():
        raise OffreNotFound(offre_id)

    return (
        AuditLogModel.objects.by_offre(offre_id)
        .with_actor_names()
        .without_candidat_names()
        .with_member_names()
        .with_document_names()
        .with_conversation_subjects()
        .without_recrutement_titles()
        .without_offre_titles()
        .without_note_access()
    )
