from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from infrastructure.django_apps.editorial.models import NewsModel

NOW = datetime(2026, 11, 2, 8, 0, tzinfo=UTC)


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
def test_online_excludes_expired_news(db, expires_at, is_online):
    NewsModel.objects.create(
        id=uuid4(),
        digest="0" * 64,
        payload=b"{}",
        slug="une-actualite",
        featured=False,
        published_at=NOW - timedelta(days=1),
        expires_at=expires_at,
    )

    assert NewsModel.objects.online(NOW).exists() is is_online
