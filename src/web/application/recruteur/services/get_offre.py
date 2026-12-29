from uuid import UUID

from application.identite.context_services.permission_service import (
    PermissionService,
)
from application.recruteur.context_services.authorized_actions import (
    set_offre_actions,
)
from application.recruteur.errors.application_errors_recruteur import OffreNotFound
from domain.identite.value_objects.permission_action import PermissionAction
from infrastructure.django_apps.referentiel.models.offer import OfferModel
from infrastructure.django_apps.users.models import UserModel


def get_offre(
    *, organisme_id: UUID, offre_id: UUID, utilisateur: UserModel
) -> OfferModel:
    PermissionService().authorize(
        action=PermissionAction.GET_OFFRE,
        utilisateur=utilisateur,
        organisme_id=organisme_id,
    )

    try:
        offre = (
            OfferModel.objects.by_organisme(organisme_id)
            .with_source()
            .with_metier_libelle()
            .with_candidatures_total()
            .get(pk=offre_id)
        )
    except OfferModel.DoesNotExist as error:
        raise OffreNotFound(offre_id) from error
    set_offre_actions([offre], organisme_id=organisme_id, utilisateur=utilisateur)
    return offre
