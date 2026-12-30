from uuid import UUID

from django.conf import settings
from django.db import transaction
from referentiel.entities.news import Manifest, content_digest

from application.editorial.services.refusals import (
    REFUSALS,
    refusal_reason,
    report_refusal,
)
from infrastructure.django_apps.editorial.models import (
    EditorialContentModel,
    EditorialContentType,
)
from infrastructure.external_gateways.editorial_storage import (
    EditorialFileRefused,
    EditorialStorageUnavailable,
    read_editorial_file,
)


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
            report_refusal(
                f"{content_type}:{content_id}:{digest}",
                "Editorial content %s %s refused: %s",
                content_type,
                content_id,
                refusal_reason(error),
            )
    return received


def read_editorial_content() -> None:
    if "editorial" not in settings.STORAGES:
        return
    try:
        entries = _read_manifest()
        received = _read_changed(entries)
    except EditorialStorageUnavailable as error:
        report_refusal("storage", "Editorial storage unavailable: %s", error)
        return
    except REFUSALS as error:
        report_refusal(
            f"manifest:{type(error).__name__}",
            "Editorial manifest refused: %s",
            refusal_reason(error),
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
