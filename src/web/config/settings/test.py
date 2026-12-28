import os
from pathlib import Path
from typing import cast

from config.settings.base import *  # noqa E402 F403

# Give each pytest-xdist worker its own Redis DB. Django's RedisCache.clear()
# runs FLUSHDB, which ignores KEY_PREFIX and wipes the whole db, so a key
# prefix alone isn't enough to keep parallel workers from clobbering each
# other's throttle counters; a dedicated db per worker is.
_xdist_worker = os.environ.get("PYTEST_XDIST_WORKER", "gw0")
_worker_index = (
    int(_xdist_worker.removeprefix("gw")) if _xdist_worker.startswith("gw") else 0
)
CACHES["default"]["LOCATION"] = (  # noqa: F405
    f"{env.str('REDIS_URL')}/?db={int(REDIS_CACHE_DB) + 1 + _worker_index}"  # noqa: F405
)

STORAGES = {
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
    "candidature_documents": {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "bucket_name": "csplab-candidature-documents-test",
            "endpoint_url": "http://localhost:9000",
            "region_name": "us-east-1",
            "access_key": "rustfsadmin",
            "secret_key": "rustfsadmin",
            "default_acl": "private",
            "querystring_auth": False,
            "file_overwrite": False,
            "signature_version": "s3v4",
            "addressing_style": "path",
        },
    },
}

# PBKDF2 costs ~100 ms per hash; every factory-built user pays it.
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

# Override third-party API endpoints
PISTE_OAUTH_BASE_URL = "https://fake-piste-oauth.example.com"

INGRES_BASE_URL = "https://fake-ingres-api.example.com/path"
INGRES_CLIENT_ID = "fake-client-id"
INGRES_CLIENT_SECRET = "fake-client-secret"  # noqa S105

ALBERT_API_BASE_URL = "https://fake-albert.example.com"
ALBERT_API_KEY = "test-api-key"

PROCONNECT_CLIENT_ID = "fake-client-id"
PROCONNECT_CLIENT_SECRET = "fake-client-secret"  # noqa S105
PROCONNECT_BASE_URL = "https://fake-proconnect.example.com"
PROCONNECT_LOGIN_FLAG = True
PROCONNECT_LOGIN_ENABLED = True

FRET_ENABLED = True
if "widget_tweaks" not in INSTALLED_APPS:  # noqa: F405
    INSTALLED_APPS.append("widget_tweaks")  # noqa: F405

INGESTION_API_KEY = "test-ingestion-api-key"
# A None rate disables the throttle. Otherwise every test rejecting a key would
# share one counter per worker (most send no X-Real-IP) and unrelated tests
# would get a 429. Tests covering this throttle patch their own rate.
_throttle_rates = cast(dict[str, str | None], REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"])  # noqa: F405
_throttle_rates["auth_rejection"] = None

SENTRY_DNS = "example.com"

EMAIL_BACKEND = "anymail.backends.test.EmailBackend"
EMAIL_RECIPIENT_ALLOWED_DOMAINS = ["*"]
_template_dirs = cast(list[Path], TEMPLATES[0]["DIRS"])  # noqa: F405
_template_dirs.append(BASE_DIR / "tests" / "templates")  # noqa: F405

# Huey namespaces its Redis keys (queue, schedule, task locks) by `name`, so
# give each pytest-xdist worker its own to keep parallel workers from
# contending for the same locks.
HUEY["immediate"] = False  # noqa: F405
HUEY["name"] = f"{HUEY['name']}-{_xdist_worker}"  # noqa: F405
