from uuid import UUID

from django.db import transaction
from django.utils import timezone
from referentiel.value_objects.verse import Verse

from application.commons.services.log_action import log_action
from application.identite.context_services.permission_service import (
    PermissionService,
)
from domain.commons.errors.organisme_errors import OrganismeNexistePas
from domain.identite.value_objects.permission_action import PermissionAction
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditChangedField,
    ObjectType,
)
from infrastructure.django_apps.recruteur.models.organisme import OrganismeModel
from infrastructure.django_apps.users.models import UserModel


def update_organisme(
    *,
    organisme_id: UUID,
    utilisateur: UserModel,
    nom: str,
    versant: Verse,
    gestion_ats: bool,
) -> OrganismeModel:
    PermissionService().authorize(
        action=PermissionAction.UPDATE_ORGANISME,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
    )
    with transaction.atomic():
        try:
            organisme = (
                OrganismeModel.objects.by_id(organisme_id)
                .select_for_update(no_key=True)
                .get()
            )
        except OrganismeModel.DoesNotExist as error:
            raise OrganismeNexistePas(str(organisme_id)) from error

        # NULL means "no", as in the list of organismes
        old_values = {
            AuditChangedField.NAME: organisme.nom,
            AuditChangedField.VERSANT: organisme.versant,
            AuditChangedField.GESTION_ATS: bool(organisme.gestion_ats),
        }
        new_values = {
            AuditChangedField.NAME: nom,
            AuditChangedField.VERSANT: versant.value,
            AuditChangedField.GESTION_ATS: gestion_ats,
        }
        changed_fields = [
            field for field, value in new_values.items() if old_values[field] != value
        ]
        if not changed_fields:
            return organisme

        organisme.nom = nom
        organisme.versant = versant.value
        organisme.gestion_ats = gestion_ats
        organisme.date_derniere_activite = timezone.now()
        organisme.save(
            update_fields=[
                "nom",
                "versant",
                "gestion_ats",
                "date_derniere_activite",
                "updated_at",
            ]
        )
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.ORGANISME,
            object_id=organisme.id,
            action=AuditAction.ORGANISME_UPDATED,
            details={"changed_fields": changed_fields},
        )
    return organisme
