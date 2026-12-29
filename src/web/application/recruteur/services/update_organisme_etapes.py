from collections.abc import Sequence
from uuid import UUID

from django.db import transaction

from application.commons.services.log_action import AuditLogDetails, log_action
from application.identite.context_services.permission_service import (
    PermissionService,
)
from application.recruteur.context_services.authorized_actions import (
    set_etape_actions_of_organisme,
)
from domain.commons.errors.organisme_errors import OrganismeNexistePas
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.etapes_rules import valider_sequence_etapes
from domain.recruteur.value_objects.etape_data import EtapeData
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditDetailType,
    ObjectType,
)
from infrastructure.django_apps.recruteur.models.organisme import OrganismeModel
from infrastructure.django_apps.users.models import UserModel


def update_organisme_etapes(
    *, organisme_id: UUID, utilisateur: UserModel, etapes: Sequence[EtapeData]
) -> OrganismeModel:
    PermissionService().authorize(
        action=PermissionAction.UPDATE_ORGANISME_STEPS,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
    )
    valider_sequence_etapes(etapes)
    with transaction.atomic():
        try:
            organisme = (
                OrganismeModel.objects.by_id(organisme_id)
                .select_for_update(no_key=True)
                .get()
            )
        except OrganismeModel.DoesNotExist as error:
            raise OrganismeNexistePas(str(organisme_id)) from error
        anciens_noms = {
            UUID(etape["entity_id"]): etape["nom"] for etape in organisme.etapes or []
        }
        changements = organisme.mettre_a_jour_etapes(etapes)
        organisme.save(update_fields=["etapes", "updated_at"])
        noms = anciens_noms | {
            UUID(etape["entity_id"]): etape["nom"] for etape in organisme.etapes
        }
        for etape_id, event_name in changements:
            action = AuditAction(event_name)
            details: AuditLogDetails = {
                "type": AuditDetailType.ETAPE,
                "id": etape_id,
                "name": noms[etape_id],
            }
            if action == AuditAction.ETAPE_RENAMED:
                details["old_name"] = anciens_noms[etape_id]
            log_action(
                actor_id=utilisateur.username,
                actor_type=ActorType.AGENT,
                object_type=ObjectType.ORGANISME,
                object_id=organisme.id,
                action=action,
                details=details,
            )
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.ORGANISME,
            object_id=organisme.id,
            action=AuditAction.ORGANISME_ETAPES_UPDATED,
        )
    set_etape_actions_of_organisme(organisme, utilisateur=utilisateur)
    return organisme
