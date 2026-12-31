from collections.abc import Iterator
from contextlib import contextmanager
from datetime import timedelta
from functools import lru_cache
from hashlib import md5, sha256
from typing import Any, cast
from uuid import UUID

from django.conf import settings
from django.core.files.storage import storages
from django.db import connection, transaction
from django.utils import timezone
from referentiel.entities import news as contract
from referentiel.value_objects.region import Region
from storages.backends.s3 import S3Storage
from wagtail.images.models import Rendition

from news.models import News

MANIFEST = "manifest.json"
NEWS_FOLDER = "news/"
IMAGES_FOLDER = "images/"
IMAGE_FILTER = "max-1200x1200|format-webp"
UNUSED_IMAGE_DELAY = timedelta(hours=1)
LOCK_ID = 3233
LOCK_TIMEOUT = "10s"


class NewsNotExportable(Exception):
    pass


@contextmanager
def _exporting(news_id: UUID) -> Iterator[None]:
    try:
        yield
    except Exception as error:
        # The original error may quote the news: keep only its type
        raise NewsNotExportable(f"{news_id} {type(error).__name__}") from None


def _read(rendition: Rendition) -> bytes:
    with rendition.file.open("rb") as file:
        return file.read()


@lru_cache(maxsize=1024)
def _image_name(rendition_id: int) -> str:
    rendition = Rendition.objects.get(pk=rendition_id)
    return f"{sha256(_read(rendition)).hexdigest()}.webp"


def _image(value: Any, images: dict[str, Rendition]) -> contract.Image:
    rendition = value["image"].get_rendition(IMAGE_FILTER)
    name = _image_name(rendition.pk)
    images[IMAGES_FOLDER + name] = rendition
    return contract.Image(
        name=name,
        width=rendition.width,
        height=rendition.height,
        alt=None if value["decorative"] else value["alt_text"],
    )


def _body(news: News, images: dict[str, Rendition]) -> Iterator[contract.Block]:
    for block in news.body:
        match block.block_type:
            case "heading":
                yield contract.HeadingBlock(text=block.value)
            case "paragraph":
                yield contract.ParagraphBlock(html=block.value.source)
            case "image" if block.value["image"]:
                yield contract.ImageBlock(image=_image(block.value, images))
            case "link":
                yield contract.LinkBlock(**block.value)


def _news_file(news: News, images: dict[str, Rendition]) -> bytes:
    main_image = next((item.value for item in news.image if item.value["image"]), None)
    content = contract.News(
        version=contract.News.SUPPORTED_VERSION,
        content_type="news",
        id=news.pk,
        slug=news.slug,
        title=news.title,
        badge=news.badge or None,
        summary=news.summary or None,
        image=_image(main_image, images) if main_image else None,
        featured=news.featured,
        body=list(_body(news, images)),
        external_url=news.external_url or None,
        region=Region(code=news.region) if news.region else None,
        published_at=news.first_published_at,
        expires_at=news.expire_at,
    )
    return content.model_dump_json().encode()


def _online_files() -> tuple[
    dict[str, bytes], bytes, dict[str, tuple[UUID, Rendition]]
]:
    files: dict[str, bytes] = {}
    images: dict[str, tuple[UUID, Rendition]] = {}
    entries = []
    for news in News.objects.filter(live=True).order_by("pk"):
        news_images: dict[str, Rendition] = {}
        with _exporting(news.pk):
            content = _news_file(news, news_images)
        images |= {key: (news.pk, image) for key, image in news_images.items()}
        files[f"{NEWS_FOLDER}{news.pk}.json"] = content
        entries.append(
            contract.ManifestEntry(
                content_type="news",
                id=news.pk,
                digest=contract.content_digest(content),
            )
        )
    manifest = contract.Manifest(
        version=contract.Manifest.SUPPORTED_VERSION, entries=entries
    )
    return files, manifest.model_dump_json().encode(), images


def _is_stored(stored: dict[str, Any], key: str, content: bytes) -> bool:
    digest = md5(content, usedforsecurity=False).hexdigest()
    return key in stored and stored[key].e_tag.strip('"') == digest


def _synchronize(bucket: Any) -> None:
    stored = {item.key: item for item in bucket.objects.all()}
    files, manifest, images = _online_files()

    for key, (news_id, rendition) in images.items():
        if key not in stored:
            with _exporting(news_id):
                image = _read(rendition)
            bucket.put_object(Key=key, Body=image, ContentType="image/webp")
    for key, content in files.items():
        if not _is_stored(stored, key, content):
            bucket.put_object(Key=key, Body=content, ContentType="application/json")
    is_unchanged = _is_stored(stored, MANIFEST, manifest)
    if not is_unchanged:
        bucket.put_object(Key=MANIFEST, Body=manifest, ContentType="application/json")

    # The site may still need the images of the manifest it read last
    can_delete_images = is_unchanged and (
        stored[MANIFEST].last_modified < timezone.now() - UNUSED_IMAGE_DELAY
    )
    for key, item in stored.items():
        is_old_news = key.startswith(NEWS_FOLDER) and key not in files
        is_old_image = key.startswith(IMAGES_FOLDER) and key not in images
        if is_old_news or (is_old_image and can_delete_images):
            item.delete()


def export_news() -> None:
    if "editorial" not in settings.STORAGES:
        return
    with transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT set_config('lock_timeout', %s, true)", [LOCK_TIMEOUT]
            )
            cursor.execute("SELECT pg_advisory_xact_lock(%s)", [LOCK_ID])
        _synchronize(cast(S3Storage, storages["editorial"]).bucket)
