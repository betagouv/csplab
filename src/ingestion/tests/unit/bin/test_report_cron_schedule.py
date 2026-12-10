import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SERVICES = Path(__file__).parents[4]
SCRIPT = SERVICES / "ingestion" / "bin" / "report_cron_schedule.py"
WEB_COPY = SERVICES / "web" / "bin" / "report_cron_schedule.py"
PROBE_CREDENTIAL = "probe-credential"


def run(*args: str, webhook_url: str | None = None) -> subprocess.CompletedProcess:
    env = {
        key: value
        for key, value in os.environ.items()
        if key != "CRON_REPORT_WEBHOOK_URL"
    }
    env |= {"APP": "csplab-ingestion", "CRON_REPORT_WEBHOOK_TOKEN": PROBE_CREDENTIAL}
    if webhook_url:
        env["CRON_REPORT_WEBHOOK_URL"] = webhook_url
    return subprocess.run(  # noqa: S603
        [sys.executable, str(SCRIPT), *args],
        env=env,
        check=False,
        capture_output=True,
        text=True,
    )


def test_reports_the_jobs_of_the_service_cron_file(webhook):
    url, received = webhook

    assert run(webhook_url=url).returncode == 0

    [(payload, credential)] = received
    assert credential == PROBE_CREDENTIAL
    assert payload == {
        "app": "csplab-ingestion",
        "jobs": [
            {"job": "archive-offers", "schedule": "5 4 * * 1", "size": "S"},
            {"job": "organismes-pipeline", "schedule": "0 6 * * 1", "size": "XL"},
            {"job": "backup-db", "schedule": "30 5 * * *", "size": "S"},
        ],
    }


@pytest.mark.parametrize("service", ["web", "ingestion"])
def test_every_cron_job_is_reported_to_n8n(webhook, service):
    url, received = webhook
    cron_file = SERVICES / service / "cron.json"

    result = run(str(cron_file), webhook_url=url)

    [(payload, _)] = received
    assert len(payload["jobs"]) == len(json.loads(cron_file.read_text())["jobs"])
    assert result.stderr == ""


def test_skips_jobs_that_do_not_report_to_n8n(webhook, tmp_path):
    url, received = webhook
    cron_file = tmp_path / "cron.json"
    cron_file.write_text(json.dumps({"jobs": [{"command": "0 1 * * * bin/x.py"}]}))

    result = run(str(cron_file), webhook_url=url)

    assert result.returncode == 0
    assert "bin/x.py" in result.stderr
    [(payload, _)] = received
    assert payload["jobs"] == []


def test_reports_no_jobs_without_a_cron_file(webhook, tmp_path):
    url, received = webhook

    assert run(str(tmp_path / "cron.json"), webhook_url=url).returncode == 0

    [(payload, _)] = received
    assert payload["jobs"] == []


def test_does_nothing_without_a_webhook_configured():
    result = run()

    assert result.returncode == 0
    assert result.stderr == ""


def test_does_not_fail_the_deploy_when_the_webhook_is_down():
    result = run(webhook_url="http://127.0.0.1:9/")

    assert result.returncode == 0
    assert "Could not report cron schedule to n8n" in result.stderr


def test_web_copy_is_identical():
    assert WEB_COPY.read_bytes() == SCRIPT.read_bytes()
