from types import SimpleNamespace
from typing import cast
from urllib.parse import urlsplit
from uuid import uuid4

import pytest
from botocore.awsrequest import AWSResponse
from django.core.files.base import ContentFile
from django.core.files.storage import storages
from PIL import Image as PillowImage
from referentiel.entities.news import Manifest, News, content_digest
from storages.backends.s3 import S3Storage
from wagtail.images.models import Image

from config.settings._storages import editorial_storages


@pytest.fixture
def image(db):
    file = ContentFile(b"", name="IMG_1234.png")
    PillowImage.new("RGB", (8, 6)).save(file, "PNG")
    return Image.objects.create(title="IMG_1234", file=file)


class EditorialBucket:
    def __init__(self):
        self.s3 = cast(S3Storage, storages["editorial"]).bucket
        self.writes: list[tuple[str, str]] = []
        self.failure: tuple[str, str] | None = None
        self.s3.meta.client.meta.events.register("before-send.s3", self.before_send)

    def before_send(self, request, **kwargs) -> AWSResponse | None:
        key = urlsplit(request.url).path.removeprefix(f"/{self.s3.name}").strip("/")
        call = (request.method, key.split("/")[0])
        if key and request.method in ("PUT", "DELETE"):
            self.writes.append(call)
        if call != self.failure:
            return None
        empty = SimpleNamespace(stream=lambda: iter([b""]))
        return AWSResponse(request.url, 503, {}, empty)

    def keys(self, folder: str) -> list[str]:
        return [item.key for item in self.s3.objects.filter(Prefix=folder)]

    def read(self, key: str) -> bytes:
        return self.s3.Object(key).get()["Body"].read()

    def manifest(self) -> Manifest:
        return Manifest.model_validate_json(self.read("manifest.json"))

    def online(self) -> list[News]:
        news = []
        for entry in self.manifest().entries:
            payload = self.read(f"news/{entry.id}.json")
            assert content_digest(payload) == entry.digest
            news.append(News.model_validate_json(payload))
        return news


@pytest.fixture
def editorial_bucket(db, settings):
    settings.STORAGES = {
        **settings.STORAGES,
        **editorial_storages(
            bucket_name=f"cms-editorial-{uuid4().hex[:8]}-test",
            access_key="rustfsadmin",
            secret_key="rustfsadmin",  # noqa: S106
            endpoint_url="http://localhost:9000",
            region_name="us-east-1",
        ),
    }
    bucket = EditorialBucket()
    bucket.s3.create()
    yield bucket
    bucket.failure = None
    bucket.s3.objects.all().delete()
    bucket.s3.delete()
