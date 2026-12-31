import pytest
from referentiel.entities.news import News

from config.deposit_news_examples import IMAGES
from config.settings._storages import editorial_storages
from infrastructure.factories.editorial.news_django_factory import NewsDjangoFactory
from tests.utils.editorial_logs import (  # noqa: F401
    clear_reported_errors,
    editorial_logs,
)
from tests.utils.editorial_storage import (  # noqa: F401
    EXAMPLES,
    RUSTFS,
    editorial_bucket,
)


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


@pytest.fixture
def example_image() -> bytes:
    return next(IMAGES.glob("*.jpg")).read_bytes()


@pytest.fixture
def editorial_images_configured(settings) -> None:
    settings.STORAGES = {
        **settings.STORAGES,
        **editorial_storages(bucket_name="unused", region_name="us-east-1", **RUSTFS),
    }
