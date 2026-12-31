from uuid import UUID

from django.conf import settings
from django.core.cache import cache
from redis.exceptions import RedisError
from referentiel.entities.news import News

from application.editorial.errors.application_errors_editorial import NewsImageNotFound
from application.editorial.services.list_online_news import list_online_news
from application.editorial.services.news_copy import read_copy
from application.editorial.services.refusals import report_refusal
from infrastructure.external_gateways.editorial_storage import (
    EditorialFileRefused,
    EditorialStorageUnavailable,
    read_editorial_image,
)

PAUSE_KEY = "editorial:images:paused"
PAUSE_SECONDS = 60


def can_show_images() -> bool:
    if "editorial_images" not in settings.STORAGES:
        return False
    try:
        return not cache.get(PAUSE_KEY)
    except RedisError:
        return False


def _image_names(news: News) -> set[str]:
    images = [
        news.image,
        *(block.image for block in news.body if block.type == "image"),
    ]
    return {image.name for image in images if image}


def get_online_image(news_id: UUID, name: str) -> bytes:
    online = list_online_news().filter(id=news_id).first()
    news = read_copy(online) if online else None
    if news is None or name not in _image_names(news) or not can_show_images():
        raise NewsImageNotFound(name)
    try:
        return read_editorial_image(name)
    except EditorialStorageUnavailable as error:
        cache.set(PAUSE_KEY, True, timeout=PAUSE_SECONDS)
        report_refusal("storage", "Editorial storage unavailable: %s", error)
        raise NewsImageNotFound(name) from error
    except EditorialFileRefused as error:
        report_refusal(
            f"image:{name}", "Image %s of news %s refused: %s", name, news_id, error
        )
        raise NewsImageNotFound(name) from error
