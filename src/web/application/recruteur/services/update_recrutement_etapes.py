from collections.abc import Sequence
from uuid import UUID, uuid4

from django.db import transaction

from application.commons.services.log_action import AuditLogDetails, log_action
from application.identite.context_services.permission_service import (
    PermissionService,
)
from application.recruteur.context_services.authorized_actions import (
    set_etape_actions_of_recrutement,
)
from application.recruteur.errors.application_errors_recruteur import (
    RecrutementEtapeIncoherents,
)
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.errors.organisme_recruteur_errors import (
    ConfigurationEtapesInvalide,
)
from domain.recruteur.errors.recrutement_errors import (
    RecrutementInexistant,
    SupressionEtapeImpossible,
)
from domain.recruteur.etapes_rules import valider_sequence_etapes
from domain.recruteur.value_objects.categorie_etapes_recrutement import (
    CategorieEtapeRecrutement,
)
from domain.recruteur.value_objects.etape_data import EtapeData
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


def update_recrutement_etapes(
    *,
    organisme_id: UUID,
    recrutement_id: UUID,
    utilisateur: UserModel,
    etapes: Sequence[EtapeData],
) -> list[EtapeModel]:
    PermissionService().authorize(
        action=PermissionAction.UPDATE_RECRUTEMENT_ETAPES,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
        recrutement_id=recrutement_id,
    )
    valider_sequence_etapes(etapes)
    with transaction.atomic():
        try:
            recrutement = (
                RecrutementModel.objects.active_by_id(recrutement_id)
                .filter(organisme_id=organisme_id)
                .select_for_update(of=("self",), no_key=True)
                .get()
            )
        except RecrutementModel.DoesNotExist as error:
            raise RecrutementInexistant(recrutement_id) from error

        anciennes = etapes_ordonnees(
            recrutement, recrutement.etapes.with_nb_candidatures()
        )
        anciennes_par_id = {etape.id: etape for etape in anciennes}
        rang_ancien = {etape.id: rang for rang, etape in enumerate(anciennes)}
        anciens_noms = {etape.id: etape.nom for etape in anciennes}

        finales: list[EtapeModel] = []
        ajoutees: list[EtapeModel] = []
        renommees: list[EtapeModel] = []
        journal: list[tuple[UUID, AuditAction]] = []
        for rang, etape_data in enumerate(etapes):
            if etape_data.etape_uuid is None:
                etape = EtapeModel(
                    id=uuid4(),
                    recrutement=recrutement,
                    categorie=etape_data.categorie.value,
                    nom=etape_data.nom,
                )
                etape.nb_candidatures = 0  # type: ignore[attr-defined]
                ajoutees.append(etape)
                journal.append((etape.id, AuditAction.ETAPE_ADDED))
            else:
                etape = _etape_existante(
                    anciennes_par_id,
                    etape_uuid=etape_data.etape_uuid,
                    categorie=etape_data.categorie,
                    recrutement_id=recrutement_id,
                )
                if etape.nom != etape_data.nom:
                    etape.nom = etape_data.nom
                    renommees.append(etape)
                    journal.append((etape.id, AuditAction.ETAPE_RENAMED))
                if rang_ancien[etape.id] != rang:
                    journal.append((etape.id, AuditAction.ETAPE_REORDERED))
            finales.append(etape)

        conservees = {etape.id for etape in finales}
        supprimees = [etape for etape in anciennes if etape.id not in conservees]
        for etape in supprimees:
            nb_candidatures = etape.nb_candidatures  # type: ignore[attr-defined]
            if nb_candidatures:
                raise SupressionEtapeImpossible(
                    etape_id=etape.id, nombre_candidatures=nb_candidatures
                )
        journal += [(etape.id, AuditAction.ETAPE_DELETED) for etape in supprimees]

        EtapeModel.objects.filter(pk__in=[etape.pk for etape in supprimees]).delete()
        EtapeModel.objects.bulk_create(ajoutees)
        for etape in renommees:
            etape.save(update_fields=["nom", "updated_at"])
        recrutement.ordre_etapes = [str(etape.id) for etape in finales]
        recrutement.save(update_fields=["ordre_etapes", "updated_at"])

        noms = {etape.id: etape.nom for etape in [*anciennes, *finales]}
        for etape_id, event_name in journal:
            details: AuditLogDetails = {
                "type": AuditDetailType.ETAPE,
                "id": etape_id,
                "name": noms[etape_id],
            }
            if event_name == AuditAction.ETAPE_RENAMED:
                details["old_name"] = anciens_noms[etape_id]
            log_action(
                actor_id=utilisateur.username,
                actor_type=ActorType.AGENT,
                object_type=ObjectType.RECRUTEMENT,
                object_id=recrutement.pk,
                action=event_name,
                details=details,
            )
        log_action(
            actor_id=utilisateur.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.RECRUTEMENT,
            object_id=recrutement.pk,
            action=AuditAction.RECRUTEMENT_ETAPES_UPDATED,
        )
    set_etape_actions_of_recrutement(
        finales,
        organisme_id=organisme_id,
        recrutement_id=recrutement_id,
        utilisateur=utilisateur,
    )
    return finales


def _etape_existante(
    anciennes_par_id: dict[UUID, EtapeModel],
    *,
    etape_uuid: UUID,
    categorie: CategorieEtapeRecrutement,
    recrutement_id: UUID,
) -> EtapeModel:
    etape = anciennes_par_id.get(etape_uuid)
    if etape is None:
        raise RecrutementEtapeIncoherents(
            recrutement_id=recrutement_id, etape_id=etape_uuid
        )
    if etape.categorie != categorie.value:
        raise ConfigurationEtapesInvalide(
            "La catégorie d'une étape existante ne peut pas changer"
        )
    return etape
