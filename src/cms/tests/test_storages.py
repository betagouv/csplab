import pytest

from config.settings._storages import editorial_storages


@pytest.mark.parametrize("missing", [None, "bucket_name", "access_key", "secret_key"])
def test_editorial_storage_needs_all_settings(missing):
    values = {
        "bucket_name": "editorial",
        "access_key": "writer",
        "secret_key": "writer-secret",
        "endpoint_url": "https://s3.example.com",
        "region_name": "fr-par",
    }

    storages = editorial_storages(**{**values, **({missing: ""} if missing else {})})

    assert ("editorial" in storages) is (missing is None)
