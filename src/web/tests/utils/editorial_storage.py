import json
from collections.abc import Iterator
from hashlib import sha256
from types import SimpleNamespace
from typing import cast
from urllib.parse import urlsplit
from uuid import UUID, uuid4

import pytest
from botocore.awsrequest import AWSResponse
from botocore.exceptions import EndpointConnectionError
from django.conf import settings as django_settings
from django.core.files.storage import storages
from referentiel.entities.news import content_digest
from storages.backends.s3 import S3Storage

from config.settings._storages import editorial_storages
from config.setup_s3 import client

EXAMPLES = django_settings.BASE_DIR.parents[1] / "libs/referentiel/tests/examples"
RUSTFS = {
    "access_key": "rustfsadmin",
    "secret_key": "rustfsadmin",
    "endpoint_url": "http://localhost:9000",
}


def news_file(news_id: UUID, **fields) -> bytes:
    example = json.loads(next((EXAMPLES / "news").glob("*.json")).read_bytes())
    return json.dumps({**example, "id": str(news_id), **fields}).encode()


class EditorialBucket:
    def __init__(self, name: str):
        self.name = name
        self.requests: list[str] = []
        self.s3 = client(
            RUSTFS["endpoint_url"],
            RUSTFS["access_key"],
            RUSTFS["secret_key"],
            "us-east-1",
        )
        self._failures: dict[str, int | None] = {}

    def put(self, key: str, content: bytes) -> None:
        self.s3.put_object(Bucket=self.name, Key=key, Body=content)

    def put_image(self, content: bytes, extension: str = "webp") -> str:
        name = f"{sha256(content).hexdigest()}.{extension}"
        self.put(f"images/{name}", content)
        return name

    def put_manifest(self, digests: dict[UUID, str], content_type="news") -> None:
        entries = [
            {"content_type": content_type, "id": str(news_id), "digest": digest}
            for news_id, digest in digests.items()
        ]
        manifest = {"version": 1, "entries": entries}
        self.put("manifest.json", json.dumps(manifest).encode())

    def publish(self, files: dict[UUID, bytes]) -> None:
        for news_id, content in files.items():
            self.put(f"news/{news_id}.json", content)
        self.put_manifest({key: content_digest(files[key]) for key in files})

    def fail(self, key: str, status: int | None = None) -> None:
        self._failures[key] = status

    def recover(self, key: str) -> None:
        del self._failures[key]

    def before_send(self, request, **kwargs) -> AWSResponse | None:
        key = urlsplit(request.url).path.removeprefix(f"/{self.name}/")
        self.requests.append(key)
        if key not in self._failures:
            return None
        status = self._failures[key]
        if status is None:
            raise EndpointConnectionError(endpoint_url=request.url)
        empty = SimpleNamespace(stream=lambda: iter([b""]))
        return AWSResponse(request.url, status, {}, empty)

    def delete_file(self, key: str) -> None:
        self.s3.delete_object(Bucket=self.name, Key=key)

    def delete(self) -> None:
        listing = self.s3.list_objects_v2(Bucket=self.name)
        for item in listing.get("Contents", []):
            self.delete_file(item["Key"])
        self.s3.delete_bucket(Bucket=self.name)


@pytest.fixture
def editorial_bucket(settings) -> Iterator[EditorialBucket]:
    bucket = EditorialBucket(f"editorial-{uuid4().hex[:8]}-test")
    settings.STORAGES = {
        **settings.STORAGES,
        **editorial_storages(
            bucket_name=bucket.name, region_name="us-east-1", **RUSTFS
        ),
    }
    bucket.s3.create_bucket(Bucket=bucket.name)
    for alias in ("editorial", "editorial_images"):
        storage = cast(S3Storage, storages[alias])
        storage.connection.meta.client.meta.events.register(
            "before-send.s3.GetObject", bucket.before_send
        )
    yield bucket
    bucket.delete()
