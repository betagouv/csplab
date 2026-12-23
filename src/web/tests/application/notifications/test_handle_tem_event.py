from types import SimpleNamespace
from uuid import uuid4

import pytest
from django.test import override_settings
from scaleway_core.api import ScalewayException

from application.notifications.services.handle_tem_event import handle_tem_event
from infrastructure.django_apps.notifications.models import (
    BlocklistReason,
    EmailBlocklistEntryModel,
)
from infrastructure.django_apps.notifications.sent_email_status import (
    SentEmailStatus,
)
from infrastructure.factories.notifications.sent_email_django_factory import (
    SentEmailDjangoFactory,
)


def _event(sent_email, event_type: str, **overrides) -> dict:
    return {
        "id": str(uuid4()),
        "type": event_type,
        "email_id": str(sent_email.scaleway_email_id),
        "created_at": "2099-01-01T00:00:00Z",
        **overrides,
    }


@pytest.mark.parametrize(
    ("event_type", "expected"),
    [
        ("email_deferred", SentEmailStatus.DEFERRED),
        ("email_delivered", SentEmailStatus.DELIVERED),
        ("email_dropped", SentEmailStatus.DROPPED),
        ("email_mailbox_not_found", SentEmailStatus.MAILBOX_NOT_FOUND),
        ("email_spam", SentEmailStatus.SPAM),
        ("email_blocklisted", SentEmailStatus.BLOCKLISTED),
    ],
)
def test_maps_tem_events_to_statuses(db, event_type, expected):
    sent_email = SentEmailDjangoFactory(queued=True)

    handle_tem_event(_event(sent_email, event_type))

    sent_email.refresh_from_db()
    assert sent_email.status == expected


def test_applies_a_redelivered_event_once(db):
    sent_email = SentEmailDjangoFactory(queued=True)
    event = _event(sent_email, "email_delivered")

    handle_tem_event(event)
    handle_tem_event(event)

    sent_email.refresh_from_db()
    assert len(sent_email.status_history) == 1


def test_ignores_an_event_for_an_unknown_email(db):
    sent_email = SentEmailDjangoFactory(queued=True)

    handle_tem_event(_event(sent_email, "email_delivered", email_id=str(uuid4())))

    sent_email.refresh_from_db()
    assert sent_email.status == SentEmailStatus.QUEUED


def test_spam_blocks_the_recipient(db):
    sent_email = SentEmailDjangoFactory(queued=True, recipient="Agent@beta.gouv.fr")

    handle_tem_event(_event(sent_email, "email_spam"))
    handle_tem_event(_event(sent_email, "email_spam"))

    entry = EmailBlocklistEntryModel.objects.get()
    assert entry.email == "agent@beta.gouv.fr"
    assert entry.reason == BlocklistReason.SPAM
    assert entry.ends_at is None


@override_settings(SCALEWAY_TEM_DOMAIN_ID=str(uuid4()))
def test_blocklist_created_syncs_blocklists(db, tem_api, huey_immediate):
    tem_api.list_blocklists_all.return_value = [
        SimpleNamespace(
            id=str(uuid4()),
            email="agent@beta.gouv.fr",
            type_="mailbox_full",
            ends_at=None,
        )
    ]

    handle_tem_event({"id": str(uuid4()), "type": "blocklist_created"})

    assert EmailBlocklistEntryModel.objects.get().reason == BlocklistReason.MAILBOX_FULL


@override_settings(SCALEWAY_TEM_DOMAIN_ID=str(uuid4()))
def test_blocklist_created_does_not_fail_when_scaleway_fails(
    db, tem_api, huey_immediate
):
    tem_api.list_blocklists_all.side_effect = ScalewayException(
        SimpleNamespace(status_code=500, json=dict)
    )

    handle_tem_event({"id": str(uuid4()), "type": "blocklist_created"})

    tem_api.list_blocklists_all.assert_called_once()
