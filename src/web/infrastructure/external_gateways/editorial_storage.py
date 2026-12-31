from contextlib import closing
from http import HTTPStatus
from typing import cast

from botocore.exceptions import BotoCoreError, ClientError
from django.core.files.storage import storages
from storages.backends.s3 import S3Storage

MAX_FILE_SIZE = 1024 * 1024


class EditorialStorageUnavailable(Exception):
    pass


class EditorialFileRefused(Exception):
    pass


def _is_outage(status: int) -> bool:
    return (
        status in (HTTPStatus.REQUEST_TIMEOUT, HTTPStatus.TOO_MANY_REQUESTS)
        or status >= HTTPStatus.INTERNAL_SERVER_ERROR
    )


def read_editorial_file(name: str) -> bytes:
    storage = cast(S3Storage, storages["editorial"])
    try:
        with closing(storage.bucket.Object(name).get()["Body"]) as body:
            content = body.read(MAX_FILE_SIZE + 1)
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
