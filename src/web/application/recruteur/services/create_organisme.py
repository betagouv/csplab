from uuid import UUID, uuid4

from django.db import IntegrityError, transaction
from django.utils import timezone
from referentiel.value_objects.localisation import Localisation
from referentiel.value_objects.siret import SIRET
from referentiel.value_objects.verse import Verse

from application.commons.services.log_action import log_action
from application.identite.context_services.permission_service import (
    PermissionService,
)
from domain.identite.errors.organisme_errors import OrganismeSiretExisteDeja
from domain.identite.value_objects.permission_action import PermissionAction
from infrastructure.django_apps.commons.enums import ActorType, AuditAction, ObjectType
from infrastructure.django_apps.recruteur.models.organisme import OrganismeModel
from infrastructure.django_apps.users.models import UserModel

# Postgres' default name for the unique constraint of `organisme.siret`
SIRET_UNIQUE_CONSTRAINT = "organisme_siret_key"


def create_organisme(
    *,
    nom: str,
    versant: Verse,
    siret: str,
    utilisateur: UserModel,
    gestion_ats: bool = False,
    localisation: Localisation | None = None,
    parent_id: UUID | None = None,
) -> OrganismeModel:
    PermissionService().authorize(
        action=PermissionAction.CREATE_ORGANISME,
        utilisateur=utilisateur,
    )
    siret_code = SIRET(code=siret).code
    if OrganismeModel.objects.filter(siret=siret_code).exists():
        raise OrganismeSiretExisteDeja(siret_str=siret_code)

    now = timezone.now()
    with transaction.atomic():
        try:
            organisme = OrganismeModel.objects.create(
                id=uuid4(),
                nom=nom,
                versant=versant.value,
                siret=siret_code,
                gestion_ats=gestion_ats,
                parent_id=parent_id,
                localisation=_localisation_data(localisation),
                date_creation=now,
                date_derniere_activite=now,
            )
        except IntegrityError as exc:
            if SIRET_UNIQUE_CONSTRAINT in str(exc):
                raise OrganismeSiretExisteDeja(siret_str=siret_code) from exc
            raise
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.ORGANISME,
            object_id=organisme.id,
            action=AuditAction.ORGANISME_CREATED,
        )
    return organisme


def _localisation_data(localisation: Localisation | None) -> dict | None:
    if localisation is None:
        return None
    return {
        "area": localisation.area.value,
        "country": str(localisation.country),
        "region": localisation.region.code if localisation.region else None,
        "department": localisation.department.code if localisation.department else None,
    }
