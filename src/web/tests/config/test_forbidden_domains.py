import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[4]

FORBIDDEN_DOMAINS = [
    ".".join(["demo", "csplab", "beta", "gouv", "fr"]),
]


@pytest.mark.parametrize("domain", FORBIDDEN_DOMAINS)
def test_forbidden_domain_is_absent_from_repository(domain):
    result = subprocess.run(  # noqa: S603
        ["git", "grep", "--fixed-strings", "--ignore-case", "-I", "-n", domain],  # noqa: S607
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 1, result.stdout or result.stderr
