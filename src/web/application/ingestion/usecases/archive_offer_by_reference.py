from ddd.usecase_interface import IUsecase
from django.db import transaction
from referentiel.exceptions.offer_errors import OfferDoesNotExist

from application.ingestion.interfaces.archive_offer_by_reference_input import (
    ArchiveOfferByReferenceInput,
)
from application.recruteur.services.change_offre_status import change_offre_status
from domain.identite.repositories.utilisateur_repository_interface import (
    IUtilisateurRepository,
)
from domain.ingestion.exceptions.source_authorization_error import (
    SourceAuthorizationError,
)
from domain.ingestion.exceptions.vector_deletion_error import VectorDeletionError
from domain.ingestion.repositories.ingestion_offers_repository_interface import (
    IIngestionOffersRepository,
)
from domain.ingestion.repositories.user_source_repository_interface import (
    IUserSourceRepository,
)
from domain.ingestion.repositories.vector_repository_interface import IVectorRepository
from domain.recruteur.errors.offre_errors import OffreTransitionRefused
from infrastructure.django_apps.referentiel.models.offer import OfferStatus


class ArchiveOfferByReferenceUsecase(IUsecase[ArchiveOfferByReferenceInput, None]):
    def __init__(
        self,
        offers_repository: IIngestionOffersRepository,
        vector_repository: IVectorRepository,
        user_source_repository: IUserSourceRepository,
        utilisateur_repository: IUtilisateurRepository,
    ) -> None:
        self.offers_repository = offers_repository
        self.vector_repository = vector_repository
        self.user_source_repository = user_source_repository
        self.utilisateur_repository = utilisateur_repository

    def execute(self, input_data: ArchiveOfferByReferenceInput) -> None:
        if input_data.utilisateur_username is not None:
            utilisateur = self.utilisateur_repository.get_by_username(
                input_data.utilisateur_username
            )
            allowed = self.user_source_repository.get_allowed_source_ids(
                utilisateur, {input_data.source_id}
            )
            if not allowed:
                raise SourceAuthorizationError({input_data.source_id})

        offer = self.offers_repository.get_by_reference_and_source_id(
            input_data.reference, input_data.source_id
        )
        with transaction.atomic():
            try:
                change_offre_status(
                    offre_id=offer.id,
                    status=OfferStatus.ARCHIVED,
                    actor_id=input_data.utilisateur_username,
                )
            except OffreTransitionRefused as error:
                if error.old_status != OfferStatus.ARCHIVED:
                    raise OfferDoesNotExist(input_data.reference) from error
            result = self.vector_repository.delete_vectorized_documents([offer.id])
            if result["errors"]:
                raise VectorDeletionError(
                    [error["entity_id"] for error in result["errors"]]
                )
