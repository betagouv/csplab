import logging
import shlex
import sys
import tomllib
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from botocore.exceptions import ClientError
from botocore.stub import Stubber
from django.conf import settings

from config.setup_s3 import client, main, purge_old_objects, purge_refusal

LOCAL_ENDPOINT = "http://localhost:9000"
ARGPARSE_USAGE_ERROR = 2


@pytest.mark.parametrize(
    "endpoint_url",
    [
        "https://exemple.invalid",
        "http://remote.example\\@localhost:9000",
        "http://localhost@remote.example",
        "http://[::1",
        "http://localhost.evil",
        "http://127a0.0.1",
        "http://localhost:9000/x",
    ],
)
def test_purge_refusal_names_a_non_local_endpoint(endpoint_url):
    refusal = purge_refusal(endpoint_url, "csplab-candidature-documents-test")

    assert refusal is not None
    assert endpoint_url in refusal


def test_purge_refusal_names_a_bucket_without_test_suffix():
    refusal = purge_refusal(LOCAL_ENDPOINT, "csplab-candidature-documents-dev")

    assert refusal is not None
    assert "csplab-candidature-documents-dev" in refusal
    assert purge_refusal(LOCAL_ENDPOINT, "csplab-candidature-documents-test") is None


def test_purge_task_targets_the_test_storage():
    mise = tomllib.loads((settings.BASE_DIR / "mise.toml").read_text())
    task = mise["tasks"]["s3:purge"]
    argv = shlex.split(task["run"])
    options = settings.STORAGES["candidature_documents"]["OPTIONS"]

    assert argv[argv.index("--bucket-name") + 1] == options["bucket_name"]
    assert task["env"]["WEB_S3_ENDPOINT_URL"] == options["endpoint_url"]


@pytest.fixture
def s3():
    return client(LOCAL_ENDPOINT, "rustfsadmin", "rustfsadmin", "us-east-1")


def keys(s3, bucket_name: str) -> list[str]:
    return [
        obj["Key"]
        for page in s3.get_paginator("list_objects_v2").paginate(Bucket=bucket_name)
        for obj in page.get("Contents", [])
    ]


def bucket_exists(s3, bucket_name: str) -> bool:
    try:
        s3.head_bucket(Bucket=bucket_name)
    except ClientError:
        return False
    return True


def empty_and_delete_bucket(s3, bucket_name: str) -> None:
    objects = [{"Key": key} for key in keys(s3, bucket_name)]
    if objects:
        s3.delete_objects(Bucket=bucket_name, Delete={"Objects": objects})
    s3.delete_bucket(Bucket=bucket_name)


@pytest.fixture
def disposable_bucket(s3):
    bucket_name = f"setup-s3-{uuid4().hex[:8]}-test"
    s3.create_bucket(Bucket=bucket_name)
    yield bucket_name
    empty_and_delete_bucket(s3, bucket_name)


def test_main_refuses_to_purge_before_reaching_s3(monkeypatch, capsys, s3):
    bucket_name = f"setup-s3-{uuid4().hex[:8]}-dev"
    monkeypatch.setenv("WEB_S3_ENDPOINT_URL", LOCAL_ENDPOINT)
    monkeypatch.setenv("WEB_S3_ACCESS_KEY_ID", "rustfsadmin")
    monkeypatch.setenv("WEB_S3_SECRET_ACCESS_KEY", "rustfsadmin")
    monkeypatch.setenv("WEB_S3_REGION_NAME", "us-east-1")
    monkeypatch.setattr(
        sys, "argv", ["setup_s3.py", "--purge", "--bucket-name", bucket_name]
    )

    try:
        with pytest.raises(SystemExit) as exc_info:
            main()

        assert exc_info.value.code == ARGPARSE_USAGE_ERROR
        assert bucket_name in capsys.readouterr().err
        assert not bucket_exists(s3, bucket_name)
    finally:
        if bucket_exists(s3, bucket_name):
            empty_and_delete_bucket(s3, bucket_name)


def test_purge_keeps_objects_younger_than_one_hour(s3, disposable_bucket):
    s3.put_object(Bucket=disposable_bucket, Key="recent", Body=b"recent")
    deposited_at = s3.head_object(Bucket=disposable_bucket, Key="recent")[
        "LastModified"
    ]

    purge_old_objects(s3, disposable_bucket, now=deposited_at + timedelta(minutes=59))

    assert keys(s3, disposable_bucket) == ["recent"]


def test_purge_deletes_objects_older_than_one_hour(s3, disposable_bucket):
    s3.put_object(Bucket=disposable_bucket, Key="old", Body=b"old")
    deposited_at = s3.head_object(Bucket=disposable_bucket, Key="old")["LastModified"]

    purge_old_objects(s3, disposable_bucket, now=deposited_at + timedelta(minutes=61))

    assert keys(s3, disposable_bucket) == []


def test_purge_logs_and_discounts_the_keys_the_server_refused(s3, caplog):
    caplog.set_level(logging.INFO, logger="s3-setup")
    now = datetime.now(UTC)
    two_hours_ago = now - timedelta(hours=2)
    with Stubber(s3) as stub:
        stub.add_response(
            "list_objects_v2",
            {
                "Contents": [
                    {"Key": "supprime", "LastModified": two_hours_ago},
                    {"Key": "verrouille", "LastModified": two_hours_ago},
                ]
            },
            {"Bucket": "stub-test"},
        )
        stub.add_response(
            "delete_objects",
            {
                "Errors": [
                    {
                        "Key": "verrouille",
                        "Code": "AccessDenied",
                        "Message": "Access Denied",
                    }
                ]
            },
            {
                "Bucket": "stub-test",
                "Delete": {
                    "Objects": [{"Key": "supprime"}, {"Key": "verrouille"}],
                    "Quiet": True,
                },
            },
        )

        purge_old_objects(s3, "stub-test", now=now)

    assert caplog.messages == [
        "⚠️ 'verrouille' non supprimé : AccessDenied Access Denied",
        "🧹 Bucket 'stub-test' : 1 objet(s) de plus de 1:00:00 supprimé(s), 0 gardé(s)",
    ]
