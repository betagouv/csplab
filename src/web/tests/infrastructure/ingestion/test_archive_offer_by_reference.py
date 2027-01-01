from unittest.mock import MagicMock
from uuid import UUID

import pytest
from faker import Faker
from referentiel.exceptions.offer_errors import OfferDoesNotExist

from application.ingestion.interfaces.archive_offer_by_reference_input import (
    ArchiveOfferByReferenceInput,
)
from config.app_config import AppConfig
from domain.ingestion.exceptions.vector_deletion_error import VectorDeletionError
from infrastructure.di.ingestion.ingestion_container import IngestionContainer
from infrastructure.di.shared.shared_container import SharedContainer
from infrastructure.django_apps.commons.enums import ActorType
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.referentiel.models.offer import OfferStatus
from infrastructure.factories.referentiel.offer_django_factory import (
    OfferDjangoFactory,
)
from infrastructure.gateways.shared.logger import LoggerService
from infrastructure.mappers.offer_mapper import OfferMapper
from infrastructure.repositories.shared.postgres_offers_repository import (
    PostgresOffersRepository,
)

_mapper = OfferMapper()

fake = Faker()

REFERENCE = fake.bothify("REF-####")
SOURCE_ID = UUID(fake.uuid4())


@pytest.fixture
def offers_repository():
    return PostgresOffersRepository(LoggerService(), _mapper)


@pytest.fixture
def vector_repository():
    mock = MagicMock()
    mock.delete_vectorized_documents.return_value = {"deleted": 1, "errors": []}
    return mock


@pytest.fixture
def use_case(db, vector_repository):
    shared_container = SharedContainer()
    app_config = AppConfig.from_django_settings()
    logger_service = LoggerService()
    shared_container.app_config.override(app_config)
    shared_container.logger_service.override(logger_service)
    shared_container.vector_repository.override(vector_repository)
    shared_container.embedding_generator.override(MagicMock())

    container = IngestionContainer()
    container.app_config.override(app_config)
    container.logger_service.override(logger_service)
    container.shared_container.override(shared_container)
    return container.archive_offer_by_reference_usecase()


class TestArchiveOfferByReferenceUsecase:
    def test_archives_offer_by_reference(self, db, use_case, offers_repository):
        OfferDjangoFactory(reference=REFERENCE, source__source_id=SOURCE_ID)
        use_case.execute(
            ArchiveOfferByReferenceInput(reference=REFERENCE, source_id=SOURCE_ID)
        )
        offer = offers_repository.get_by_reference_and_source_id(REFERENCE, SOURCE_ID)
        assert offer.archived_at is not None

    def test_logs_a_single_system_action_when_archived_twice(self, db, use_case):
        offer = OfferDjangoFactory(reference=REFERENCE, source__source_id=SOURCE_ID)
        for _ in range(2):
            use_case.execute(
                ArchiveOfferByReferenceInput(reference=REFERENCE, source_id=SOURCE_ID)
            )

        log = AuditLogModel.objects.get(object_id=offer.id)
        assert (log.actor_id, log.actor_type) == (None, ActorType.SYSTEM)
        assert log.details == {"statut": "archivee", "ancien_statut": "publiee"}

    def test_draft_is_not_found_and_keeps_its_vectors(
        self, db, use_case, vector_repository
    ):
        offer = OfferDjangoFactory(
            reference=REFERENCE, source__source_id=SOURCE_ID, status=OfferStatus.DRAFT
        )

        with pytest.raises(OfferDoesNotExist):
            use_case.execute(
                ArchiveOfferByReferenceInput(reference=REFERENCE, source_id=SOURCE_ID)
            )

        offer.refresh_from_db()
        assert offer.status == OfferStatus.DRAFT
        vector_repository.delete_vectorized_documents.assert_not_called()

    def test_deletes_vectors_for_offer(self, db, use_case, vector_repository):
        offer = _mapper.to_domain(
            OfferDjangoFactory(reference=REFERENCE, source__source_id=SOURCE_ID)
        )
        use_case.execute(
            ArchiveOfferByReferenceInput(reference=REFERENCE, source_id=SOURCE_ID)
        )
        vector_repository.delete_vectorized_documents.assert_called_once_with(
            [offer.id]
        )

    def test_does_not_archive_offer_when_vector_deletion_fails(
        self, db, use_case, vector_repository, offers_repository
    ):
        offer = _mapper.to_domain(
            OfferDjangoFactory(reference=REFERENCE, source__source_id=SOURCE_ID)
        )
        error = ConnectionRefusedError("Connection refused")
        vector_repository.delete_vectorized_documents.return_value = {
            "deleted": 0,
            "errors": [
                {"entity_id": offer.id, "error": str(error), "exception": error}
            ],
        }
        with pytest.raises(VectorDeletionError):
            use_case.execute(
                ArchiveOfferByReferenceInput(reference=REFERENCE, source_id=SOURCE_ID)
            )
        offer = offers_repository.get_by_reference_and_source_id(REFERENCE, SOURCE_ID)
        assert offer.archived_at is None

    def test_raises_when_reference_not_found(self, db, use_case):
        with pytest.raises(OfferDoesNotExist):
            use_case.execute(
                ArchiveOfferByReferenceInput(
                    reference="unknown-ref", source_id=SOURCE_ID
                )
            )
