from huey import crontab
from huey.contrib.djhuey import db_periodic_task, lock_task

from application.editorial.services.read_editorial_content import read_editorial_content


@db_periodic_task(crontab(minute="*/5"))
@lock_task("read-editorial-content")
def read_editorial_content_periodic():
    read_editorial_content()
