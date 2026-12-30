import json
from datetime import UTC, datetime
from uuid import uuid4

import factory
from factory.django import DjangoModelFactory
from referentiel.entities.news import content_digest

from infrastructure.django_apps.editorial.models import (
    EditorialContentModel,
    EditorialContentType,
)


def _payload(news) -> bytes:
    fields = {
        "version": 1,
        "content_type": "news",
        "id": str(news.id),
        "slug": news.slug,
        "title": f"Titre de {news.slug}",
        "badge": None,
        "summary": None,
        "image": None,
        "featured": False,
        "body": [],
        "external_url": None,
        "region": None,
        "published_at": news.published_at.isoformat(),
        "expires_at": news.expires_at and news.expires_at.isoformat(),
    }
    return json.dumps(fields | news.content).encode()


class NewsDjangoFactory(DjangoModelFactory):
    class Meta:
        model = EditorialContentModel

    class Params:
        content: dict = {}

    id = factory.LazyFunction(uuid4)
    content_type = EditorialContentType.NEWS
    slug = factory.Sequence(lambda n: f"actualite-{n}")
    published_at = datetime(2026, 11, 2, 8, tzinfo=UTC)
    expires_at = None
    payload = factory.LazyAttribute(_payload)
    digest = factory.LazyAttribute(lambda news: content_digest(news.payload))
