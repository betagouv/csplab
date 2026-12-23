from uuid import UUID, uuid4

from django.db import transaction

from application.commons.services.log_action import log_action
from application.identite.context_services.permission_service import (
    PermissionService,
)
from application.recruteur.context_services.authorized_actions import (
    set_etape_actions_of_recrutement,
)
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.errors.recrutement_errors import (
    RecrutementInexistant,
    SupressionEtapeImpossible,
)
from domain.recruteur.value_objects.categorie_etapes_recrutement import (
    CategorieEtapeRecrutement,
)
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditDetailType,
    ObjectType,
)
from infrastructure.django_apps.recruteur.models.etape import (
    EtapeModel,
    etapes_ordonnees,
)
from infrastructure.django_apps.recruteur.models.recrutement import RecrutementModel
from infrastructure.django_apps.users.models import UserModel


def initialize_recrutement_etapes(
    *, organisme_id: UUID, recrutement_id: UUID, utilisateur: UserModel
) -> list[EtapeModel]:
    PermissionService().authorize(
        action=PermissionAction.INIT_RECRUTEMENT_ETAPES,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
        recrutement_id=recrutement_id,
    )
    with transaction.atomic():
        try:
            recrutement = (
                RecrutementModel.objects.active_by_id(recrutement_id)
                .filter(organisme_id=organisme_id)
                .with_organisme()
                .select_for_update(of=("self",), no_key=True)
                .get()
            )
        except RecrutementModel.DoesNotExist as error:
            raise RecrutementInexistant(recrutement_id) from error

        anciennes = etapes_ordonnees(
            recrutement, recrutement.etapes.with_nb_candidatures()
        )
        for etape in anciennes:
            nb_candidatures = etape.nb_candidatures  # type: ignore[attr-defined]
            if nb_candidatures:
                raise SupressionEtapeImpossible(
                    etape_id=etape.id, nombre_candidatures=nb_candidatures
                )
        recrutement.etapes.filter(pk__in=[etape.pk for etape in anciennes]).delete()
        nouvelles = EtapeModel.objects.bulk_create(
            EtapeModel(
                id=uuid4(),
                recrutement=recrutement,
                categorie=CategorieEtapeRecrutement(etape["categorie"]).value,
                nom=etape["nom"],
            )
            for etape in recrutement.organisme.etapes or []
        )
        recrutement.ordre_etapes = [str(etape.id) for etape in nouvelles]
        recrutement.save(update_fields=["ordre_etapes", "updated_at"])

        for etape, event_name in [
            *((etape, AuditAction.ETAPE_DELETED) for etape in anciennes),
            *((etape, AuditAction.ETAPE_ADDED) for etape in nouvelles),
        ]:
            log_action(
                actor_id=utilisateur.username,
                actor_type=ActorType.AGENT,
                object_type=ObjectType.RECRUTEMENT,
                object_id=recrutement.pk,
                action=event_name,
                details={
                    "type": AuditDetailType.ETAPE,
                    "id": etape.id,
                    "name": etape.nom,
                },
            )
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.RECRUTEMENT,
            object_id=recrutement.pk,
            action=AuditAction.RECRUTEMENT_ETAPES_RESET,
        )
    for etape in nouvelles:
        etape.nb_candidatures = 0  # type: ignore[attr-defined]
    set_etape_actions_of_recrutement(
        nouvelles,
        organisme_id=organisme_id,
        recrutement_id=recrutement_id,
        utilisateur=utilisateur,
    )
    return nouvelles
