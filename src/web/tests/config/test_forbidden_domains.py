import subprocess
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]


def test_old_demo_domain_is_absent_from_repository():
    result = subprocess.run(
        ["git", "grep", "-I", "-n", "-i", "demo[.]csplab[.]beta[.]gouv[.]fr"],  # noqa: S607
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 1, result.stdout or result.stderr
