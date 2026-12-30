import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from referentiel.entities.news import Manifest, News, content_digest
from referentiel.exceptions.news_errors import UnsupportedVersionError

EXAMPLES = Path(__file__).parent / "examples"
COMPLETE_NEWS = EXAMPLES / "news" / "0b8f6a52-3c1d-4e7f-9a24-5d6c7e8f9012.json"


@pytest.fixture
def data():
    return json.loads(COMPLETE_NEWS.read_bytes())


def read_news(data):
    return News.model_validate_json(json.dumps(data))


def test_complete_news_is_written_and_read_back_identically(data):
    news = read_news(data)

    payload = news.model_dump_json()

    assert json.loads(payload) == data
    assert News.model_validate_json(payload) == news


def test_same_content_in_another_timezone_has_the_same_digest(data):
    news = read_news(data | {"published_at": "2026-11-02T08:00:00Z"})
    same_news = read_news(data | {"published_at": "2026-11-02T09:00:00+01:00"})

    assert content_digest(news.model_dump_json().encode()) == content_digest(
        same_news.model_dump_json().encode()
    )


def test_missing_alt_is_refused(data):
    del data["image"]["alt"]

    with pytest.raises(ValidationError, match=r"image\.alt"):
        read_news(data)


@pytest.mark.parametrize("alt", ["", "  "], ids=["empty", "blank"])
def test_empty_alt_is_refused(data, alt):
    data["image"]["alt"] = alt

    with pytest.raises(ValidationError, match=r"image\.alt"):
        read_news(data)


def test_null_alt_declares_a_decorative_image(data):
    data["image"]["alt"] = None

    assert read_news(data).image.alt is None


def test_image_block_without_alt_is_refused(data):
    image = {key: value for key, value in data["image"].items() if key != "alt"}
    data["body"] = [{"type": "image", "image": image}]

    with pytest.raises(ValidationError, match=r"image\.alt"):
        read_news(data)


def test_block_without_type_is_refused(data):
    data["body"] = [{"text": "Au programme"}]

    with pytest.raises(ValidationError, match="discriminator"):
        read_news(data)


def test_unknown_field_is_ignored(data):
    assert read_news(data | {"reading_time": 3}) == read_news(data)


def test_unknown_block_is_ignored(data):
    expected = read_news(data)
    data["body"].insert(1, {"type": "video", "url": "https://www.example.com/film"})

    assert read_news(data) == expected


@pytest.mark.parametrize("model", [News, Manifest])
def test_unsupported_version_is_refused_before_other_fields(model):
    with pytest.raises(UnsupportedVersionError) as error:
        model.model_validate_json('{"version": 2}')

    assert error.value.message == (
        f"{model.__name__}: format version 2 is not supported (supported version: 1)"
    )


def test_missing_version_is_refused(data):
    del data["version"]

    with pytest.raises(ValidationError, match="version"):
        read_news(data)


def test_manifest_accepts_an_unknown_content_type():
    entry = {
        "content_type": "territory",
        "id": "7d1e2f30-4a5b-4c6d-8e7f-901a2b3c4d5e",
        "digest": content_digest(b"{}"),
    }

    manifest = Manifest.model_validate_json(
        json.dumps({"version": 1, "entries": [entry]})
    )

    assert manifest.entries[0].content_type == "territory"


@pytest.mark.parametrize(
    "name",
    [f"images/{'a' * 64}.webp", "atelier.webp", f"{'a' * 64}.gif"],
    ids=["folder", "original_name", "extension"],
)
def test_image_name_other_than_a_digest_is_refused(data, name):
    data["image"]["name"] = name

    with pytest.raises(ValidationError, match=r"image\.name"):
        read_news(data)


def test_accented_slug_is_refused(data):
    with pytest.raises(ValidationError, match="slug"):
        read_news(data | {"slug": "événement"})


@pytest.mark.parametrize("field", ["published_at", "expires_at"])
def test_datetime_without_timezone_is_refused(data, field):
    with pytest.raises(ValidationError, match=field):
        read_news(data | {field: "2026-11-02T09:00:00"})


def test_external_url_other_than_http_is_refused(data):
    with pytest.raises(ValidationError, match="external_url"):
        read_news(data | {"external_url": "ftp://www.example.com/guide"})


def test_link_block_other_than_http_is_refused(data):
    data["body"] = [
        {"type": "link", "label": "Guide", "url": "ftp://www.example.com/guide"}
    ]

    with pytest.raises(ValidationError, match=r"link\.url"):
        read_news(data)


def test_examples_match_their_manifest():
    manifest = Manifest.model_validate_json((EXAMPLES / "manifest.json").read_bytes())
    payloads = {
        path.stem: path.read_bytes() for path in (EXAMPLES / "news").glob("*.json")
    }

    assert {str(entry.id): entry.digest for entry in manifest.entries} == {
        name: content_digest(payload) for name, payload in payloads.items()
    }
    for name, payload in payloads.items():
        assert str(News.model_validate_json(payload).id) == name
