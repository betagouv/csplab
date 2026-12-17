from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock

import pytest
from referentiel.value_objects.offer_nature import OfferNature
from referentiel.value_objects.verse import Verse

from application.pipelines.ingest_offer_pipeline import IngestOfferPipeline
from application.usecases.clean_raw_offer import CleanRawOfferUsecase
from application.usecases.publish_offer import PublishOfferUsecase
from application.usecases.save_raw_offer import SaveRawOfferUsecase
from domain.entities.offer import Offer
from domain.entities.raw_offer import RawOffer
from infrastructure.exceptions.exceptions import (
    ExternalApiError,
    TalentsoftOfferNotPublished,
)
from tests.conftest import SOURCE_ID, SOURCE_UUID

REFERENCE = "2024-OFFER-001"
RAW_OFFER = RawOffer(
    reference=REFERENCE,
    source_id=SOURCE_ID,
    data={"reference": REFERENCE},
)
CLEANED_OFFER = Offer(
    reference=REFERENCE,
    source_id=SOURCE_UUID,
    external_id=f"FPT-{REFERENCE}",
    title="Title",
    profile="Profile",
    mission="Mission",
    organization="Org",
    verse=Verse.FPT,
    category=None,
    offer_nature=OfferNature.TITULAIRE_CONTRACTUEL,
    offer_url=None,
    application_url=None,
    localisation=None,
    publication_date=datetime(2024, 1, 1, tzinfo=timezone.utc),
    end_publication_date=None,
    beginning_date=None,
    family_code="INF001",
)


@pytest.fixture
def mock_save_usecase():
    usecase = MagicMock(spec=SaveRawOfferUsecase)
    usecase.execute = AsyncMock(return_value=RAW_OFFER)
    return usecase


@pytest.fixture
def mock_clean_usecase():
    usecase = MagicMock(spec=CleanRawOfferUsecase)
    usecase.execute = MagicMock(return_value=CLEANED_OFFER)
    return usecase


@pytest.fixture
def mock_raw_offer_repository():
    repo = MagicMock()
    repo.mark_as_cleaned = AsyncMock()
    repo.mark_as_upserted = AsyncMock()
    repo.mark_as_publish_failed = AsyncMock()
    return repo


@pytest.fixture
def mock_publish_offer_usecase():
    usecase = MagicMock(spec=PublishOfferUsecase)
    usecase.execute = AsyncMock()
    return usecase


@pytest.fixture
def pipeline(
    mock_save_usecase, mock_clean_usecase, mock_raw_offer_repository
) -> IngestOfferPipeline:
    return IngestOfferPipeline(
        save_raw_offer=mock_save_usecase,
        clean_raw_offer=mock_clean_usecase,
        raw_offer_repository=mock_raw_offer_repository,
    )


@pytest.fixture
def pipeline_with_post(
    mock_save_usecase,
    mock_clean_usecase,
    mock_raw_offer_repository,
    mock_publish_offer_usecase,
) -> IngestOfferPipeline:
    return IngestOfferPipeline(
        save_raw_offer=mock_save_usecase,
        clean_raw_offer=mock_clean_usecase,
        raw_offer_repository=mock_raw_offer_repository,
        publish_offer=mock_publish_offer_usecase,
    )


@pytest.mark.asyncio
async def test_execute_calls_save_then_clean(
    pipeline, mock_save_usecase, mock_clean_usecase
):
    await pipeline.execute(reference=REFERENCE, source_id=SOURCE_ID)

    mock_save_usecase.execute.assert_awaited_once_with(REFERENCE, SOURCE_ID)
    mock_clean_usecase.execute.assert_called_once_with(RAW_OFFER)


@pytest.mark.asyncio
async def test_execute_marks_as_cleaned_on_success(
    pipeline, mock_clean_usecase, mock_raw_offer_repository
):
    await pipeline.execute(reference=REFERENCE, source_id=SOURCE_ID)

    mock_clean_usecase.execute.assert_called_once_with(RAW_OFFER)
    mock_raw_offer_repository.mark_as_cleaned.assert_awaited_once()
    call_args = mock_raw_offer_repository.mark_as_cleaned.call_args
    assert call_args[0][0] == REFERENCE
    assert call_args[0][1] == SOURCE_ID


@pytest.mark.asyncio
async def test_execute_propagates_save_error(
    pipeline, mock_save_usecase, mock_clean_usecase, mock_raw_offer_repository
):
    mock_save_usecase.execute.side_effect = ExternalApiError(
        message="API down", api_name="Talentsoft"
    )

    with pytest.raises(ExternalApiError):
        await pipeline.execute(reference=REFERENCE, source_id=SOURCE_ID)

    mock_clean_usecase.execute.assert_not_called()
    mock_raw_offer_repository.mark_as_cleaned.assert_not_called()


@pytest.mark.asyncio
async def test_execute_calls_publish_offer_after_clean(
    pipeline_with_post,
    mock_clean_usecase,
    mock_publish_offer_usecase,
):
    await pipeline_with_post.execute(reference=REFERENCE, source_id=SOURCE_ID)

    mock_publish_offer_usecase.execute.assert_awaited_once_with(CLEANED_OFFER)


@pytest.mark.asyncio
async def test_execute_marks_as_upserted_after_publish(
    pipeline_with_post, mock_raw_offer_repository, mock_publish_offer_usecase
):
    await pipeline_with_post.execute(reference=REFERENCE, source_id=SOURCE_ID)

    mock_raw_offer_repository.mark_as_upserted.assert_awaited_once()
    call_args = mock_raw_offer_repository.mark_as_upserted.call_args
    assert call_args[0][0] == REFERENCE
    assert call_args[0][1] == SOURCE_ID


@pytest.mark.asyncio
async def test_execute_does_not_record_error_when_publish_succeeds(
    pipeline_with_post, mock_raw_offer_repository
):
    await pipeline_with_post.execute(reference=REFERENCE, source_id=SOURCE_ID)

    mock_raw_offer_repository.mark_as_publish_failed.assert_not_called()


@pytest.mark.asyncio
async def test_execute_skips_publish_when_usecase_not_configured(
    pipeline, mock_publish_offer_usecase, mock_raw_offer_repository
):
    await pipeline.execute(reference=REFERENCE, source_id=SOURCE_ID)

    mock_raw_offer_repository.mark_as_upserted.assert_not_called()


@pytest.mark.asyncio
async def test_execute_raises_when_clean_fails(
    pipeline_with_post, mock_clean_usecase, mock_publish_offer_usecase
):
    mock_clean_usecase.execute.side_effect = ValueError("Bad data")

    with pytest.raises(ValueError):
        await pipeline_with_post.execute(reference=REFERENCE, source_id=SOURCE_ID)

    mock_publish_offer_usecase.execute.assert_not_called()


@pytest.mark.asyncio
async def test_execute_skips_an_offer_not_published_by_the_source(
    pipeline_with_post,
    mock_clean_usecase,
    mock_publish_offer_usecase,
    mock_raw_offer_repository,
):
    mock_clean_usecase.execute.side_effect = TalentsoftOfferNotPublished(
        REFERENCE, "STA"
    )

    await pipeline_with_post.execute(reference=REFERENCE, source_id=SOURCE_ID)

    mock_publish_offer_usecase.execute.assert_not_called()
    mock_raw_offer_repository.mark_as_cleaned.assert_not_called()
    mock_raw_offer_repository.mark_as_publish_failed.assert_not_called()


@pytest.mark.asyncio
async def test_execute_records_error_then_raises_when_publish_fails(
    pipeline_with_post, mock_publish_offer_usecase, mock_raw_offer_repository
):
    error = ExternalApiError("Code métier inconnu : ERMED008.", api_name="web")
    mock_publish_offer_usecase.execute.side_effect = error

    with pytest.raises(ExternalApiError):
        await pipeline_with_post.execute(reference=REFERENCE, source_id=SOURCE_ID)

    mock_raw_offer_repository.mark_as_publish_failed.assert_awaited_once_with(
        REFERENCE, SOURCE_ID, str(error)
    )
    mock_raw_offer_repository.mark_as_upserted.assert_not_called()
