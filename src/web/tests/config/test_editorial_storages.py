import pytest

from config.settings._storages import editorial_storages

COMPLETE = {
    "bucket_name": "editorial",
    "access_key": "reader",
    "secret_key": "reader-secret",
    "endpoint_url": "https://s3.example.com",
    "region_name": "fr-par",
}


@pytest.mark.parametrize(
    ("missing", "is_configured"),
    [
        ({}, True),
        ({"bucket_name": ""}, False),
        ({"access_key": ""}, False),
        ({"secret_key": ""}, False),
    ],
    ids=["complete", "no-bucket", "no-access-key", "no-secret-key"],
)
def test_editorial_storage_needs_all_settings(missing, is_configured):
    storages = editorial_storages(**{**COMPLETE, **missing})

    assert ("editorial" in storages) is is_configured
