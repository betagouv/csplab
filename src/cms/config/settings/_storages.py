from typing import Any

from botocore.config import Config


def editorial_storages(
    *,
    bucket_name: str,
    access_key: str,
    secret_key: str,
    endpoint_url: str,
    region_name: str,
) -> dict[str, Any]:
    if not (bucket_name and access_key and secret_key):
        return {}
    return {
        "editorial": {
            "BACKEND": "storages.backends.s3.S3Storage",
            "OPTIONS": {
                "bucket_name": bucket_name,
                "endpoint_url": endpoint_url,
                "region_name": region_name,
                "access_key": access_key,
                "secret_key": secret_key,
                # The editor waits for the export: give up quickly
                "client_config": Config(
                    connect_timeout=2,
                    read_timeout=5,
                    retries={"total_max_attempts": 1},
                    signature_version="s3v4",
                    s3={"addressing_style": "path"},
                ),
            },
        }
    }
