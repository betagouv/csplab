import pytest

from config.s3_endpoint import split_bucket_from_endpoint


def test_moves_the_bucket_from_the_endpoint_host_to_the_key_prefix():
    assert split_bucket_from_endpoint(
        "https://csplab-documents-demo.s3.fr-par.scw.cloud", "csplab-documents-demo"
    ) == ("https://s3.fr-par.scw.cloud", "csplab-documents-demo")


@pytest.mark.parametrize(
    "endpoint_url",
    [
        "https://s3.fr-par.scw.cloud",
        "http://localhost:9000",
        "https://csplab-documents-demo-old.s3.fr-par.scw.cloud",
    ],
)
def test_keeps_an_endpoint_without_the_bucket_host(endpoint_url):
    assert split_bucket_from_endpoint(endpoint_url, "csplab-documents-demo") == (
        endpoint_url,
        "",
    )
