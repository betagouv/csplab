from typing import Any

from botocore.config import Config


def _client_config(
    *, connect_timeout: int, read_timeout: int, max_attempts: int
) -> Config:
    return Config(
        connect_timeout=connect_timeout,
        read_timeout=read_timeout,
        retries={"total_max_attempts": max_attempts},
        signature_version="s3v4",
        s3={"addressing_style": "path"},
    )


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
    client_configs = {
        "editorial": _client_config(connect_timeout=5, read_timeout=10, max_attempts=2),
        # Read while a visitor waits: a silent storage must not hold a web worker.
        "editorial_images": _client_config(
            connect_timeout=1, read_timeout=2, max_attempts=1
        ),
    }
    return {
        alias: {
            "BACKEND": "storages.backends.s3.S3Storage",
            "OPTIONS": {
                "bucket_name": bucket_name,
                "endpoint_url": endpoint_url,
                "region_name": region_name,
                "access_key": access_key,
                "secret_key": secret_key,
                "client_config": client_config,
            },
        }
        for alias, client_config in client_configs.items()
    }
