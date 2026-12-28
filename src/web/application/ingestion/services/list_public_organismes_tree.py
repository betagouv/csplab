from collections.abc import Sequence

from django.db.models import QuerySet
from referentiel.value_objects.verse import Verse

from application.ingestion.services.list_public_organismes import (
    PUBLIC_ORGANISME_REFERENTIELS,
)
from infrastructure.django_apps.recruteur.models.organisme import OrganismeModel


def list_public_organismes_tree(
    *,
    versants: Sequence[Verse] | None = None,
    siret: str | None = None,
    name: str | None = None,
    departments: Sequence[str] | None = None,
    referentiel: str | None = None,
    parent: OrganismeModel | None = None,
) -> QuerySet[OrganismeModel]:
    return (
        OrganismeModel.objects.actives()
        .by_referentiels(PUBLIC_ORGANISME_REFERENTIELS)
        .by_versants(versants)
        .by_partial_siret(siret)
        .search_name(name)
        .by_departments(departments)
        .by_referentiel(referentiel)
        .tree_order(PUBLIC_ORGANISME_REFERENTIELS)
        .descendants_of(parent)
    )
