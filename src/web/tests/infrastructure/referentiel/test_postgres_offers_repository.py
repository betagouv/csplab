from datetime import datetime, timezone

import pytest
from dateutil.relativedelta import relativedelta
from faker import Faker
from referentiel.entities.offer import Offer
from referentiel.exceptions.offer_errors import (
    MultipleOffersFoundForReference,
    OfferDoesNotExist,
)

from infrastructure.django_apps.referentiel.models.offer import OfferModel
from infrastructure.factories.referentiel.offer_django_factory import (
    OfferDjangoFactory,
)
from infrastructure.gateways.shared.logger import LoggerService
from infrastructure.mappers.offer_mapper import OfferMapper
from infrastructure.repositories.shared.postgres_offers_repository import (
    PostgresOffersRepository,
)

fake = Faker()
NOW = datetime.now(timezone.utc)
DAY_AGO = NOW - relativedelta(days=1)

_mapper = OfferMapper()


@pytest.fixture(name="repository")
def repository_fixture():
    return PostgresOffersRepository(LoggerService(), _mapper)


def _create_offers_with_two_localisations() -> list[OfferModel]:
    localisations = [
        {"area": "EU", "country": "FRA", "region": "28", "department": "14"},
        {"area": "EU", "country": "FRA", "region": "84", "department": "69"},
    ]
    return OfferDjangoFactory.create_batch(2, localisations=localisations)


class TestFindByIds:
    @pytest.mark.parametrize("ids", [[], [fake.uuid4()]])
    def test_empty_or_unknown_ids(self, db, repository, ids):
        assert repository.get_by_ids(ids) == []

    def test_return_correct_list_of_existing_ids(self, db, repository):
        offer = OfferDjangoFactory.create_batch(3)
        expected_ids = [offer[i].id for i in range(2)]

        results = repository.get_by_ids(expected_ids)

        assert {doc.id for doc in results} == set(expected_ids)
        for doc in results:
            assert isinstance(doc, Offer)

    def test_prefetches_localisations(self, db, repository, django_assert_num_queries):
        offers = _create_offers_with_two_localisations()

        with django_assert_num_queries(
            1  # select the offers
            + 1  # prefetch their localisations
        ):
            results = repository.get_by_ids([offer.id for offer in offers])

        assert [len(offer.localisations) for offer in results] == [2, 2]


def test_get_all_prefetches_localisations(db, repository, django_assert_num_queries):
    _create_offers_with_two_localisations()

    with django_assert_num_queries(
        1  # select the offers
        + 1  # prefetch their localisations
    ):
        results = repository.get_all()

    assert [len(offer.localisations) for offer in results] == [2, 2]


class TestGetByReference:
    def test_returns_offer_with_matching_reference(self, db, repository):
        offer = OfferDjangoFactory(reference="REF-1")
        OfferDjangoFactory(reference="REF-2")

        result = repository.get_by_reference("REF-1")

        assert result.id == offer.id

    def test_unknown_reference_raises(self, db, repository):
        with pytest.raises(OfferDoesNotExist):
            repository.get_by_reference("UNKNOWN")

    def test_multiple_offers_sharing_reference_raises(self, db, repository):
        OfferDjangoFactory(reference="REF-1")
        OfferDjangoFactory(reference="REF-1")

        with pytest.raises(MultipleOffersFoundForReference):
            repository.get_by_reference("REF-1")


class TestGetPendingProcessing:
    def test_excluded_items(self, db, repository):
        OfferDjangoFactory(archived_at=NOW)
        OfferDjangoFactory(processing=True)
        OfferDjangoFactory(processed_at=NOW, updated_at=DAY_AGO)

        assert repository.get_pending_processing() == []

    def test_get_pending_items_with_logical_lock(self, db, repository):
        never_processed = OfferDjangoFactory()
        updated_after_processed = OfferDjangoFactory(
            processed_at=DAY_AGO, updated_at=NOW
        )

        entities = repository.get_pending_processing()
        assert {e.id for e in entities} == {
            never_processed.id,
            updated_after_processed.id,
        }

        for entity in entities:
            assert isinstance(entity, Offer)
            assert entity.processing

    def test_limit(self, db, repository):
        OfferDjangoFactory.create_batch(2)

        entities = repository.get_pending_processing(limit=1)
        assert len(entities) == 1
        assert OfferModel.objects.filter(processing=True).count() == 1
        assert OfferModel.objects.filter(processing=False).count() == 1

    def test_prefetches_localisations(self, db, repository, django_assert_num_queries):
        _create_offers_with_two_localisations()

        with django_assert_num_queries(
            1  # savepoint of transaction.atomic
            + 1  # select the offers for update
            + 1  # mark them as processing
            + 1  # prefetch their localisations
            + 1  # release the savepoint
        ):
            entities = repository.get_pending_processing()

        assert [len(offer.localisations) for offer in entities] == [2, 2]


def test_mark_as_processed(db, repository):
    offers = [
        _mapper.to_domain(OfferDjangoFactory(processing=True)),
        _mapper.to_domain(OfferDjangoFactory(processing=False)),
    ]
    undesired_offer = _mapper.to_domain(OfferDjangoFactory(processing=True))

    count = repository.mark_as_processed(offers)
    assert count == len(offers)

    model_objects = OfferModel.objects.filter(
        processing=False, processed_at__isnull=False
    )
    assert set(model_objects.values_list("id", flat=True)) == {
        offer.id for offer in offers
    }

    undesired_model_objects = OfferModel.objects.get(
        processing=True, processed_at__isnull=True
    )
    assert undesired_model_objects.id == undesired_offer.id


def test_mark_as_pending(db, repository):
    offers = [
        _mapper.to_domain(OfferDjangoFactory(processing=True)),
        _mapper.to_domain(OfferDjangoFactory(processing=False)),
    ]
    undesired_offer = _mapper.to_domain(OfferDjangoFactory(processing=True))

    count = repository.mark_as_pending(offers)
    assert count == len(offers)

    model_objects = OfferModel.objects.filter(processing=False)
    assert set(model_objects.values_list("id", flat=True)) == {
        offer.id for offer in offers
    }

    undesired_model_objects = OfferModel.objects.get(processing=True)
    assert undesired_model_objects.id == undesired_offer.id
