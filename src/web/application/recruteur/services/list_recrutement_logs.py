from collections.abc import Collection
from uuid import UUID

from application.identite.context_services.permission_service import (
    PermissionService,
)
from application.recruteur.context_services.recrutement_agent_service import (
    RecrutementAgentService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from infrastructure.django_apps.candidate.models.candidature import CandidatureModel
from infrastructure.django_apps.commons.enums import AuditEventType
from infrastructure.django_apps.commons.models import AuditLogModel, AuditLogQuerySet
from infrastructure.django_apps.recruteur.models.recrutement import RecrutementModel
from infrastructure.django_apps.users.models import UserModel


def list_recrutement_logs(
    *,
    organisme_id: UUID,
    recrutement_id: UUID,
    utilisateur: UserModel,
    event_types: Collection[AuditEventType],
) -> AuditLogQuerySet:
    PermissionService().authorize(
        action=PermissionAction.LIST_RECRUTEMENT_LOGS,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
        recrutement_id=recrutement_id,
    )

    RecrutementAgentService(
        organisme_id=organisme_id, recrutement_id=recrutement_id
    ).check_recrutement_belongs_to_organisme()

    candidature_ids = CandidatureModel.objects.by_recrutement(recrutement_id).values(
        "pk"
    )
    object_ids = (
        RecrutementModel.objects.filter(pk=recrutement_id)
        .values("pk")
        .union(candidature_ids.order_by())
    )
    logs = (
        AuditLogModel.objects.by_recrutement(object_ids)
        .without_personal_notes()
        .with_actor_names()
        .with_candidat_names()
        .with_member_names()
        .with_document_names()
        .with_conversation_subjects()
        .without_recrutement_titles()
        .without_offre_titles()
        .with_note_access(utilisateur.username)
    )
    if event_types:
        logs = logs.of_event_types(event_types)
    return logs
