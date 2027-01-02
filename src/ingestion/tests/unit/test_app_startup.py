from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from api.main import create_app


@patch("api.main.gc.freeze")
@patch("api.main.create_container")
def test_startup_freezes_objects_once_sources_are_loaded(
    mock_create_container, mock_freeze
):
    container = mock_create_container.return_value
    load_sources = AsyncMock(side_effect=lambda: mock_freeze.assert_not_called())
    container.load_sources_usecase.return_value.execute = load_sources
    container.http_client.return_value.aclose = AsyncMock()

    with TestClient(create_app()):
        load_sources.assert_awaited_once()
        mock_freeze.assert_called_once_with()
