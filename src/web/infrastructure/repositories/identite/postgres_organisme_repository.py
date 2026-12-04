import logging
from datetime import datetime
from uuid import UUID

from django.db import DatabaseError, transaction
from django.utils import timezone
from referentiel.entities.organisme import Organisme
from referentiel.types import IUpsertError, IUpsertResult

from domain.commons.errors.organisme_errors import (
    OrganismeSiretConflict,
)
from domain.identite.repositories.organisme_repository_interface import (
    IOrganismeRepository as IOrganismeIdentiteRepository,
)
from infrastructure.django_apps.recruteur.models.organisme import OrganismeModel
from infrastructure.mappers.organisme_identite_mapper import OrganismeIdentiteMapper

logger = logging.getLogger(__name__)

# Each referentiel is the reference for its versant: DILA for FPE, FINESS for
# FPH, GIPCDG for FPT. When two referentiels claim the same SIRET, the first
# one in this list wins. An organisme outside these referentiels (created
# manually) is never overridden.
REFERENTIEL_PRIORITY = ("DILA", "FINESS", "GIPCDG")


def takes_precedence_over(referentiel: str | None, other: str | None) -> bool:
    if referentiel not in REFERENTIEL_PRIORITY or other not in REFERENTIEL_PRIORITY:
        return False
    return REFERENTIEL_PRIORITY.index(referentiel) < REFERENTIEL_PRIORITY.index(other)


class PostgresOrganismeRepository(IOrganismeIdentiteRepository):
    def __init__(self) -> None:
        self._mapper_identite = OrganismeIdentiteMapper()

    def get_ids_by_referentiel_and_external_id(
        self, pairs: list[tuple[str, str]]
    ) -> dict[tuple[str, str], UUID]:
        models = OrganismeModel.objects.by_referentiel_and_external_id_pairs(
            pairs
        ).only("id", "referentiel", "external_id")
        return {
            (str(model.referentiel), str(model.external_id)): model.id
            for model in models
        }

    def upsert_batch(self, organismes: list[Organisme]) -> IUpsertResult:
        try:
            with transaction.atomic():
                existing_ids = set(
                    OrganismeModel.objects.filter(
                        id__in=[organisme.entity_id for organisme in organismes]
                    )
                    .select_for_update(of=("self",))
                    .values_list("id", flat=True)
                )

                organismes, replaced_by, errors = self._resolve_siret_conflicts(
                    organismes
                )
                organismes = self._reject_children_of_rejected(
                    organismes, errors, existing_ids
                )
                etapes_by_target = self._replace(replaced_by)

                new_models = []
                models_to_update = []
                for organisme in organismes:
                    model = self._mapper_identite.from_domain(organisme)
                    if organisme.entity_id in existing_ids:
                        model.updated_at = timezone.make_aware(datetime.now())
                        models_to_update.append(model)
                    else:
                        new_models.append(model)

                created = 0
                if new_models:
                    created = len(OrganismeModel.objects.bulk_create(new_models))

                updated = 0
                if models_to_update:
                    updated = OrganismeModel.objects.bulk_update(
                        models_to_update,
                        fields=[
                            "nom",
                            "versant",
                            "siret",
                            "parent_id",
                            "localisation",
                            "external_id",
                            "referentiel",
                            "millesime",
                            "gestion_ats",
                            "date_creation",
                            "date_derniere_activite",
                            "updated_at",
                        ],
                    )

                # Etapes are set once the target exists, without overriding its own.
                for target_id, etapes in etapes_by_target.items():
                    OrganismeModel.objects.filter(
                        id=target_id, etapes__isnull=True
                    ).update(etapes=etapes)

            for error in errors:
                if error["entity_id"] not in existing_ids:
                    error["entity_id"] = None
            return {"created": created, "updated": updated, "errors": errors}
        except Exception as e:
            raise DatabaseError(f"Database error during bulk upsert: {e}") from e

    def _resolve_siret_conflicts(
        self, organismes: list[Organisme]
    ) -> tuple[list[Organisme], dict[UUID, UUID], list[IUpsertError]]:
        holders = {
            model.siret: model
            for model in OrganismeModel.objects.holding_sirets(
                sirets=[str(organisme.siret) for organisme in organismes],
                excluding_ids=[organisme.entity_id for organisme in organismes],
            ).select_for_update(of=("self",))
        }

        kept = []
        replaced_by: dict[UUID, UUID] = {}
        errors: list[IUpsertError] = []
        for organisme in organismes:
            holder = holders.get(str(organisme.siret))
            if holder is None:
                kept.append(organisme)
            elif takes_precedence_over(organisme.referentiel, holder.referentiel):
                replaced_by[holder.id] = organisme.entity_id
                kept.append(organisme)
            else:
                conflict = OrganismeSiretConflict(organisme, holder)
                logger.warning(str(conflict))
                errors.append(
                    {
                        "entity_id": organisme.entity_id,
                        "error": str(conflict),
                        "exception": conflict,
                    }
                )

        return kept, replaced_by, errors

    @staticmethod
    def _reject_children_of_rejected(
        organismes: list[Organisme],
        errors: list[IUpsertError],
        existing_ids: set[UUID],
    ) -> list[Organisme]:
        missing_ids = {error["entity_id"] for error in errors} - existing_ids
        while children := [o for o in organismes if o.parent_id in missing_ids]:
            for child in children:
                message = (
                    f"parent de {child.referentiel} {child.external_id} "
                    "rejeté dans le même lot"
                )
                errors.append(
                    {
                        "entity_id": child.entity_id,
                        "error": message,
                        "exception": ValueError(message),
                    }
                )
                if child.entity_id not in existing_ids:
                    missing_ids.add(child.entity_id)
            child_ids = {child.entity_id for child in children}
            organismes = [o for o in organismes if o.entity_id not in child_ids]
        return organismes

    def _replace(self, replaced_by: dict[UUID, UUID]) -> dict[UUID, list]:
        etapes_by_target = {}
        for holder in OrganismeModel.objects.filter(id__in=replaced_by):
            target_id = replaced_by[holder.id]
            holder.move_dependents_to(target_id)
            if holder.etapes:
                etapes_by_target[target_id] = holder.etapes
            logger.info(
                "Organisme %s (%s %s) merged into %s, which takes SIRET %s",
                holder.id,
                holder.referentiel,
                holder.external_id,
                target_id,
                holder.siret,
            )
        OrganismeModel.objects.filter(id__in=replaced_by).delete()
        return etapes_by_target

    def get_by_referentiel_and_external_id_batch(
        self, pairs: list[tuple[str, str]]
    ) -> dict[tuple[str, str], Organisme]:
        models = OrganismeModel.objects.by_referentiel_and_external_id_pairs(
            pairs
        ).actives()
        return {
            (
                str(model.referentiel),
                str(model.external_id),
            ): self._mapper_identite.to_domain(model)
            for model in models
        }

    def supprimer_batch(self, organismes: list[Organisme]) -> int:
        if not organismes:
            return 0

        ids = [organisme.entity_id for organisme in organismes]
        return (
            OrganismeModel.objects.filter(id__in=ids)
            .actives()
            .update(supprime_le=timezone.now())
        )
