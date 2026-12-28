import pytest
from django.core.files.base import ContentFile
from django.core.files.storage import storages
from django.http import HttpResponse
from whitenoise.middleware import WhiteNoiseMiddleware


def test_candidature_documents_storage_roundtrip():
    storage = storages["candidature_documents"]
    name = storage.save("smoke-test.txt", ContentFile(b"hello"))
    try:
        assert storage.exists(name)
        with storage.open(name) as f:
            assert f.read() == b"hello"
    finally:
        storage.delete(name)


@pytest.mark.parametrize(
    ("path", "immutable"),
    [
        ("frontend/assets/main-kXbybZpI.js", True),
        ("css/main.0123456789ab.css", True),
        ("frontend/manifest.json", False),
        ("css/main.css", False),
    ],
)
def test_only_hashed_files_are_immutable(path, immutable, tmp_path, settings, rf):
    static_file = tmp_path / path
    static_file.parent.mkdir(parents=True)
    static_file.touch()
    settings.STATIC_ROOT = tmp_path
    middleware = WhiteNoiseMiddleware(lambda request: HttpResponse(status=404))

    response = middleware(rf.get(f"/static/{path}"))

    assert ("immutable" in response["Cache-Control"]) is immutable
