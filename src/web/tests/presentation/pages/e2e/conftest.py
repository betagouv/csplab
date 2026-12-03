import pytest


@pytest.fixture(autouse=True)
def _database(transactional_db) -> None:
    pass


@pytest.fixture
def offers_url(live_server) -> str:
    return f"{live_server.url}/offres"
