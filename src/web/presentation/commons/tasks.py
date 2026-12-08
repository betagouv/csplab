from huey import crontab
from huey.contrib.djhuey import periodic_task

from application.commons.services.check_health import record_worker_heartbeat


@periodic_task(crontab(minute="*"))
def record_worker_heartbeat_periodic():
    record_worker_heartbeat()
