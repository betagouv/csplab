from dataclasses import dataclass
from uuid import uuid4

from django.db import transaction
from django.utils import timezone
from referentiel.value_objects.job_family_referential import JobFamilyReferential

from infrastructure.django_apps.referentiel.models.emploi_reference import (
    EmploiReferenceModel,
)
from infrastructure.django_apps.referentiel.models.metier import MetierModel
from infrastructure.external_gateways.dtos.ingres_emplois_reference_dtos import (
    IngresEmploiReference,
)
from infrastructure.external_gateways.ingres_emplois_reference_gateway import (
    fetch_emplois_reference,
)


class EmptyEmploisReferenceError(Exception):
    pass


@dataclass(frozen=True)
class EmploisReferenceImport:
    created: int
    updated: int
    archived: int
    unlinked_metiers: int


def import_emplois_reference() -> EmploisReferenceImport:
    return save_emplois_reference(fetch_emplois_reference())


@transaction.atomic
def save_emplois_reference(jobs: list[IngresEmploiReference]) -> EmploisReferenceImport:
    if not jobs:
        raise EmptyEmploisReferenceError("INGRES returned no emploi de référence")

    now = timezone.now()
    referential = JobFamilyReferential.RMFPV2
    existing = {
        job.code: job
        for job in EmploiReferenceModel.objects.by_referential(
            referential
        ).select_for_update()
    }

    to_create = []
    to_update = []
    for job in jobs:
        model = existing.get(job.identifiant)
        if model is None:
            model = EmploiReferenceModel(
                id=uuid4(), code=job.identifiant, job_family_referential=referential
            )
            to_create.append(model)
        else:
            to_update.append(model)
        model.label = job.label
        model.functional_area_code = job.functional_area_code
        model.archived_at = None
        model.updated_at = now

    EmploiReferenceModel.objects.bulk_create(to_create)
    EmploiReferenceModel.objects.bulk_update(
        to_update, ["label", "functional_area_code", "archived_at", "updated_at"]
    )
    archived = (
        EmploiReferenceModel.objects.by_referential(referential)
        .filter(archived_at__isnull=True)
        .exclude(code__in=[job.identifiant for job in jobs])
        .update(archived_at=now, updated_at=now)
    )
    MetierModel.objects.link_emplois_reference()

    return EmploisReferenceImport(
        created=len(to_create),
        updated=len(to_update),
        archived=archived,
        unlinked_metiers=MetierModel.objects.filter(
            emploi_reference__isnull=True
        ).count(),
    )
