from huey import crontab
from huey.contrib.djhuey import db_periodic_task, lock_task

from application.editorial.services.read_news import read_news


@db_periodic_task(crontab(minute="*/5"))
@lock_task("read-news")
def read_news_periodic():
    read_news()
