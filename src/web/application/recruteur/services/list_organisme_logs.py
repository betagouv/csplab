from collections.abc import Collection
from uuid import UUID

from application.identite.context_services.permission_service import (
    PermissionService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from infrastructure.django_apps.commons.enums import AuditEventType
from infrastructure.django_apps.commons.models import AuditLogModel, AuditLogQuerySet
from infrastructure.django_apps.recruteur.models.organisme import OrganismeModel
from infrastructure.django_apps.recruteur.models.recrutement import RecrutementModel
from infrastructure.django_apps.referentiel.models.offer import OfferModel
from infrastructure.django_apps.users.models import UserModel


def list_organisme_logs(
    *,
    organisme_id: UUID,
    utilisateur: UserModel,
    event_types: Collection[AuditEventType],
) -> AuditLogQuerySet:
    PermissionService().authorize(
        action=PermissionAction.LIST_ORGANISME_LOGS,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
    )

    recrutement_ids = RecrutementModel.objects.by_organisme(organisme_id).values("pk")
    object_ids = (
        OrganismeModel.objects.filter(pk=organisme_id)
        .values("pk")
        .union(recrutement_ids.order_by())
    )
    offre_ids = OfferModel.objects.by_organisme(organisme_id).values("pk")
    logs = (
        AuditLogModel.objects.by_organisme(object_ids, offre_ids)
        .with_actor_names()
        .without_candidat_names()
        .with_member_names()
        .with_document_names()
        .with_conversation_subjects()
        .with_recrutement_titles()
        .with_offre_titles()
        .without_note_access()
    )
    if event_types:
        logs = logs.of_event_types(event_types)
    return logs
