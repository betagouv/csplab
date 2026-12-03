import os
import shutil
import socket
import subprocess
import time
from pathlib import Path

import pytest

ASTRO_ENTRY = (
    Path(__file__).resolve().parents[5] / "candidate-front/dist/server/entry.mjs"
)


@pytest.fixture(autouse=True)
def _database(transactional_db) -> None:
    pass


def _free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


@pytest.fixture(scope="session")
def astro_url(live_server):
    port = _free_port()
    url = f"http://127.0.0.1:{port}"
    server = subprocess.Popen(  # noqa: S603
        [shutil.which("node") or "node", str(ASTRO_ENTRY)],
        env={
            **os.environ,
            "DJANGO_URL": live_server.url,
            "HOST": "127.0.0.1",
            "PORT": str(port),
        },
    )
    deadline = time.monotonic() + 10
    while True:
        try:
            socket.create_connection(("127.0.0.1", port), timeout=1).close()
            break
        except OSError:
            if time.monotonic() > deadline:
                server.terminate()
                raise
            time.sleep(0.1)
    yield url
    server.terminate()
    server.wait()


@pytest.fixture
def offers_url(astro_url) -> str:
    return f"{astro_url}/offres"
