import pytest
from referentiel.entities.news import News

from infrastructure.factories.editorial.news_django_factory import NewsDjangoFactory
from tests.utils.editorial_logs import (  # noqa: F401
    clear_reported_errors,
    editorial_logs,
)
from tests.utils.editorial_storage import EXAMPLES


@pytest.fixture
def example_news(db) -> None:
    for path in (EXAMPLES / "news").glob("*.json"):
        payload = path.read_bytes()
        news = News.model_validate_json(payload)
        NewsDjangoFactory(
            id=news.id,
            slug=news.slug,
            published_at=news.published_at,
            expires_at=news.expires_at,
            payload=payload,
        )
