from django.db.models import QuerySet

from application.ingestion.services.list_public_organismes import (
    PUBLIC_ORGANISME_REFERENTIELS,
)
from infrastructure.django_apps.recruteur.models.organisme import OrganismeModel


def list_public_parent_organismes() -> QuerySet[OrganismeModel]:
    return (
        OrganismeModel.objects.actives()
        .by_referentiels(PUBLIC_ORGANISME_REFERENTIELS)
        .with_children()
        .stable_order()
    )
