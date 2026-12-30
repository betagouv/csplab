import logging
from uuid import UUID

from ddd.domain_errors import DomainError
from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from pydantic import ValidationError
from referentiel.entities.news import Manifest, News, content_digest

from config.logger_names import LoggerName
from infrastructure.django_apps.editorial.models import NewsModel
from infrastructure.external_gateways.editorial_storage import (
    EditorialFileRefused,
    EditorialStorageUnavailable,
    read_editorial_file,
)

logger = logging.getLogger(LoggerName.EDITORIAL.value)

REPEATED_ERROR_DELAY_SECONDS = 24 * 60 * 60
REFUSALS = (EditorialFileRefused, ValidationError, DomainError, OverflowError)


def _report(key: str, message: str, *args: object) -> None:
    is_new = cache.add(
        f"editorial:error:{key}", True, timeout=REPEATED_ERROR_DELAY_SECONDS
    )
    logger.log(logging.ERROR if is_new else logging.WARNING, message, *args)


def _reason(error: Exception) -> str:
    if isinstance(error, ValidationError):
        return ", ".join(
            f"{'.'.join(map(str, detail['loc']))} {detail['type']}"
            for detail in error.errors()
        )
    return str(error)


def _read_manifest() -> dict[UUID, str]:
    manifest = Manifest.model_validate_json(read_editorial_file("manifest.json"))
    return {
        entry.id: entry.digest
        for entry in manifest.entries
        if entry.content_type == "news"
    }


def _read_one(news_id: UUID, digest: str) -> NewsModel:
    payload = read_editorial_file(f"news/{news_id}.json")
    if content_digest(payload) != digest:
        raise EditorialFileRefused("digest differs from the manifest")
    news = News.model_validate_json(payload)
    return NewsModel(
        id=news_id,
        digest=digest,
        payload=payload,
        slug=news.slug,
        featured=news.featured,
        published_at=news.published_at,
        expires_at=news.expires_at,
    )


def _read_changed(digests: dict[UUID, str]) -> list[NewsModel]:
    known = dict(NewsModel.objects.values_list("id", "digest"))
    received = []
    for news_id, digest in digests.items():
        if known.get(news_id) == digest:
            continue
        try:
            received.append(_read_one(news_id, digest))
        except REFUSALS as error:
            _report(
                f"news:{news_id}:{digest}",
                "News %s refused: %s",
                news_id,
                _reason(error),
            )
    return received


def read_news() -> None:
    if "editorial" not in settings.STORAGES:
        return
    try:
        digests = _read_manifest()
        received = _read_changed(digests)
    except EditorialStorageUnavailable as error:
        _report("storage", "Editorial storage unavailable: %s", error)
        return
    except REFUSALS as error:
        _report(
            f"manifest:{type(error).__name__}",
            "Editorial manifest refused: %s",
            _reason(error),
        )
        return
    with transaction.atomic():
        NewsModel.objects.exclude(id__in=digests).delete()
        NewsModel.objects.bulk_create(
            received,
            update_conflicts=True,
            unique_fields=["id"],
            update_fields=[
                "digest",
                "payload",
                "slug",
                "featured",
                "published_at",
                "expires_at",
                "updated_at",
            ],
        )
