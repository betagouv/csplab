import logging
import socket
import time
from contextlib import suppress
from threading import Thread

import pytest

from application.editorial.errors.application_errors_editorial import NewsImageNotFound
from application.editorial.services import news_images
from application.editorial.services.news_images import can_show_images, get_online_image
from config.settings._storages import editorial_storages
from infrastructure.factories.editorial.news_django_factory import NewsDjangoFactory
from tests.utils.editorial_images import image
from tests.utils.editorial_storage import RUSTFS

SLOWEST_READ_SECONDS = 4


def create_news(name: str):
    return NewsDjangoFactory(content={"image": image(name)}).id


def levels(logs) -> list[int]:
    return [record.levelno for record in logs.records]


@pytest.mark.parametrize("status", [None, 503], ids=["unreachable", "server-error"])
def test_outage_stops_the_calls_and_is_reported_once(
    db, editorial_bucket, editorial_logs, status
):
    name = editorial_bucket.put_image(b"image")
    news_id = create_news(name)
    editorial_bucket.fail(f"images/{name}", status)

    for _ in range(3):
        with pytest.raises(NewsImageNotFound):
            get_online_image(news_id, name)

    assert editorial_bucket.requests == [f"images/{name}"]
    assert levels(editorial_logs) == [logging.ERROR]
    assert not can_show_images()


def test_images_come_back_when_the_pause_ends(db, editorial_bucket, monkeypatch):
    monkeypatch.setattr(news_images, "PAUSE_SECONDS", 1)
    name = editorial_bucket.put_image(b"image")
    news_id = create_news(name)
    editorial_bucket.fail(f"images/{name}")
    with pytest.raises(NewsImageNotFound):
        get_online_image(news_id, name)
    editorial_bucket.recover(f"images/{name}")

    time.sleep(1.1)

    assert get_online_image(news_id, name) == b"image"


def test_missing_image_does_not_hide_the_others(db, editorial_bucket, editorial_logs):
    missing, other = "0" * 64 + ".png", editorial_bucket.put_image(b"image")
    with pytest.raises(NewsImageNotFound):
        get_online_image(create_news(missing), missing)

    assert get_online_image(create_news(other), other) == b"image"
    assert levels(editorial_logs) == [logging.ERROR]


def _never_answer(connection: socket.socket) -> None:
    while connection.recv(65536):
        pass


def _answer_slowly(connection: socket.socket) -> None:
    connection.recv(65536)
    connection.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 200000\r\n\r\n")
    for _ in range(200):
        connection.sendall(b"x" * 1000)
        time.sleep(0.1)


@pytest.mark.parametrize("answer", [_never_answer, _answer_slowly])
def test_slow_storage_does_not_hold_the_site(db, settings, editorial_logs, answer):
    server = socket.create_server(("127.0.0.1", 0))

    def serve() -> None:
        with suppress(OSError):
            connection, _ = server.accept()
            with connection:
                answer(connection)

    Thread(target=serve, daemon=True).start()
    endpoint_url = f"http://127.0.0.1:{server.getsockname()[1]}"
    settings.STORAGES = {
        **settings.STORAGES,
        **editorial_storages(
            bucket_name="slow",
            region_name="us-east-1",
            **{**RUSTFS, "endpoint_url": endpoint_url},
        ),
    }
    name = f"{'0' * 64}.webp"
    news_id = create_news(name)

    start = time.monotonic()
    with server, pytest.raises(NewsImageNotFound):
        get_online_image(news_id, name)

    assert time.monotonic() - start < SLOWEST_READ_SECONDS
    assert not can_show_images()
