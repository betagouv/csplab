from datetime import datetime

from presentation.commons.tasks import record_worker_heartbeat_periodic


def test_worker_heartbeat_runs_every_minute():
    day = datetime(2026, 6, 1)
    matching_minutes = [
        minute
        for hour in range(24)
        for minute in range(60)
        if record_worker_heartbeat_periodic.task_class().validate_datetime(
            day.replace(hour=hour, minute=minute)
        )
    ]

    assert len(matching_minutes) == 24 * 60
