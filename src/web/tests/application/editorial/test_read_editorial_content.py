import json
import logging
from datetime import UTC, datetime
from unittest.mock import patch
from uuid import UUID, uuid4

import pytest
from django.db import DatabaseError
from referentiel.entities.news import content_digest

from application.editorial.services.read_editorial_content import (
    read_editorial_content,
)
from infrastructure.django_apps.editorial.models import (
    EditorialContentModel,
    EditorialContentQuerySet,
    EditorialContentType,
)
from tests.utils.editorial_storage import EXAMPLES, news_file

NORMANDIE = UUID("0b8f6a52-3c1d-4e7f-9a24-5d6c7e8f9012")
MEBIBYTE = 1024 * 1024


def create_copy(news_id: UUID, payload: bytes) -> None:
    EditorialContentModel.objects.create(
        id=news_id,
        content_type=EditorialContentType.NEWS,
        digest=content_digest(payload),
        payload=payload,
        slug=json.loads(payload)["slug"],
        published_at=datetime.now(UTC),
    )


def copied() -> dict[UUID, bytes]:
    return {
        content.id: bytes(content.payload)
        for content in EditorialContentModel.objects.all()
    }


def levels(logs) -> list[int]:
    return [record.levelno for record in logs.records]


def test_first_read_copies_the_received_bytes(db, editorial_bucket, editorial_logs):
    files = {
        UUID(path.stem): path.read_bytes() for path in (EXAMPLES / "news").iterdir()
    }
    for news_id, content in files.items():
        editorial_bucket.put(f"news/{news_id}.json", content)
    editorial_bucket.put("manifest.json", (EXAMPLES / "manifest.json").read_bytes())

    read_editorial_content()

    assert copied() == files
    news = EditorialContentModel.objects.get(id=NORMANDIE)
    assert news.digest == content_digest(files[NORMANDIE])
    assert news.slug == "mois-de-l-innovation-publique-en-normandie"
    assert news.content_type == EditorialContentType.NEWS
    assert news.published_at == datetime(2026, 11, 2, 8, tzinfo=UTC)
    assert news.expires_at == datetime(2099, 11, 30, 23, tzinfo=UTC)
    assert levels(editorial_logs) == []


def test_next_read_applies_additions_changes_and_removals(db, editorial_bucket):
    removed, changed, added = uuid4(), uuid4(), uuid4()
    create_copy(removed, news_file(removed))
    create_copy(changed, news_file(changed, slug="avant"))
    before = EditorialContentModel.objects.get(id=changed)
    files = {
        changed: news_file(changed, slug="apres"),
        added: news_file(added),
    }
    editorial_bucket.publish(files)

    read_editorial_content()

    assert copied() == files
    after = EditorialContentModel.objects.get(id=changed)
    assert after.slug == "apres"
    assert after.digest == content_digest(files[changed])
    assert after.created_at == before.created_at
    assert after.updated_at > before.updated_at


def test_empty_manifest_empties_the_copy(db, editorial_bucket):
    news_id = uuid4()
    create_copy(news_id, news_file(news_id))
    editorial_bucket.publish({})

    read_editorial_content()

    assert copied() == {}


def test_unchanged_content_only_downloads_the_manifest(db, editorial_bucket):
    news_id = uuid4()
    content = news_file(news_id)
    create_copy(news_id, content)
    editorial_bucket.publish({news_id: content})

    read_editorial_content()

    assert editorial_bucket.requests == ["manifest.json"]
    assert copied() == {news_id: content}


@pytest.mark.parametrize(
    "manifest",
    [
        None,
        b"<html>",
        b'{"version": 2, "entries": []}',
        b'{"version": 1, "entries": []}' + b" " * MEBIBYTE,
    ],
    ids=["absent", "unreadable", "unknown-version", "too-big"],
)
def test_failed_manifest_keeps_the_copy(db, editorial_bucket, editorial_logs, manifest):
    news_id = uuid4()
    content = news_file(news_id)
    create_copy(news_id, content)
    if manifest is not None:
        editorial_bucket.put("manifest.json", manifest)

    read_editorial_content()

    assert copied() == {news_id: content}
    assert levels(editorial_logs) == [logging.ERROR]


@pytest.mark.parametrize(
    "fields",
    [
        None,
        {"title": ""},
        {"published_at": "0001-01-01T00:00:00+14:00"},
        {"version": 2},
        {"summary": "x" * MEBIBYTE},
    ],
    ids=["absent", "invalid", "date-out-of-range", "unknown-version", "too-big"],
)
def test_refused_news_keeps_its_copy_and_reads_the_others(
    db, editorial_bucket, editorial_logs, fields
):
    refused, other = uuid4(), uuid4()
    old_content = news_file(refused)
    create_copy(refused, old_content)
    files = {
        refused: news_file(refused, **(fields or {"title": "Nouveau"})),
        other: news_file(other),
    }
    editorial_bucket.publish(files)
    if fields is None:
        editorial_bucket.delete_file(f"news/{refused}.json")

    read_editorial_content()

    assert copied() == {refused: old_content, other: files[other]}
    assert levels(editorial_logs) == [logging.ERROR]


def test_news_with_another_digest_is_refused(db, editorial_bucket, editorial_logs):
    refused, other = uuid4(), uuid4()
    old_content = news_file(refused)
    create_copy(refused, old_content)
    other_content = news_file(other)
    editorial_bucket.put(f"news/{refused}.json", news_file(refused, title="Nouveau"))
    editorial_bucket.put(f"news/{other}.json", other_content)
    editorial_bucket.put_manifest(
        {refused: "0" * 64, other: content_digest(other_content)}
    )

    read_editorial_content()

    assert copied() == {refused: old_content, other: other_content}
    assert levels(editorial_logs) == [logging.ERROR]


@pytest.mark.parametrize(
    "status", [None, 408, 429, 503], ids=["cut", "408", "429", "503"]
)
def test_storage_lost_midway_keeps_the_copy(
    db, editorial_bucket, editorial_logs, status
):
    removed, first, lost, last = uuid4(), uuid4(), uuid4(), uuid4()
    old_content = news_file(removed)
    create_copy(removed, old_content)
    editorial_bucket.publish(
        {news_id: news_file(news_id) for news_id in (first, lost, last)}
    )
    editorial_bucket.fail(f"news/{lost}.json", status=status)

    read_editorial_content()

    assert copied() == {removed: old_content}
    assert f"news/{first}.json" in editorial_bucket.requests
    assert f"news/{last}.json" not in editorial_bucket.requests
    assert levels(editorial_logs) == [logging.ERROR]


def test_unreachable_storage_keeps_the_copy(db, editorial_bucket, editorial_logs):
    news_id = uuid4()
    content = news_file(news_id)
    create_copy(news_id, content)
    editorial_bucket.fail("manifest.json")

    read_editorial_content()

    assert copied() == {news_id: content}
    assert levels(editorial_logs) == [logging.ERROR]


def test_repeated_error_alerts_once(db, editorial_bucket, editorial_logs):
    news_id = uuid4()
    editorial_bucket.publish({news_id: news_file(news_id, version=2)})
    read_editorial_content()
    read_editorial_content()
    editorial_bucket.publish({news_id: news_file(news_id, version=3)})
    read_editorial_content()

    assert levels(editorial_logs) == [logging.ERROR, logging.WARNING, logging.ERROR]


def test_nothing_is_read_without_storage(db, editorial_logs):
    news_id = uuid4()
    content = news_file(news_id)
    create_copy(news_id, content)

    read_editorial_content()

    assert copied() == {news_id: content}
    assert levels(editorial_logs) == []


@patch.object(EditorialContentQuerySet, "bulk_create", side_effect=DatabaseError)
def test_failed_write_keeps_the_whole_copy(bulk_create, db, editorial_bucket):
    removed, added = uuid4(), uuid4()
    old_content = news_file(removed)
    create_copy(removed, old_content)
    editorial_bucket.publish({added: news_file(added)})

    with pytest.raises(DatabaseError):
        read_editorial_content()

    assert copied() == {removed: old_content}


def test_unknown_content_type_is_ignored(db, editorial_bucket, editorial_logs):
    editorial_bucket.put_manifest({uuid4(): "0" * 64}, content_type="territory")

    read_editorial_content()

    assert editorial_bucket.requests == ["manifest.json"]
    assert levels(editorial_logs) == []


def test_unknown_block_is_kept_in_the_copy(db, editorial_bucket, editorial_logs):
    news_id = uuid4()
    content = news_file(news_id, body=[{"type": "video", "url": "https://example.com"}])
    editorial_bucket.publish({news_id: content})

    read_editorial_content()

    assert copied() == {news_id: content}
    assert levels(editorial_logs) == []


def test_two_news_can_swap_their_slugs(db, editorial_bucket):
    first, second = uuid4(), uuid4()
    create_copy(first, news_file(first, slug="une"))
    create_copy(second, news_file(second, slug="deux"))
    editorial_bucket.publish(
        {first: news_file(first, slug="deux"), second: news_file(second, slug="une")}
    )

    read_editorial_content()

    assert dict(EditorialContentModel.objects.values_list("id", "slug")) == {
        first: "deux",
        second: "une",
    }
