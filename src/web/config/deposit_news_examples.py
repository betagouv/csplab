import os
from pathlib import Path

from config.setup_s3 import client, create_bucket_if_missing

EXAMPLES = Path(__file__).resolve().parents[3] / "libs/referentiel/tests/examples"
IMAGES = Path(__file__).resolve().parent / "news_examples"


def deposit_news_examples(s3, bucket_name: str) -> None:
    for path in IMAGES.iterdir():
        s3.upload_file(str(path), bucket_name, f"images/{path.name}")
    for path in (EXAMPLES / "news").glob("*.json"):
        s3.upload_file(str(path), bucket_name, f"news/{path.name}")
    s3.upload_file(str(EXAMPLES / "manifest.json"), bucket_name, "manifest.json")


def main() -> None:
    bucket_name = os.environ["WEB_EDITORIAL_S3_BUCKET_NAME"]
    s3 = client("http://localhost:9000", "rustfsadmin", "rustfsadmin", "us-east-1")
    create_bucket_if_missing(s3, bucket_name)
    deposit_news_examples(s3, bucket_name)


if __name__ == "__main__":
    main()
