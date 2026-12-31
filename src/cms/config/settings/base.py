from pathlib import Path

import environ

from config.settings._storages import editorial_storages

BASE_DIR = Path(__file__).resolve().parent.parent.parent

env = environ.Env(
    CMS_ALLOWED_HOSTS=(list, []),
    CMS_EDITORIAL_S3_BUCKET_NAME=(str, ""),
    CMS_EDITORIAL_S3_ACCESS_KEY_ID=(str, ""),
    CMS_EDITORIAL_S3_SECRET_ACCESS_KEY=(str, ""),
    CMS_EDITORIAL_S3_ENDPOINT_URL=(str, ""),
    CMS_EDITORIAL_S3_REGION_NAME=(str, ""),
)
env.prefix = "CMS_"

DEBUG = False
SECRET_KEY = env.str("SECRET_KEY")
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS")

SESSION_COOKIE_NAME = "cms_sessionid"
SESSION_COOKIE_SECURE = True
# RGAA 13.1 : toute limite de temps de session doit être d'au moins 20 h
SESSION_COOKIE_AGE = 60 * 60 * 24
CSRF_COOKIE_NAME = "cms_csrftoken"
CSRF_COOKIE_SECURE = True

INSTALLED_APPS = [
    "news",
    "users",
    "wagtail.admin",
    "wagtail.images",
    "wagtail.search",
    "wagtail.sites",
    "wagtail.snippets",
    "wagtail.users",
    "wagtail",
    "taggit",
    "dsfr",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.messages",
    "django.contrib.postgres",
    "django.contrib.sessions",
    "django.contrib.staticfiles",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

DATABASES = {"default": env.db("DATABASE_URL")}

AUTH_USER_MODEL = "users.User"
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"  # noqa: E501
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 14},
    },
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "fr"
LANGUAGES = [("fr", "Français")]
TIME_ZONE = "Europe/Paris"
USE_TZ = True

STATIC_URL = "/static/"
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    **editorial_storages(
        bucket_name=env.str("EDITORIAL_S3_BUCKET_NAME"),
        access_key=env.str("EDITORIAL_S3_ACCESS_KEY_ID"),
        secret_key=env.str("EDITORIAL_S3_SECRET_ACCESS_KEY"),
        endpoint_url=env.str("EDITORIAL_S3_ENDPOINT_URL"),
        region_name=env.str("EDITORIAL_S3_REGION_NAME"),
    ),
}

WAGTAIL_SITE_NAME = "Outil éditorial"
WAGTAILADMIN_BASE_URL = env.str("BASE_URL")
WAGTAILIMAGES_EXTENSIONS = ["jpg", "jpeg", "png", "webp"]
WAGTAILIMAGES_MAX_UPLOAD_SIZE = 5 * 1024 * 1024
WAGTAIL_ALLOW_UNICODE_SLUGS = False
WAGTAIL_ENABLE_UPDATE_CHECK = False
WAGTAIL_GRAVATAR_PROVIDER_URL = None
WAGTAIL_PASSWORD_RESET_ENABLED = False
WAGTAILADMIN_PERMITTED_LANGUAGES = LANGUAGES
