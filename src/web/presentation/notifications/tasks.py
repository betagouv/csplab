from huey import crontab
from huey.contrib.djhuey import db_periodic_task, lock_task

from application.notifications.services.check_email_health import record_tem_health
from application.notifications.services.deliver_email import (
    requeue_stale_pending_emails,
)
from application.notifications.services.purge_expired_email_records import (
    purge_expired_email_records,
)
from application.notifications.services.reconcile_sent_emails import (
    reconcile_sent_emails,
)
from application.notifications.services.sync_email_blocklists import (
    sync_email_blocklists,
)


@db_periodic_task(crontab(minute="*/15"))
@lock_task("requeue-stale-pending-emails")
def requeue_stale_pending_emails_periodic():
    requeue_stale_pending_emails()


@db_periodic_task(crontab(minute="20"))
@lock_task("reconcile-sent-emails")
def reconcile_sent_emails_periodic():
    reconcile_sent_emails()


@db_periodic_task(crontab(hour="4", minute="10"))
@lock_task("sync-email-blocklists")
def sync_email_blocklists_periodic():
    sync_email_blocklists()


@db_periodic_task(crontab(hour="3", minute="15"))
@lock_task("purge-expired-email-records")
def purge_expired_email_records_periodic():
    purge_expired_email_records()


@db_periodic_task(crontab(minute="*/15"))
@lock_task("record-tem-health")
def record_tem_health_periodic():
    record_tem_health()
