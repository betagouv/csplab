import os
import secrets
from datetime import timedelta
from pathlib import Path

import environ
from django.utils.csp import CSP
from django.utils.translation import gettext_lazy as _

from config.logger_names import LoggerName
from config.settings._keys import require_min_key_length

BASE_DIR = Path(__file__).resolve().parent.parent.parent

env = environ.Env(
    WEB_ALLOWED_HOSTS=(list, ["localhost"]),
    WEB_LOG_LEVEL=(str, "INFO"),
    WEB_CSRF_TRUSTED_ORIGINS=(list, []),
    WEB_SENTRY_DSN=(str, ""),
    WEB_SENTRY_TRACES_SAMPLE_RATE=(float, 0.0),
    WEB_SENTRY_PROFILES_SAMPLE_RATE=(float, 0.0),
    WEB_PISTE_OAUTH_BASE_URL=(str, "https://fake-piste-oauth.example.com"),
    WEB_INGRES_BASE_URL=(str, "https://fake-ingres-api.example.com/path"),
    WEB_INGRES_CLIENT_ID=(str, "fake-client-id"),
    WEB_INGRES_CLIENT_SECRET=(str, "fake-client-secret"),
    WEB_EMBEDDING_DIMENSION=(int, 1024),
    WEB_ALBERT_API_BASE_URL=(str, "https://albert.api.etalab.gouv.fr"),
    WEB_ALBERT_API_KEY=(str, "albert-api-key"),
    WEB_ALBERT_MODEL=(str, "openweight-large"),
    WEB_ALBERT_OCR_DPI=(int, 200),
    WEB_OCR_API_KEY=(str, "fake-ocr-api-key"),
    WEB_OCR_BASE_URL=(str, "https://fake-ocr.example.com"),
    WEB_OPIK_API_KEY=(str, "opik-api-key"),
    WEB_INGESTION_API_KEY=(str, secrets.token_urlsafe(32)),
    WEB_INGESTION_API_KEY_ALLOWED_IP_RANGES=(list, []),
    WEB_PROCONNECT_CLIENT_ID=(str, "fake-client-id"),
    WEB_PROCONNECT_CLIENT_SECRET=(str, "fake-client-secret"),
    WEB_PROCONNECT_BASE_URL=(str, "https://fake-proconnect.example.com"),
    WEB_PROCONNECT_LOGIN_FLAG=(bool, False),
    WEB_TALLY_FORM_ID_RESULTS=(str, ""),
    WEB_TALLY_FORM_ID_NO_RESULTS=(str, ""),
    WEB_MATOMO_BASE_URL=(str, ""),
    WEB_MATOMO_SITE_ID=(int, 1),
    WEB_QDRANT_URL=(str, ""),
    WEB_QDRANT_API_KEY=(str, ""),
    WEB_REDIS_URL=(str, "redis://localhost:6379"),
    WEB_REDIS_DB=(str, "0"),
    WEB_REDIS_CACHE_DB=(str, "2"),
    WEB_ROBOTS_INDEXING=(bool, True),
    WEB_FRET_ENABLED=(bool, False),
    WEB_S3_ENDPOINT_URL=(str, "http://localhost:9000"),
    WEB_S3_REGION_NAME=(str, "us-east-1"),
    WEB_S3_ACCESS_KEY_ID=(str, "rustfsadmin"),
    WEB_S3_SECRET_ACCESS_KEY=(str, "rustfsadmin"),
    WEB_S3_CANDIDATURE_DOCUMENTS_BUCKET_NAME=(str, "csplab-candidature-documents-dev"),
    WEB_HEALTHCHECK_TOKEN=(str, ""),
    WEB_EMAIL_BACKEND=(str, "django.core.mail.backends.console.EmailBackend"),
    WEB_DEFAULT_FROM_EMAIL=(str, "CSPLab <notifications@csplab.incubateur.net>"),
    WEB_SCALEWAY_TEM_SECRET_KEY=(str, ""),
    WEB_SCALEWAY_TEM_PROJECT_ID=(str, ""),
    WEB_SCALEWAY_TEM_ACCESS_KEY=(str, ""),
    WEB_SCALEWAY_TEM_SNS_TOPIC_ARN=(str, ""),
    WEB_SCALEWAY_TEM_DOMAIN_ID=(str, ""),
    WEB_SCALEWAY_TEM_WEBHOOK_ID=(str, ""),
    WEB_EMAIL_RECIPIENT_ALLOWED_DOMAINS=(list, []),
)
env.prefix = "WEB_"

DEBUG = False
SECRET_KEY = env.str("SECRET_KEY")
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS")
# Private network domain name of the web containers, used by ingestion to reach
# web (see bin/start.sh). Injected by Scalingo only when the app is in a private
# network: 1.web.<app-id>.<pn-id>.private-network.internal. allows
# web.<app-id>.<pn-id>.private-network.internal only.
# https://doc.scalingo.com/platform/networking/private/concepts
if private_hostname := os.environ.get("SCALINGO_PRIVATE_HOSTNAME", "").rstrip("."):
    ALLOWED_HOSTS.append("web." + private_hostname.split(".", 2)[2])
SITE_ID = 1
# SHA of the deployed commit, injected by Scalingo at runtime, empty locally.
# Part of computed ETags, so a deploy that changes a response format never answers 304.
# https://doc.scalingo.com/platform/app/environment#runtime-environment-variables
DEPLOYED_VERSION = os.environ.get("CONTAINER_VERSION", "")

# SESSIONS
# ---------------------------------------
SESSION_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
# RGAA 13.1 : toute limite de temps de session doit être d'au moins 20 h
SESSION_COOKIE_AGE = 60 * 60 * 24  # 24 h depuis la dernière modification de la session
SESSION_SAVE_EVERY_REQUEST = False
SESSION_EXPIRE_AT_BROWSER_CLOSE = False  # True créerait une limite non contrôlée
CSRF_COOKIE_SECURE = True
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])

# SECURITY
# ---------------------------------------
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"
SECURE_CONTENT_TYPE_NOSNIFF = True

# Clickjacking
# ---------------------------------------
X_FRAME_OPTIONS = "DENY"

# Admin
# ---------------------------------------
# Require a verified TOTP device to log into the Django admin.
ADMIN_OTP_REQUIRED = True

# Application definition


INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.postgres",
    "django.contrib.sites",
    "django.contrib.redirects",
    "rest_framework",
    "rest_framework_simplejwt",
    "rest_framework_simplejwt.token_blacklist",
    "drf_spectacular",
    "django_htmx",
    "huey.contrib.djhuey",
    "anymail",
    "dsfr",
    "django_otp",
    "django_otp.plugins.otp_totp",
    "django_otp.plugins.otp_static",
    "infrastructure.django_apps.referentiel",
    "infrastructure.django_apps.ingestion",
    "infrastructure.django_apps.candidate",
    "infrastructure.django_apps.recruteur",
    "infrastructure.django_apps.messagerie",
    "infrastructure.django_apps.tag",
    "infrastructure.django_apps.users",
    "infrastructure.django_apps.commons",
    "infrastructure.django_apps.notifications",
    "presentation.ingestion",
    "presentation.candidate",
    "presentation.identite",
    "presentation.recruteur",
    "presentation.ats",
    "presentation.commons",
    "presentation.notifications",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django_otp.middleware.OTPMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.csp.ContentSecurityPolicyMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django_htmx.middleware.HtmxMiddleware",
    "django.contrib.redirects.middleware.RedirectFallbackMiddleware",
    "presentation.middleware.api_request_logger.ApiRequestLoggerMiddleware",
    "presentation.middleware.rate_limit_headers.RateLimitHeadersMiddleware",
    "presentation.middleware.candidate_redirect.CandidateRedirectMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [
            BASE_DIR / "presentation" / "templates",
        ],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.contrib.auth.context_processors.auth",
                "django.template.context_processors.request",
                "django.template.context_processors.csp",
                "django.template.context_processors.static",
                "django.contrib.messages.context_processors.messages",
                "dsfr.context_processors.site_config",
                "presentation.context_processors.matomo",
                "presentation.context_processors.proconnect",
                "presentation.context_processors.robots",
                "presentation.context_processors.skiplinks",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


# Database
DATABASES = {"default": env.db("DATABASE_URL")}


# Password validation
PASSWORD_MIN_LENGTH = 14
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"  # noqa E501
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": PASSWORD_MIN_LENGTH},
    },
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

AUTH_USER_MODEL = "users.UserModel"
LOGIN_URL = "identite:login"
LOGIN_REDIRECT_URL = "ats:ats_base"
LOGOUT_REDIRECT_URL = "identite:login"

AUTHENTICATION_BACKENDS = [
    "infrastructure.authentication.proconnect_backend.ProconnectBackend",
    "django.contrib.auth.backends.ModelBackend",
]

# Internationalization
LANGUAGE_CODE = "fr"
LANGUAGES = [
    ("fr", _("French")),
]
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True
LOCALE_PATHS = [BASE_DIR / "locale"]

# Static files (CSS, JavaScript, Images)

# let whitenoise manage checksum integrity
DSFR_USE_INTEGRITY_CHECKSUMS = False

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "static_collected"

VITE_DEV_ORIGIN = env.str("VITE_DEV_ORIGIN", default="http://localhost:5173")

STORAGES = {
    "staticfiles": {
        "BACKEND": "config.storages.ViteCompressedManifestStaticFilesStorage",
    },
    "candidature_documents": {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "bucket_name": env.str("S3_CANDIDATURE_DOCUMENTS_BUCKET_NAME"),
            "endpoint_url": env.str("S3_ENDPOINT_URL"),
            "region_name": env.str("S3_REGION_NAME"),
            "access_key": env.str("S3_ACCESS_KEY_ID"),
            "secret_key": env.str("S3_SECRET_ACCESS_KEY"),
            "default_acl": "private",
            "querystring_auth": False,
            "file_overwrite": False,
            "signature_version": "s3v4",
            "addressing_style": "path",
        },
    },
}

# Static files directory inside the package presentation app
STATIC_DIR = BASE_DIR / "presentation" / "static"
STATICFILES_DIRS = (STATIC_DIR,)

# Default primary key field type
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

SECURITY_CONTACT_EMAIL = "ops.csplab@beta.gouv.fr"

# Candidate application
CV_MAX_SIZE_MB = 5
CV_PROCESSING_POLL_INTERVAL = 2
CV_MAX_OPPORTUNITIES = 32
CV_RESULTS_PER_PAGE = 8

# Recruteur application
ALLOWED_DOCUMENT_CONTENT_TYPES = {"application/pdf", "image/png", "image/jpeg"}
CONVERSATION_OBJET_MAX_LENGTH = 255
CONVERSATION_LAST_MESSAGE_CONTENT_MAX_LENGTH = 300
MESSAGE_CONTENT_MAX_LENGTH = 10_000
MESSAGE_MAX_DOCUMENTS = 5
MESSAGE_DOCUMENT_MAX_SIZE_MB = 5

# Logging configuration
LOG_LEVEL = env.str("LOG_LEVEL")

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "{levelname} {asctime} [{name}] {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
    },
    "loggers": {
        LoggerName.DJANGO.value: {
            "handlers": ["console"],
            "level": "WARNING",
        },
        # setup for loggers using logger.get_logger( "INGESTION::APPLICATION::XXX")
        LoggerName.WEB.value: {
            "handlers": ["console"],
            "level": LOG_LEVEL,
            "propagate": False,
        },
        # setup for loggers using self.container.logger_service()
        LoggerName.CANDIDATE.value: {
            "handlers": ["console"],
            "level": LOG_LEVEL,
            "propagate": False,
        },
        LoggerName.INGESTION.value: {
            "handlers": ["console"],
            "level": LOG_LEVEL,
            "propagate": False,
        },
        LoggerName.IDENTITE.value: {
            "handlers": ["console"],
            "level": LOG_LEVEL,
            "propagate": False,
        },
        LoggerName.RECRUTEUR.value: {
            "handlers": ["console"],
            "level": LOG_LEVEL,
            "propagate": False,
        },
        LoggerName.NOTIFICATIONS.value: {
            "handlers": ["console"],
            "level": LOG_LEVEL,
            "propagate": False,
        },
    },
}

# MATOMO
# ---------------------------------------
MATOMO_BASE_URL = env.str("MATOMO_BASE_URL")
MATOMO_SITE_ID = env.int("MATOMO_SITE_ID")

# ROBOTS
# ---------------------------------------
ROBOTS_INDEXING = env.bool("ROBOTS_INDEXING")

# FRET
# ---------------------------------------
FRET_ENABLED = env.bool("FRET_ENABLED")

# CSP
# ---------------------------------------
connect_src = [CSP.SELF, "*.sentry.io"]
img_src = [CSP.SELF, "data:", "blob:"]
script_src = [CSP.SELF, CSP.NONCE, "https://tally.so"]
style_src = [
    CSP.SELF,
    CSP.NONCE,
    "'sha256-faU7yAF8NxuMTNEwVmBz+VcYeIoBQ2EMHW3WaVxCvnk='",  # DSFR inline style
    "'sha256-47DEQpj8HBSa+/TImW+5JCeuQeRkm5NMpJWZG3hSuFU='",  # Redoc inline style
    "'sha256-QMIg+bpjm3JdElJ388KYke01izlUW0UoNOeKjpMxdgc='",  # ReDoc inline style
]

if MATOMO_BASE_URL:
    connect_src += [MATOMO_BASE_URL]
    img_src += [MATOMO_BASE_URL]
    script_src += [MATOMO_BASE_URL]

SECURE_CSP = {
    "default-src": [CSP.SELF],
    "connect-src": connect_src,
    "img-src": img_src,
    "frame-src": [CSP.SELF, "https://tally.so"],
    "font-src": [CSP.SELF, "data:"],
    "script-src": script_src,
    "script-src-elem": script_src,
    "style-src": style_src,
    "style-src-elem": style_src,
    "worker-src": [CSP.SELF, "blob:"],  # ReDoc web worker
}

# Django REST Framework
REST_FRAMEWORK = {
    "EXCEPTION_HANDLER": "config.exception_handler.custom_exception_handler",
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "infrastructure.authentication.session_authentication.SessionApiAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_PAGINATION_CLASS": "rest_framework.pagination.PageNumberPagination",
    "PAGE_SIZE": 100,
    "DEFAULT_SCHEMA_CLASS": "presentation.api.openapi_schema.AutoSchema",
    "DEFAULT_RENDERER_CLASSES": [
        "rest_framework.renderers.JSONRenderer",
    ],
    "DEFAULT_THROTTLE_CLASSES": [
        "infrastructure.authentication.rate_throttle.ClientIpAnonRateThrottle",
        "infrastructure.authentication.api_key_authentication.NonApiKeyUserRateThrottle",
        "infrastructure.authentication.api_key_authentication.ApiKeyRateThrottle",
        "infrastructure.authentication.api_key_authentication.ApiKeyRateThrottleDaily",
    ],
    "DEFAULT_THROTTLE_RATES": {
        "anon": "5/minute",
        "documentation": "60/minute",
        "user": "120/minute",
        "api_key": "70000/hour",
        "api_key_daily": "100000/day",
        # Rejected authentications per client IP (AuthRejectionRateThrottle):
        # past it, a 429 is returned and nothing is recorded.
        "auth_rejection": "10/minute",
    },
}

# https://django-rest-framework-simplejwt.readthedocs.io/en/latest/settings.html
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),
    "USER_ID_FIELD": "username",
    "USER_ID_CLAIM": "username",
    "UPDATE_LAST_LOGIN": True,
    "SIGNING_KEY": env.str("JWT_SIGNING_KEY"),
}
require_min_key_length(SECRET_KEY=SECRET_KEY, JWT_SIGNING_KEY=SIMPLE_JWT["SIGNING_KEY"])

PUBLIC_API_PREFIX = "/api/"


CSPLAB_TCHAP_URL = (
    "https://tchap.gouv.fr/#/room/!qhvvUVvMxxOUAAMqzi:agent.dinum.tchap.gouv.fr"
)
CSPLAB_TICKET_FORM_URL = (
    "https://grist.numerique.gouv.fr/o/csplab/forms/cDzzg3ygAyX6rvPsCtaVqa/257"
)


def _doc_api_markdown(filename: str) -> str:
    return (STATIC_DIR / "api" / filename).read_text().partition("\n")[2].lstrip()


SPECTACULAR_SETTINGS = {
    "TITLE": "CSPLab API",
    "DESCRIPTION": (
        "API publique de CSPLab : offres d'emploi de la fonction publique, "
        "métiers, organismes et concours."
    ),
    "VERSION": "0.0.1",
    "SERVE_INCLUDE_SCHEMA": False,
    "PREPROCESSING_HOOKS": [
        "drf_spectacular.hooks.preprocess_exclude_path_format",
        "presentation.api.openapi_hooks.preprocess_public_only",
    ],
    "POSTPROCESSING_HOOKS": [
        "drf_spectacular.hooks.postprocess_schema_enums",
        "presentation.api.openapi_hooks.postprocess_add_rate_limit_headers",
        "presentation.api.openapi_hooks.postprocess_add_too_many_requests_response",
    ],
    "ENUM_NAME_OVERRIDES": {
        "MotifRefusEnum": (
            "infrastructure.django_apps.recruteur.enums.motif_refus.MotifRefus"
        ),
    },
    "TAGS": [
        # Sections de documentation sans endpoint, affichées dans le menu de Redoc.
        # Le titre du fichier est retiré, Redoc affichant déjà x-displayName.
        {
            "name": "changelog",
            "x-displayName": "Derniers changements",
            "x-traitTag": True,
            # Description added by PublicSchemaView from changelog_api.d/.
        },
        {
            "name": "token",
            "x-displayName": "Authentification",
            "description": "Gestion de l'authentification",
        },
        {
            "name": "concours",
            "x-displayName": "Concours",
            "description": "Ingestion des concours par import de fichiers CSV",
        },
        {
            "name": "offres",
            "x-displayName": "Offres",
            "description": "Offres d'emploi de la Fonction Publique",
        },
        {
            "name": "metiers",
            "x-displayName": "Métiers",
            "description": "Métiers du Référentiel des Métiers de la Fonction Publique",
        },
        {
            "name": "fake-ts",
            "x-displayName": "Simulation Talentsoft",
            "description": "Endpoints de simulation au format Talentsoft",
        },
        {
            "name": "organismes",
            "x-displayName": "Organismes",
            "description": "Organismes de la Fonction Publique",
        },
        {
            "name": "talentsoft_organisme",
            "x-displayName": "Organismes Talentsoft",
            "description": "Organismes au format Talentsoft",
        },
        {
            "name": "documentation",
            "x-displayName": "Markdown, JSON et Atom",
            "description": (
                "Le changelog et le guide de l'API en formats bruts, pour les outils "
                "et les assistants IA. Routes publiques, sans authentification."
            ),
        },
        {
            "name": "contact",
            "x-displayName": "Aide et contact",
            "x-traitTag": True,
            "description": _doc_api_markdown("contact_api.md"),
        },
    ],
    # Menu groups in Redoc: a tag left out of every group is hidden.
    "EXTENSIONS_ROOT": {
        "x-tagGroups": [
            {"name": "Présentation", "tags": ["changelog", "contact"]},
            {
                "name": "Référence des routes",
                "tags": [
                    "token",
                    "offres",
                    "metiers",
                    "organismes",
                    "concours",
                    "fake-ts",
                    "talentsoft_organisme",
                ],
            },
            {"name": "Documentation en formats bruts", "tags": ["documentation"]},
        ]
    },
}

_sentry_dsn = env.str("SENTRY_DSN")
if _sentry_dsn:
    from ._sentry import sentry_init

    sentry_init(
        dsn=_sentry_dsn,
        traces_sample_rate=env.float("SENTRY_TRACES_SAMPLE_RATE"),
        profiles_sample_rate=env.float("SENTRY_PROFILES_SAMPLE_RATE"),
    )

# Cache config (used for API throttling, see DEFAULT_THROTTLE_CLASSES above)
REDIS_CACHE_DB = env.str("REDIS_CACHE_DB")
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": f"{env.str('REDIS_URL')}/?db={REDIS_CACHE_DB}",
    },
}

# Huey config
REDIS_URL = env.str("REDIS_URL")
REDIS_DB = env.str("REDIS_DB")
HUEY = {
    "huey_class": "huey.RedisHuey",
    "name": REDIS_DB,  # scalingo instances share the same redis but different DB
    "results": False,  # Store return values of tasks.
    "url": f"{REDIS_URL}/?db={REDIS_DB}",
    "consumer": {
        "workers": 2,
        "worker_type": "thread",
        "periodic": True,  # Enable crontab feature.
        "check_worker_health": True,
        "health_check_interval": 1,
        "flush_locks": True,
        # Accepted risk: a restarting worker also flushes a lock held by another one.
        "extra_locks": (
            "clean-documents-CORPS,clean-documents-GRADE,clean-documents-CONCOURS,"
            "clean-documents-OFFERS,clean-documents-METIERS"
        ),
    },
}
DEMO_AUTO_REPLY_DELAY_MINUTES = env.int("DEMO_AUTO_REPLY_DELAY_MINUTES", default=2)

# API endpoints
PISTE_OAUTH_BASE_URL = env.str("PISTE_OAUTH_BASE_URL")

INGRES_BASE_URL = env.str("INGRES_BASE_URL")
INGRES_CLIENT_ID = env.str("INGRES_CLIENT_ID")
INGRES_CLIENT_SECRET = env.str("INGRES_CLIENT_SECRET")

EMBEDDING_DIMENSION = env.int("EMBEDDING_DIMENSION")

ALBERT_API_BASE_URL = env.str("ALBERT_API_BASE_URL")
ALBERT_API_KEY = env.str("ALBERT_API_KEY")
ALBERT_MODEL = env.str("ALBERT_MODEL")

# OCR Service
OCR_API_KEY = env.str("OCR_API_KEY")
OCR_BASE_URL = env.str("OCR_BASE_URL")

OPIK_API_KEY = env.str("OPIK_API_KEY")

HEALTHCHECK_TOKEN = env.str("HEALTHCHECK_TOKEN")

# Emails (Scaleway Transactional Email)
EMAIL_BACKEND = env.str("EMAIL_BACKEND")
DEFAULT_FROM_EMAIL = env.str("DEFAULT_FROM_EMAIL")
SCALEWAY_TEM_ACCESS_KEY = env.str("SCALEWAY_TEM_ACCESS_KEY")
SCALEWAY_TEM_SECRET_KEY = env.str("SCALEWAY_TEM_SECRET_KEY")
SCALEWAY_TEM_PROJECT_ID = env.str("SCALEWAY_TEM_PROJECT_ID")
SCALEWAY_TEM_DOMAIN_ID = env.str("SCALEWAY_TEM_DOMAIN_ID")
SCALEWAY_TEM_WEBHOOK_ID = env.str("SCALEWAY_TEM_WEBHOOK_ID")
ANYMAIL = {
    "SCALEWAY_SECRET_KEY": SCALEWAY_TEM_SECRET_KEY,
    "SCALEWAY_PROJECT_ID": SCALEWAY_TEM_PROJECT_ID,
    "REQUESTS_TIMEOUT": 10,
}
EMAIL_RECIPIENT_ALLOWED_DOMAINS = env.list("EMAIL_RECIPIENT_ALLOWED_DOMAINS")
SCALEWAY_TEM_SNS_TOPIC_ARN = env.str("SCALEWAY_TEM_SNS_TOPIC_ARN")

# ProConnect (OIDC login for public-sector agents)
PROCONNECT_CLIENT_ID = env.str("PROCONNECT_CLIENT_ID")
PROCONNECT_CLIENT_SECRET = env.str("PROCONNECT_CLIENT_SECRET")
PROCONNECT_BASE_URL = env.str("PROCONNECT_BASE_URL")
PROCONNECT_LOGIN_FLAG = env.bool("PROCONNECT_LOGIN_FLAG")
PROCONNECT_LOGIN_ENABLED = bool(
    PROCONNECT_CLIENT_ID
    and PROCONNECT_CLIENT_SECRET
    and PROCONNECT_BASE_URL
    and PROCONNECT_LOGIN_FLAG
)

TALLY_FORM_ID_RESULTS = env.str("TALLY_FORM_ID_RESULTS")
TALLY_FORM_ID_NO_RESULTS = env.str("TALLY_FORM_ID_NO_RESULTS")

INGESTION_API_KEY = env.str("INGESTION_API_KEY")
INGESTION_API_KEY_ALLOWED_IP_RANGES = env.list(
    "INGESTION_API_KEY_ALLOWED_IP_RANGES", default=[]
)

# Qdrant vector database
QDRANT_URL = env.str("QDRANT_URL")
QDRANT_API_KEY = env.str("QDRANT_API_KEY")
