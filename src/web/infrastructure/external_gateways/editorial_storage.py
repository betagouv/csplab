from contextlib import closing
from http import HTTPStatus
from time import monotonic
from typing import cast

from botocore.exceptions import BotoCoreError, ClientError
from botocore.response import StreamingBody
from django.core.files.storage import storages
from storages.backends.s3 import S3Storage

MAX_FILE_SIZE = 1024 * 1024
IMAGE_MAX_SECONDS = 2
IMAGE_CHUNK_SIZE = 8 * 1024


class EditorialStorageUnavailable(Exception):
    pass


class EditorialFileRefused(Exception):
    pass


def _is_outage(status: int) -> bool:
    return (
        status in (HTTPStatus.REQUEST_TIMEOUT, HTTPStatus.TOO_MANY_REQUESTS)
        or status >= HTTPStatus.INTERNAL_SERVER_ERROR
    )


def _read_before(body: StreamingBody, deadline: float) -> bytes:
    content = b""
    while len(content) <= MAX_FILE_SIZE and (chunk := body.read(IMAGE_CHUNK_SIZE)):
        content += chunk
        if monotonic() > deadline:
            raise EditorialStorageUnavailable("too slow")
    return content


def _read(alias: str, name: str, deadline: float | None = None) -> bytes:
    storage = cast(S3Storage, storages[alias])
    try:
        with closing(storage.bucket.Object(name).get()["Body"]) as body:
            if deadline is None:
                content = body.read(MAX_FILE_SIZE + 1)
            else:
                content = _read_before(body, deadline)
    except ClientError as error:
        status = error.response["ResponseMetadata"]["HTTPStatusCode"]
        if _is_outage(status):
            raise EditorialStorageUnavailable(f"HTTP {status}") from error
        raise EditorialFileRefused(f"HTTP {status}") from error
    except BotoCoreError as error:
        raise EditorialStorageUnavailable(type(error).__name__) from error
    if len(content) > MAX_FILE_SIZE:
        raise EditorialFileRefused(f"larger than {MAX_FILE_SIZE} bytes")
    return content


def read_editorial_file(name: str) -> bytes:
    return _read("editorial", name)


def read_editorial_image(name: str) -> bytes:
    return _read(
        "editorial_images", f"images/{name}", deadline=monotonic() + IMAGE_MAX_SECONDS
    )
