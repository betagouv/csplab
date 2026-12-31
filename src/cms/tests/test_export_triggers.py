from http import HTTPStatus

import pytest
from django.urls import reverse
from django.utils import timezone

from news.models import News
from tests.test_news import ADD_URL, news_form

pytestmark = pytest.mark.django_db(transaction=True, serialized_rollback=True)

LIST_STORAGE = ("GET", "")


def news_url(name, news):
    return reverse(f"wagtailsnippets_news_news:{name}", args=[news.pk])


def publish(client, news=None, **fields):
    url = news_url("edit", news) if news else ADD_URL
    response = client.post(url, news_form(publish=True, **fields))
    assert response.status_code == HTTPStatus.FOUND
    return News.objects.get(slug=fields.get("slug", "un-titre"))


def titles(bucket):
    return [news.title for news in bucket.online()]


def test_published_news_is_exported(admin_client, editorial_bucket):
    publish(admin_client, title="Un titre")

    assert titles(editorial_bucket) == ["Un titre"]


@pytest.mark.parametrize("action", ["unpublish", "delete"])
def test_withdrawn_news_leaves_the_storage(admin_client, editorial_bucket, action):
    news = publish(admin_client)

    admin_client.post(news_url(action, news))

    assert editorial_bucket.manifest().entries == []
    assert editorial_bucket.keys("news/") == []


def test_bulk_deletion_exports_once(admin_client, editorial_bucket, caplog):
    news = [publish(admin_client, slug=slug) for slug in ("premiere", "seconde")]
    editorial_bucket.failure = LIST_STORAGE
    bulk_delete = reverse("wagtail_bulk_action", args=["news", "news", "delete"])

    admin_client.post(f"{bulk_delete}?{'&'.join(f'id={item.pk}' for item in news)}")

    assert not News.objects.exists()
    assert [record.message for record in caplog.records] == ["News export failed"]


def test_old_version_is_exported_once_published(admin_client, editorial_bucket):
    news = publish(admin_client, title="Première version")
    old_version = news.live_revision_id
    publish(admin_client, news, title="Seconde version")
    assert titles(editorial_bucket) == ["Seconde version"]

    publish(admin_client, news, title="Première version", revision=old_version)

    assert titles(editorial_bucket) == ["Première version"]


@pytest.mark.parametrize(
    "change",
    [{}, {"publish": True, "go_live_at": "2099-01-01 10:00"}],
    ids=["draft", "scheduled"],
)
def test_unpublished_change_is_not_exported(admin_client, editorial_bucket, change):
    news = publish(admin_client, title="En ligne")
    editorial_bucket.writes = []

    admin_client.post(news_url("edit", news), news_form(title="À venir", **change))

    assert news.revisions.count() > 1
    assert editorial_bucket.writes == []
    assert titles(editorial_bucket) == ["En ligne"]


def test_storage_failure_does_not_block_publication(
    admin_client, editorial_bucket, caplog
):
    editorial_bucket.failure = LIST_STORAGE

    news = publish(admin_client)

    assert news.live
    [record] = caplog.records
    assert (record.name, record.levelname) == ("news.apps", "ERROR")
    assert "503" in caplog.text


def test_log_names_the_faulty_news_without_its_content(
    admin_client, editorial_bucket, caplog
):
    faulty = News.objects.create(
        title="Faute",
        slug="secret é",
        live=True,
        first_published_at=timezone.now(),
    )

    publish(admin_client)

    assert f"NewsNotExportable: {faulty.pk} ValidationError" in caplog.text
    assert "secret" not in caplog.text
