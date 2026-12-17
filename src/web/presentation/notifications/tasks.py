from huey import crontab
from huey.contrib.djhuey import db_periodic_task, lock_task

from application.notifications.services.deliver_email import (
    requeue_stale_pending_emails,
)
from application.notifications.services.reconcile_sent_emails import (
    reconcile_sent_emails,
)


@db_periodic_task(crontab(minute="*/15"))
@lock_task("requeue-stale-pending-emails")
def requeue_stale_pending_emails_periodic():
    requeue_stale_pending_emails()


@db_periodic_task(crontab(minute="20"))
@lock_task("reconcile-sent-emails")
def reconcile_sent_emails_periodic():
    reconcile_sent_emails()
