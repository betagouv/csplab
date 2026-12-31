from datetime import timedelta
from hashlib import sha256
from io import BytesIO
from threading import Event, Thread, current_thread
from traceback import format_exception

import pytest
from botocore.exceptions import ClientError
from django.core.files.base import ContentFile
from django.core.management import CommandError, call_command
from django.db import connections
from django.utils import timezone
from PIL import Image as PillowImage
from wagtail.images.models import Image

import news.export
from news.export import NewsNotExportable, export_news
from news.models import News


def online_news(slug="un-titre", **fields):
    defaults = {"title": "Un titre", "first_published_at": timezone.now()}
    return News.objects.create(slug=slug, live=True, **{**defaults, **fields})


def image_block(image, alt_text="", decorative=False):
    value = {"image": image, "alt_text": alt_text, "decorative": decorative}
    return ("image", value)


def photo(width, height):
    exif = PillowImage.Exif()
    exif[0x010F] = "APPAREIL"
    file = ContentFile(b"", name="photo.jpg")
    PillowImage.new("RGB", (width, height)).save(file, "JPEG", exif=exif)
    return Image.objects.create(title="photo", file=file)


def test_complete_news_is_exported_as_the_contract_expects(editorial_bucket, image):
    published_at = timezone.now() - timedelta(days=3)
    expire_at = timezone.now() + timedelta(days=30)
    news = online_news(
        title="Été à Évry",
        badge="Événement",
        summary="Un chapô",
        featured=True,
        external_url="https://example.com/evenement",
        region="28",
        first_published_at=published_at,
        last_published_at=timezone.now(),
        expire_at=expire_at,
        image=[image_block(image, "Une façade")],
        body=[
            ("heading", "Au programme"),
            ("paragraph", "<p>Des <b>ateliers</b></p>"),
            image_block(image, decorative=True),
            ("link", {"label": "Voir", "url": "https://example.com/voir"}),
        ],
    )

    export_news()

    [exported] = editorial_bucket.online()
    content = exported.model_dump(mode="json")
    exported_image = {"name": content["image"]["name"], "width": 8, "height": 6}
    assert exported.published_at == published_at
    assert exported.expires_at == expire_at
    del content["published_at"], content["expires_at"]
    assert content == {
        "version": 1,
        "content_type": "news",
        "id": str(news.pk),
        "slug": "un-titre",
        "title": "Été à Évry",
        "badge": "Événement",
        "summary": "Un chapô",
        "image": {**exported_image, "alt": "Une façade"},
        "featured": True,
        "body": [
            {"type": "heading", "text": "Au programme"},
            {"type": "paragraph", "html": "<p>Des <b>ateliers</b></p>"},
            {"type": "image", "image": {**exported_image, "alt": None}},
            {"type": "link", "label": "Voir", "url": "https://example.com/voir"},
        ],
        "external_url": "https://example.com/evenement",
        "region": {"code": "28"},
    }


def test_drafts_are_not_exported(editorial_bucket):
    news = online_news(title="En ligne")
    news.title = "En préparation"
    news.save_revision()
    News.objects.create(title="Brouillon", slug="brouillon")

    export_news()

    assert [item.title for item in editorial_bucket.online()] == ["En ligne"]


def test_images_are_reduced_and_named_after_their_content(editorial_bucket):
    online_news(image=[image_block(photo(1600, 1200), "Une façade")])

    export_news()

    [exported] = editorial_bucket.online()
    content = editorial_bucket.read(f"images/{exported.image.name}")
    assert exported.image.name == f"{sha256(content).hexdigest()}.webp"
    with PillowImage.open(BytesIO(content)) as picture:
        assert picture.format == "WEBP"
        assert picture.size == (1200, 900)
        assert not picture.getexif()
    assert (exported.image.width, exported.image.height) == (1200, 900)


def test_image_deleted_from_the_library_is_left_out(editorial_bucket, image):
    online_news(
        image=[image_block(image, "Une façade")],
        body=[image_block(image, "Un atelier"), ("heading", "Au programme")],
    )
    image.delete()

    export_news()

    [exported] = editorial_bucket.online()
    assert exported.image is None
    assert [block.type for block in exported.body] == ["heading"]


def test_manifest_is_written_between_new_and_old_files(editorial_bucket, image):
    news = online_news(image=[image_block(image, "Une façade")])
    export_news()
    published = editorial_bucket.writes
    editorial_bucket.writes = []
    news.delete()

    export_news()

    assert published == [("PUT", "images"), ("PUT", "news"), ("PUT", "manifest.json")]
    assert editorial_bucket.writes == [("PUT", "manifest.json"), ("DELETE", "news")]
    assert editorial_bucket.online() == []
    assert editorial_bucket.keys("news/") == []


@pytest.mark.parametrize(
    ("failure", "titles"),
    [
        (("PUT", "images"), {"Ancien titre", "Retirée"}),
        (("PUT", "news"), {"Ancien titre", "Retirée"}),
        (("PUT", "manifest.json"), None),
        (("DELETE", "news"), {"Nouveau titre"}),
    ],
    ids=["image", "news", "manifest", "deletion"],
)
def test_failure_keeps_the_storage_readable_until_the_next_export(
    editorial_bucket, image, failure, titles
):
    changed = online_news("modifiee", title="Ancien titre")
    withdrawn = online_news("retiree", title="Retirée")
    export_news()
    manifest = editorial_bucket.read("manifest.json")
    changed.title = "Nouveau titre"
    changed.image = [image_block(image, "Une façade")]
    changed.save()
    withdrawn.delete()
    editorial_bucket.failure = failure

    with pytest.raises(ClientError):
        export_news()

    listed = {f"news/{entry.id}.json" for entry in editorial_bucket.manifest().entries}
    assert listed <= set(editorial_bucket.keys("news/"))
    if titles is None:
        assert editorial_bucket.read("manifest.json") == manifest
    else:
        assert {item.title for item in editorial_bucket.online()} == titles

    editorial_bucket.failure = None
    call_command("export_news")

    [exported] = editorial_bucket.online()
    assert exported.title == "Nouveau titre"
    assert editorial_bucket.keys("news/") == [f"news/{changed.pk}.json"]
    assert editorial_bucket.keys("images/") == [f"images/{exported.image.name}"]


def test_error_on_a_lost_image_names_the_news_but_not_the_file(editorial_bucket, image):
    item = online_news(image=[image_block(image, "Une façade")])
    export_news()
    editorial_bucket.s3.objects.filter(Prefix="images/").delete()
    file = image.renditions.get().file
    file.storage.delete(file.name)

    with pytest.raises(NewsNotExportable) as error:
        export_news()

    assert str(error.value) == f"{item.pk} FileNotFoundError"
    assert "IMG_1234" not in "".join(format_exception(error.value))


def test_export_without_change_writes_nothing(editorial_bucket, image):
    online_news(image=[image_block(image, "Une façade")])
    export_news()
    editorial_bucket.writes = []

    export_news()

    assert editorial_bucket.writes == []


@pytest.mark.django_db(transaction=True, serialized_rollback=True)
def test_simultaneous_exports_keep_both_news(editorial_bucket, monkeypatch):
    first_has_read, second_is_published = Event(), Event()
    read_online_files = news.export._online_files

    def read_then_wait():
        files = read_online_files()
        if current_thread().name == "first":
            first_has_read.set()
            second_is_published.wait(5)
        return files

    def run():
        try:
            export_news()
        finally:
            connections.close_all()

    monkeypatch.setattr(news.export, "_online_files", read_then_wait)
    online_news("premiere", title="Première")
    first, second = Thread(target=run, name="first"), Thread(target=run)
    first.start()
    assert first_has_read.wait(5)
    online_news("seconde", title="Seconde")
    second.start()
    second.join(1)
    second_is_published.set()
    first.join(10)
    second.join(10)

    titles = {item.title for item in editorial_bucket.online()}
    assert titles == {"Première", "Seconde"}


def test_unused_image_is_deleted_once_the_site_has_read(
    editorial_bucket, image, monkeypatch
):
    def export_after(delay):
        monkeypatch.setattr(news.export, "UNUSED_IMAGE_DELAY", delay)
        export_news()
        return len(editorial_bucket.keys("images/"))

    already_elapsed = -timedelta(minutes=1)
    item = online_news(image=[image_block(image, "Une façade")])
    assert export_after(already_elapsed) == 1
    item.image = []
    item.save()

    assert export_after(already_elapsed) == 1
    assert export_after(timedelta(hours=1)) == 1
    assert export_after(already_elapsed) == 0


def test_export_without_storage_does_nothing(db, django_assert_num_queries):
    with django_assert_num_queries(0):
        export_news()


def test_command_without_storage_fails():
    with pytest.raises(CommandError, match="Aucun stockage"):
        call_command("export_news")
