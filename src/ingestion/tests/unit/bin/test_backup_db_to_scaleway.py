import os
import shutil
import subprocess
from pathlib import Path

SCRIPT = Path(__file__).parents[3] / "bin" / "backup-db-to-scaleway.sh"
WEB_COPY = Path(__file__).parents[4] / "web" / "bin" / "backup-db-to-scaleway.sh"
BASH = shutil.which("bash") or "/bin/bash"


def write_stub(stubs: Path, name: str, body: str) -> None:
    stub = stubs / name
    stub.write_text(f"#!/bin/sh\n{body}")
    stub.chmod(0o755)


def run_with_token_status(
    tmp_path: Path, status: str, scalingo_body: str | None = None
) -> tuple[int, str, str]:
    stubs = tmp_path / "stubs"
    stubs.mkdir()
    write_stub(stubs, "curl", f"cat > /dev/null\nprintf {status}\n")
    write_stub(
        stubs,
        "scalingo",
        scalingo_body or f"touch {tmp_path / 'scalingo-called'}\nexit 1\n",
    )
    write_stub(stubs, "sleep", f'echo "$1" >> {tmp_path / "sleeps"}\n')
    write_stub(stubs, "aws", f'cat "$3" > {tmp_path / "uploaded"}\n')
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


def failing_downloads(tmp_path: Path, failures: int) -> str:
    downloads = tmp_path / "downloads"
    return f"""[ "$1" = login ] && exit 0
echo download >> {downloads}
while [ "$1" != --output ]; do shift; done
if [ "$(wc -l < {downloads})" -le {failures} ]; then
  echo partial > "$2/partial.tar.gz"
  exit 1
fi
[ -e "$2/partial.tar.gz" ] && exit 1
echo complete > "$2/backup.tar.gz"
"""


def test_retries_a_failed_download(tmp_path):
    exit_code, stderr, _ = run_with_token_status(
        tmp_path, "200", failing_downloads(tmp_path, failures=2)
    )

    assert exit_code == 0
    assert "attempt 2/3" in stderr
    assert (tmp_path / "sleeps").read_text().split() == ["30", "30"]
    assert (tmp_path / "uploaded").read_text() == "complete\n"


def test_gives_up_after_three_failed_downloads(tmp_path):
    exit_code, stderr, _ = run_with_token_status(
        tmp_path, "200", failing_downloads(tmp_path, failures=3)
    )

    assert exit_code == 1
    assert "attempt 3/3" in stderr
    assert len((tmp_path / "downloads").read_text().split()) == 3
    assert not (tmp_path / "uploaded").exists()


def test_web_copy_is_identical():
    assert WEB_COPY.read_bytes() == SCRIPT.read_bytes()
