from uuid import UUID

from application.recruteur.context_services.candidature_agent_service import (
    CandidatureAgentService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from infrastructure.django_apps.commons.models import AuditLogModel, AuditLogQuerySet
from infrastructure.django_apps.users.models import UserModel


def list_candidature_logs(
    *,
    organisme_id: UUID,
    recrutement_id: UUID,
    candidature_id: UUID,
    utilisateur: UserModel,
) -> AuditLogQuerySet:
    CandidatureAgentService(
        organisme_id=organisme_id,
        recrutement_id=recrutement_id,
        candidature_id=candidature_id,
        utilisateur=utilisateur,
    ).check_accessible(PermissionAction.LIST_CANDIDATURE_LOGS)

    return (
        AuditLogModel.objects.by_candidature(candidature_id)
        .note_tags_visible_to(utilisateur.username)
        .with_actor_names()
        .with_candidat_names()
        .with_member_names()
        .with_document_names()
        .with_conversation_subjects()
        .without_recrutement_titles()
        .without_offre_titles()
        .with_note_access(utilisateur.username)
    )
