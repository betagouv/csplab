#!/usr/bin/env python3
import argparse
import logging
import os
import re
import sys
import time
from datetime import UTC, datetime, timedelta

import boto3
from botocore.exceptions import ClientError, EndpointConnectionError

logger = logging.getLogger("s3-setup")

LOCAL_ENDPOINT_URL = re.compile(r"http://(localhost|127\.0\.0\.1)(:\d{1,5})?/?")
PURGE_MIN_AGE = timedelta(hours=1)


def client(endpoint_url: str, access_key: str, secret_key: str, region: str):
    return boto3.client(
        "s3",
        endpoint_url=endpoint_url,
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        region_name=region,
    )


def wait_for_s3(s3, endpoint_url: str, max_retries: int = 30, delay: int = 2) -> bool:
    logger.info("🔍 Vérification de la disponibilité de RustFS sur %s...", endpoint_url)
    for attempt in range(max_retries):
        try:
            s3.list_buckets()
            logger.info("✅ RustFS est accessible")
            return True
        except EndpointConnectionError:
            if attempt < max_retries - 1:
                time.sleep(delay)
            else:
                logger.error(
                    "❌ RustFS n'est pas accessible après %d tentatives", max_retries
                )
                return False
    return False


def create_bucket_if_missing(s3, bucket_name: str) -> None:
    try:
        s3.head_bucket(Bucket=bucket_name)
        logger.info("✅ Le bucket '%s' existe déjà", bucket_name)
        return
    except ClientError:
        pass
    logger.info("🔧 Création du bucket '%s'...", bucket_name)
    s3.create_bucket(Bucket=bucket_name)
    logger.info("✅ Bucket '%s' créé avec succès", bucket_name)


def purge_refusal(endpoint_url: str, bucket_name: str) -> str | None:
    if not LOCAL_ENDPOINT_URL.fullmatch(endpoint_url):
        return (
            f"--purge refusé : l'adresse '{endpoint_url}' n'est pas celle d'un RustFS "
            "local (http://localhost ou http://127.0.0.1, port facultatif)"
        )
    if not bucket_name.endswith("-test"):
        return f"--purge refusé : le bucket '{bucket_name}' n'a pas le suffixe -test"
    return None


def purge_old_objects(s3, bucket_name: str, now: datetime) -> None:
    threshold = now - PURGE_MIN_AGE
    deleted = kept = 0
    for page in s3.get_paginator("list_objects_v2").paginate(Bucket=bucket_name):
        contents = page.get("Contents", [])
        old = [{"Key": o["Key"]} for o in contents if o["LastModified"] < threshold]
        kept += len(contents) - len(old)
        if old:
            response = s3.delete_objects(
                Bucket=bucket_name, Delete={"Objects": old, "Quiet": True}
            )
            errors = response.get("Errors", [])
            for error in errors:
                logger.warning(
                    "⚠️ '%s' non supprimé : %s %s",
                    error["Key"],
                    error["Code"],
                    error["Message"],
                )
            deleted += len(old) - len(errors)
    logger.info(
        "🧹 Bucket '%s' : %d objet(s) de plus de %s supprimé(s), %d gardé(s)",
        bucket_name,
        deleted,
        PURGE_MIN_AGE,
        kept,
    )


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s %(asctime)s [s3-setup] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    parser = argparse.ArgumentParser(
        description="Crée le bucket S3 s'il n'existe pas ; avec --purge, supprime "
        "ses objets de plus d'une heure (bucket -test d'un hôte local seulement)"
    )
    parser.add_argument(
        "--bucket-name",
        default=os.getenv("WEB_S3_CANDIDATURE_DOCUMENTS_BUCKET_NAME"),
    )
    parser.add_argument("--purge", action="store_true")
    args = parser.parse_args()
    if not args.bucket_name:
        parser.error(
            "--bucket-name est requis (ou définissez "
            "WEB_S3_CANDIDATURE_DOCUMENTS_BUCKET_NAME)"
        )

    endpoint_url = os.getenv("WEB_S3_ENDPOINT_URL", "http://localhost:9000")
    if args.purge:
        refusal = purge_refusal(endpoint_url, args.bucket_name)
        if refusal:
            parser.error(refusal)

    s3 = client(
        endpoint_url,
        os.getenv("WEB_S3_ACCESS_KEY_ID", "rustfsadmin"),
        os.getenv("WEB_S3_SECRET_ACCESS_KEY", "rustfsadmin"),
        os.getenv("WEB_S3_REGION_NAME", "us-east-1"),
    )
    if not wait_for_s3(s3, endpoint_url):
        sys.exit(1)
    create_bucket_if_missing(s3, args.bucket_name)
    if args.purge:
        purge_old_objects(s3, args.bucket_name, datetime.now(UTC))


if __name__ == "__main__":
    main()
