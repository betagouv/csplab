from uuid import UUID

from application.identite.context_services.permission_service import (
    PermissionService,
)
from domain.identite.value_objects.permission_action import PermissionAction
from infrastructure.django_apps.referentiel.models.offer import (
    OfferModel,
    OfferQuerySet,
    OfferStatus,
)
from infrastructure.django_apps.users.models import UserModel

DEFAULT_SORTS = {
    OfferStatus.DRAFT: "-activite",
    OfferStatus.PUBLISHED: "fin_publication",
    OfferStatus.UNPUBLISHED: "-depublication",
    OfferStatus.ARCHIVED: "-activite",
}


def list_draft_offres(
    *, organisme_id: UUID, utilisateur: UserModel, sort: str | None = None
) -> OfferQuerySet:
    PermissionService().authorize(
        action=PermissionAction.LIST_OFFRES,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
    )
    return (
        OfferModel.objects.by_organisme(organisme_id)
        .by_status(OfferStatus.DRAFT)
        .without_long_fields()
        .with_localisations()
        .with_source()
        .with_responsables()
        .sorted_by(sort or DEFAULT_SORTS[OfferStatus.DRAFT])
    )


def list_offres(
    *,
    organisme_id: UUID,
    utilisateur: UserModel,
    status: OfferStatus,
    sort: str | None = None,
) -> OfferQuerySet:
    PermissionService().authorize(
        action=PermissionAction.LIST_OFFRES,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
    )
    return (
        OfferModel.objects.by_organisme(organisme_id)
        .by_status(status)
        .without_long_fields()
        .with_localisations()
        .with_source()
        .with_responsables()
        .with_candidatures_total()
        .sorted_by(sort or DEFAULT_SORTS[status])
    )


def count_offres(*, organisme_id: UUID) -> dict[str, int]:
    return OfferModel.objects.by_organisme(organisme_id).status_counts()
