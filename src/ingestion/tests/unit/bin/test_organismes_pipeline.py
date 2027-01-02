from contextlib import nullcontext
from unittest.mock import AsyncMock, MagicMock, call, patch

import pytest

from application.usecases.import_organismes import ImportOrganismesResult
from bin.organismes_pipeline import MAX_ATTEMPTS, _run
from domain.value_objects.organisme_referentiel import OrganismeReferentiel


def _make_container():
    container = MagicMock()
    container.clean_raw_organismes_usecase.return_value.execute = AsyncMock(
        return_value=[]
    )
    container.publish_organismes_usecase.return_value.execute = AsyncMock()
    return container


def _make_import_usecase(referentiel: OrganismeReferentiel | None):
    usecase = MagicMock()
    usecase.execute = AsyncMock(
        return_value=ImportOrganismesResult(
            referentiel=referentiel,
            millesime="millesime",
            total_imported=0,
            total_deleted=0,
        )
    )
    return usecase


@pytest.mark.asyncio
@patch("bin.organismes_pipeline.import_organismes_usecase_for")
@patch("bin.organismes_pipeline.create_container")
async def test_run_with_referentiel_only_imports_that_referentiel(
    mock_create_container, mock_import_organismes_usecase_for
):
    container = _make_container()
    mock_create_container.return_value = container
    use_case = _make_import_usecase(OrganismeReferentiel.DILA)
    mock_import_organismes_usecase_for.return_value = use_case

    await _run(OrganismeReferentiel.DILA)

    mock_import_organismes_usecase_for.assert_called_once_with(
        container, OrganismeReferentiel.DILA
    )
    use_case.execute.assert_awaited_once()


@pytest.mark.asyncio
@patch("bin.organismes_pipeline.import_organismes_usecase_for")
@patch("bin.organismes_pipeline.create_container")
async def test_run_without_referentiel_imports_all_referentiels(
    mock_create_container, mock_import_organismes_usecase_for
):
    container = _make_container()
    mock_create_container.return_value = container
    mock_import_organismes_usecase_for.return_value = _make_import_usecase(None)

    await _run(None)

    assert mock_import_organismes_usecase_for.call_args_list == [
        call(container, referentiel) for referentiel in OrganismeReferentiel
    ]


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("failures", "expected_order"),
    [
        (1, ["FINESS", "FINESS", "GIPCDG", "DILA"]),
        (MAX_ATTEMPTS, ["FINESS"] * MAX_ATTEMPTS),
    ],
)
@patch("bin.organismes_pipeline.asyncio.sleep", new_callable=AsyncMock)
@patch("bin.organismes_pipeline.import_organismes_usecase_for")
@patch("bin.organismes_pipeline.create_container")
async def test_run_retries_a_failed_referentiel_before_the_next_ones(
    mock_create_container,
    mock_import_organismes_usecase_for,
    _sleep,
    failures,
    expected_order,
):
    mock_create_container.return_value = _make_container()
    mock_import_organismes_usecase_for.side_effect = [
        RuntimeError("FINESS unavailable")
    ] * failures + [_make_import_usecase(r) for r in OrganismeReferentiel]

    with (
        pytest.raises(RuntimeError, match="FINESS unavailable")
        if failures == MAX_ATTEMPTS
        else nullcontext()
    ):
        await _run(None)

    assert [
        c.args[1] for c in mock_import_organismes_usecase_for.call_args_list
    ] == expected_order
