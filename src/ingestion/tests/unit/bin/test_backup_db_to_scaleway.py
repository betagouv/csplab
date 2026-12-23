import os
import shutil
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).parents[3] / "bin" / "backup-db-to-scaleway.sh"
WEB_COPY = Path(__file__).parents[4] / "web" / "bin" / "backup-db-to-scaleway.sh"
BASH = shutil.which("bash") or "/bin/bash"


def run_with_token_status(tmp_path: Path, status: str) -> tuple[int, str, str]:
    stubs = tmp_path / "stubs"
    stubs.mkdir()
    curl = stubs / "curl"
    curl.write_text(f"#!/bin/sh\ncat > /dev/null\nprintf {status}\n")
    curl.chmod(0o755)
    scalingo = stubs / "scalingo"
    scalingo.write_text(f"#!/bin/sh\ntouch {tmp_path / 'scalingo-called'}\nexit 1\n")
    scalingo.chmod(0o755)
    reason_file = tmp_path / "reason"
    reason_file.touch()
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in {"SCALEWAY_ENV", "SCALINGO_APPLICATION_ID"}
    }
    env |= {
        "PATH": f"{stubs}:{env['PATH']}",
        "HOME": str(tmp_path),
        "CRON_REPORT_REASON_FILE": str(reason_file),
        "DB_BACKUP_SCALINGO_API_TOKEN": "tk-us-probe",
        "DB_BACKUP_SCALINGO_POSTGRESQL_ADDON_ID": "addon",
        "DB_BACKUP_SCW_ACCESS_KEY_ID": "key",
        "DB_BACKUP_SCW_SECRET_ACCESS_KEY": "secret",
        "DB_BACKUP_SCW_BUCKET": "bucket",
    }
    result = subprocess.run(  # noqa: S603
        [BASH, str(SCRIPT), "ingestion"],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode, result.stderr, reason_file.read_text()


def test_names_a_revoked_scalingo_token(tmp_path):
    exit_code, stderr, reason = run_with_token_status(tmp_path, "401")

    assert exit_code == 1
    assert "DB_BACKUP_SCALINGO_API_TOKEN no longer exists" in stderr
    assert reason.strip() == "scalingo_token_revoked"
    assert not (tmp_path / "scalingo-called").exists()


def test_goes_on_when_the_token_is_accepted(tmp_path):
    exit_code, _, reason = run_with_token_status(tmp_path, "200")

    assert exit_code == 1
    assert reason == ""
    assert (tmp_path / "scalingo-called").exists()


def test_web_copy_is_identical():
    assert WEB_COPY.read_bytes() == SCRIPT.read_bytes()
