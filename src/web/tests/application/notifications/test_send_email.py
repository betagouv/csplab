from uuid import uuid4

from application.notifications.services.send_email import send_email
from infrastructure.django_apps.notifications.sent_email_status import (
    SentEmailStatus,
)
from tests.application.notifications.conftest import accepted, scaleway_response


def test_delivers_the_email_after_commit(
    db, scaleway_api, huey_immediate, django_capture_on_commit_callbacks
):
    scaleway_email_id = uuid4()
    scaleway_api.return_value = scaleway_response(
        200, accepted("agent@beta.gouv.fr", scaleway_email_id)
    )

    with django_capture_on_commit_callbacks(execute=True):
        sent_email = send_email(
            recipient="agent@beta.gouv.fr",
            template_name="test_notification",
            template_params={"organisme_name": "DINUM"},
        )
        scaleway_api.assert_not_called()

    sent_email.refresh_from_db()
    assert sent_email.status == SentEmailStatus.QUEUED
    assert sent_email.scaleway_email_id == scaleway_email_id
    assert sent_email.template_params == {"organisme_name": "DINUM"}
