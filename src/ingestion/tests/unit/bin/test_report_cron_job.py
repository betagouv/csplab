import json
import os
import shutil
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[3] / "bin" / "report-cron-job.sh"
WEB_COPY = Path(__file__).parents[4] / "web" / "bin" / "report-cron-job.sh"
PROBE_CREDENTIAL = "probe-credential"
BASH = shutil.which("bash") or "/bin/bash"


@pytest.fixture
def webhook():
    received: list[tuple[dict, str | None]] = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            body = self.rfile.read(int(self.headers["Content-Length"]))
            received.append((json.loads(body), self.headers["X-Webhook-Token"]))
            self.send_response(200)
            self.end_headers()

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}/", received
    server.shutdown()


def run(
    *command: str, webhook_url: str | None = None, extra_env: dict | None = None
) -> int:
    env = {
        key: value
        for key, value in os.environ.items()
        if key
        not in {"SCALEWAY_ENV", "SCALINGO_APPLICATION_ID", "CRON_REPORT_WEBHOOK_URL"}
    }
    env |= {"APP": "csplab-ingestion", "CRON_REPORT_WEBHOOK_TOKEN": PROBE_CREDENTIAL}
    env |= extra_env or {}
    if webhook_url:
        env["CRON_REPORT_WEBHOOK_URL"] = webhook_url
    return subprocess.run(  # noqa: S603
        [BASH, str(SCRIPT), "backup-db", *command], env=env, check=False
    ).returncode


@pytest.mark.parametrize("exit_code", [0, 3])
def test_reports_the_job_exit_code(webhook, exit_code):
    url, received = webhook

    assert run("bash", "-c", f"exit {exit_code}", webhook_url=url) == exit_code

    [(payload, credential)] = received
    assert credential == PROBE_CREDENTIAL
    assert payload["app"] == "csplab-ingestion"
    assert payload["job"] == "backup-db"
    assert payload["exitCode"] == exit_code
    assert payload["durationSeconds"] >= 0


def test_runs_the_job_without_a_webhook_configured():
    assert run("bash", "-c", "exit 3") == 3


def test_keeps_the_job_exit_code_when_the_webhook_is_down():
    assert run("true", webhook_url="http://127.0.0.1:9/") == 0


def test_does_not_run_the_job_when_secrets_cannot_be_loaded(tmp_path):
    marker = tmp_path / "ran"

    exit_code = run("touch", str(marker), extra_env={"SCALEWAY_ENV": "prod"})

    assert exit_code == 1
    assert not marker.exists()


def test_web_copy_is_identical():
    assert WEB_COPY.read_bytes() == SCRIPT.read_bytes()
