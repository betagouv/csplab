import logging
from uuid import UUID

from ddd.domain_errors import DomainError
from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from pydantic import ValidationError
from referentiel.entities.news import Manifest, content_digest

from config.logger_names import LoggerName
from infrastructure.django_apps.editorial.models import (
    EditorialContentModel,
    EditorialContentType,
)
from infrastructure.external_gateways.editorial_storage import (
    EditorialFileRefused,
    EditorialStorageUnavailable,
    read_editorial_file,
)

logger = logging.getLogger(LoggerName.EDITORIAL.value)

REPEATED_ERROR_DELAY_SECONDS = 24 * 60 * 60
REFUSALS = (EditorialFileRefused, ValidationError, DomainError, OverflowError)


def _report(key: str, message: str, *args: object) -> None:
    is_new = cache.add(
        f"editorial:error:{key}", True, timeout=REPEATED_ERROR_DELAY_SECONDS
    )
    logger.log(logging.ERROR if is_new else logging.WARNING, message, *args)


def _reason(error: Exception) -> str:
    if isinstance(error, ValidationError):
        return ", ".join(
            f"{'.'.join(map(str, detail['loc']))} {detail['type']}"
            for detail in error.errors()
        )
    return str(error)


def _read_manifest() -> dict[UUID, tuple[EditorialContentType, str]]:
    manifest = Manifest.model_validate_json(read_editorial_file("manifest.json"))
    return {
        entry.id: (content_type, entry.digest)
        for entry in manifest.entries
        for content_type in EditorialContentType
        if entry.content_type == content_type
    }


def _read_one(
    content_id: UUID, content_type: EditorialContentType, digest: str
) -> EditorialContentModel:
    payload = read_editorial_file(f"{content_type.folder}/{content_id}.json")
    if content_digest(payload) != digest:
        raise EditorialFileRefused("digest differs from the manifest")
    content = content_type.contract.model_validate_json(payload)
    return EditorialContentModel(
        id=content_id,
        content_type=content_type,
        digest=digest,
        payload=payload,
        slug=content.slug,
        published_at=content.published_at,
        expires_at=content.expires_at,
    )


def _read_changed(
    entries: dict[UUID, tuple[EditorialContentType, str]],
) -> list[EditorialContentModel]:
    known = dict(EditorialContentModel.objects.values_list("id", "digest"))
    received = []
    for content_id, (content_type, digest) in entries.items():
        if known.get(content_id) == digest:
            continue
        try:
            received.append(_read_one(content_id, content_type, digest))
        except REFUSALS as error:
            _report(
                f"{content_type}:{content_id}:{digest}",
                "Editorial content %s %s refused: %s",
                content_type,
                content_id,
                _reason(error),
            )
    return received


def read_editorial_content() -> None:
    if "editorial" not in settings.STORAGES:
        return
    try:
        entries = _read_manifest()
        received = _read_changed(entries)
    except EditorialStorageUnavailable as error:
        _report("storage", "Editorial storage unavailable: %s", error)
        return
    except REFUSALS as error:
        _report(
            f"manifest:{type(error).__name__}",
            "Editorial manifest refused: %s",
            _reason(error),
        )
        return
    with transaction.atomic():
        EditorialContentModel.objects.exclude(id__in=entries).delete()
        EditorialContentModel.objects.bulk_create(
            received,
            update_conflicts=True,
            unique_fields=["id"],
            update_fields=[
                "content_type",
                "digest",
                "payload",
                "slug",
                "published_at",
                "expires_at",
                "updated_at",
            ],
        )
