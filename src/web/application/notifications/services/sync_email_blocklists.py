from uuid import UUID

from django.conf import settings
from django.db import transaction
from huey.contrib.djhuey import db_task

from infrastructure.django_apps.notifications.models import (
    BlocklistReason,
    EmailBlocklistEntryModel,
)
from infrastructure.external_gateways.scaleway_tem import tem_api


def sync_email_blocklists() -> None:
    if not settings.SCALEWAY_TEM_DOMAIN_ID:
        return
    blocklists = tem_api().list_blocklists_all(
        domain_id=settings.SCALEWAY_TEM_DOMAIN_ID
    )
    with transaction.atomic():
        seen_ids = set()
        for blocklist in blocklists:
            if blocklist.type_ not in BlocklistReason.values:
                continue
            seen_ids.add(UUID(blocklist.id))
            EmailBlocklistEntryModel.objects.update_or_create(
                scaleway_blocklist_id=blocklist.id,
                defaults={
                    "email": blocklist.email.lower(),
                    "reason": blocklist.type_,
                    "ends_at": blocklist.ends_at,
                },
            )
        EmailBlocklistEntryModel.objects.from_scaleway().exclude(
            scaleway_blocklist_id__in=seen_ids
        ).delete()


@db_task(retries=3, retry_delay=60)
def sync_email_blocklists_task():
    sync_email_blocklists()
