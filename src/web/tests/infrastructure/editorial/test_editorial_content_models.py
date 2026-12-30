from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from infrastructure.django_apps.editorial.models import (
    EditorialContentModel,
    EditorialContentType,
)

NOW = datetime(2026, 11, 2, 8, 0, tzinfo=UTC)


def create_content(content_type: str, expires_at: datetime | None = None):
    return EditorialContentModel.objects.create(
        id=uuid4(),
        content_type=content_type,
        digest="0" * 64,
        payload=b"{}",
        slug="un-contenu",
        published_at=NOW - timedelta(days=1),
        expires_at=expires_at,
    )


@pytest.mark.parametrize(
    ("expires_at", "is_online"),
    [
        (None, True),
        (NOW + timedelta(seconds=1), True),
        (NOW, False),
        (NOW - timedelta(seconds=1), False),
    ],
    ids=["no-expiry", "future", "now", "past"],
)
def test_online_excludes_expired_content(db, expires_at, is_online):
    create_content(EditorialContentType.NEWS, expires_at)

    assert EditorialContentModel.objects.online(NOW).exists() is is_online


def test_of_type_only_returns_this_type(db):
    news = create_content(EditorialContentType.NEWS)
    create_content("other")

    assert list(EditorialContentModel.objects.of_type(EditorialContentType.NEWS)) == [
        news
    ]
