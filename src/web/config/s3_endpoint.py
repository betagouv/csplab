from urllib.parse import urlsplit, urlunsplit


def split_bucket_from_endpoint(endpoint_url: str, bucket_name: str) -> tuple[str, str]:
    parts = urlsplit(endpoint_url)
    bucket_host_prefix = f"{bucket_name}."
    if not (parts.hostname or "").startswith(bucket_host_prefix):
        return endpoint_url, ""
    netloc = parts.netloc.removeprefix(bucket_host_prefix)
    return urlunsplit(parts._replace(netloc=netloc)), bucket_name
