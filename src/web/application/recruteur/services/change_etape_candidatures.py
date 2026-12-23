import logging
from collections.abc import Sequence
from datetime import datetime, timezone
from uuid import UUID

from django.db import transaction

from application.commons.services.log_action import AuditLogDetails, log_action
from application.identite.context_services.permission_service import (
    PermissionService,
)
from application.recruteur.errors.application_errors_recruteur import (
    CandidatureInaccessible,
)
from domain.identite.value_objects.permission_action import PermissionAction
from domain.recruteur.errors.recrutement_errors import (
    MotifRefusRequis,
    RecrutementEtapeInexistante,
    RecrutementInexistant,
)
from infrastructure.django_apps.candidate.models.candidature import CandidatureModel
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    AuditDetailType,
    ObjectType,
)
from infrastructure.django_apps.recruteur.enums.motif_refus import MotifRefus
from infrastructure.django_apps.recruteur.models.etape import etapes_ordonnees
from infrastructure.django_apps.recruteur.models.recrutement import RecrutementModel
from infrastructure.django_apps.users.models import UserModel

logger = logging.getLogger(__name__)


def change_etape_candidatures(
    *,
    organisme_id: UUID,
    recrutement_id: UUID,
    utilisateur: UserModel,
    etape_cible_id: UUID,
    candidature_ids: Sequence[UUID],
    motif_refus: MotifRefus | None = None,
) -> tuple[list[UUID], list[tuple[UUID, CandidatureInaccessible]]]:
    PermissionService().authorize(
        action=PermissionAction.CHANGE_ETAPE_CANDIDATURES,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
        recrutement_id=recrutement_id,
    )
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

        reussites_depart = dict(
            CandidatureModel.objects.for_etape_change(
                recrutement.pk, candidature_ids
            ).values_list("id", "etape_id")
        )
        reussites = list(reussites_depart)
        trouvees = set(reussites)
        echecs = [
            (candidature_id, CandidatureInaccessible())
            for candidature_id in dict.fromkeys(candidature_ids)
            if candidature_id not in trouvees
        ]
        for candidature_id, _ in echecs:
            logger.info(
                "Candidature %s inaccessible : absente du recrutement %s",
                candidature_id,
                recrutement.pk,
            )

        etapes = {etape.id: etape for etape in recrutement.etapes.all()}
        etape_cible = next(
            (
                etape
                for etape in etapes_ordonnees(recrutement, etapes.values())
                if etape.id == etape_cible_id
            ),
            None,
        )
        if etape_cible is None:
            raise RecrutementEtapeInexistante(
                etape_id=etape_cible_id, recrutement_id=recrutement_id
            )
        if etape_cible.motif_refus_required and not motif_refus:
            raise MotifRefusRequis(etape_id=etape_cible_id)

        now = datetime.now(tz=timezone.utc)
        CandidatureModel.objects.filter(pk__in=reussites).update(
            etape_id=etape_cible_id,
            motif_refus=motif_refus,
            updated_at=now,
            updated_by_recruteur=now,
        )

        for candidature_id, etape_depart_id in reussites_depart.items():
            details: AuditLogDetails = {
                "type": AuditDetailType.ETAPE,
                "id": etape_cible_id,
                "name": etape_cible.nom,
                "old_id": etape_depart_id,
                "old_name": etapes[etape_depart_id].nom,
            }
            if motif_refus:
                details["rejection_reason"] = motif_refus
            log_action(
                actor_id=utilisateur.username,
                actor_type=ActorType.AGENT,
                object_type=ObjectType.CANDIDATURE,
                object_id=candidature_id,
                action=AuditAction.CANDIDATURE_ETAPE_CHANGED,
                details=details,
            )
        if reussites:
            log_action(
                actor_id=utilisateur.username,
                actor_type=ActorType.AGENT,
                object_type=ObjectType.RECRUTEMENT,
                object_id=recrutement.pk,
                action=AuditAction.CANDIDATURES_ETAPE_CHANGED,
                details={
                    "type": AuditDetailType.ETAPE,
                    "id": etape_cible_id,
                    "name": etape_cible.nom,
                },
            )
    return reussites, echecs
