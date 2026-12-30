from datetime import datetime

import pytest
from django.apps import apps
from huey.contrib.djhuey import lock_task
from huey.exceptions import TaskLockedException

from presentation.editorial.tasks import read_news_periodic


def test_news_are_read_every_five_minutes():
    task = read_news_periodic.task_class()
    noon = datetime(2026, 11, 2, 12)

    minutes = [
        minute
        for minute in range(60)
        if task.validate_datetime(noon.replace(minute=minute))
    ]

    assert minutes == [0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55]
    # The worker only looks for tasks in installed apps.
    assert apps.is_installed("presentation.editorial")


def test_read_is_skipped_while_another_one_runs():
    with lock_task("read-news"), pytest.raises(TaskLockedException):
        read_news_periodic.call_local()
