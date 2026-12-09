from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import storages
from storages.backends.s3 import S3Storage


def test_candidature_documents_storage_roundtrip():
    storage = storages["candidature_documents"]
    name = storage.save("smoke-test.txt", ContentFile(b"hello"))
    try:
        assert storage.exists(name)
        with storage.open(name) as f:
            assert f.read() == b"hello"
    finally:
        storage.delete(name)


def test_candidature_documents_keys_can_start_with_the_bucket_name():
    options = settings.STORAGES["candidature_documents"]["OPTIONS"]
    bucket_name = options["bucket_name"]
    storage = S3Storage(**{**options, "location": bucket_name})
    name = storage.save("smoke-test.txt", ContentFile(b"hello"))
    try:
        storage.bucket.Object(f"{bucket_name}/{name}").load()
    finally:
        storage.delete(name)
