from config.settings.base import *  # noqa: F403

DEBUG = True

ALLOWED_HOSTS += ["localhost", "127.0.0.1", "192.168.0.1", "0.0.0.0"]  # noqa S104

# placeholder for dev logger setup

# Debug Toolbar Settings
INTERNAL_IPS = ["127.0.0.1"]

INSTALLED_APPS.insert(  # noqa: F405
    INSTALLED_APPS.index("django.contrib.staticfiles"),  # noqa: F405
    "whitenoise.runserver_nostatic",
)
INSTALLED_APPS.extend(  # noqa: F405
    [
        "debug_toolbar",
        "django_browser_reload",
        "django_extensions",
    ]
)

if env.bool("DEBUG_TOOLBAR", default=True):  # noqa F405
    MIDDLEWARE += ["debug_toolbar.middleware.DebugToolbarMiddleware"]  # noqa F405

MIDDLEWARE += ["django_browser_reload.middleware.BrowserReloadMiddleware"]

DEBUG_TOOLBAR_CONFIG = {
    # https://django-debug-toolbar.readthedocs.io/en/latest/panels.html#panels
    "DISABLE_PANELS": [
        "debug_toolbar.panels.redirects.RedirectsPanel",
        # ProfilingPanel makes the django admin extremely slow...
        "debug_toolbar.panels.profiling.ProfilingPanel",
    ],
    "SHOW_TEMPLATE_CONTEXT": True,
    "SHOW_COLLAPSED": True,
}

# Use simple static files storage for development (no compression/manifest)
STORAGES = {
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
    "candidature_documents": {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "bucket_name": env.str("S3_CANDIDATURE_DOCUMENTS_BUCKET_NAME"),  # noqa: F405
            "endpoint_url": env.str("S3_ENDPOINT_URL"),  # noqa: F405
            "region_name": env.str("S3_REGION_NAME"),  # noqa: F405
            "access_key": env.str("S3_ACCESS_KEY_ID"),  # noqa: F405
            "secret_key": env.str("S3_SECRET_ACCESS_KEY"),  # noqa: F405
            "default_acl": "private",
            "querystring_auth": False,
            "file_overwrite": False,
            "signature_version": "s3v4",
            "addressing_style": "path",
        },
    },
    **EDITORIAL_STORAGES,  # noqa: F405
}

SENTRY_DNS = "example.com"

# Allow logging into the admin with a plain superuser, without a TOTP device.
# If TOTP device has to be used in dev, set it up in shell
# ```
# from django_otp.oath import totp
# from django_otp.plugins.otp_totp.models import TOTPDevice
# user=UserModel.objects.get(email=<ADMIN-EMAIL>)
# device, _ = TOTPDevice.objects.get_or_create(
#        user=user, name="default", defaults={"confirmed": True}
# )
# device.confirmed = True
# device.save()
# ```
# then get your key running `totp(device.bin_key)`
ADMIN_OTP_REQUIRED = False

HUEY["immediate"] = True  # noqa: F405

EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = "localhost"
EMAIL_PORT = 1025
EMAIL_RECIPIENT_ALLOWED_DOMAINS = ["*"]
HUEY["consumer"]["periodic"] = False  # noqa: F405
AUTH_PASSWORD_VALIDATORS = []
REST_FRAMEWORK["DEFAULT_PERMISSION_CLASSES"] = []  # noqa: F405

# a local TLS proxy (valet, portless, caddy) reaches runserver in plain http
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

# CSP overrides for Vite dev server
_vite_origin = VITE_DEV_ORIGIN  # noqa: F405
_vite_ws_origin = _vite_origin.replace("https://", "wss://").replace("http://", "ws://")
SECURE_CSP["script-src"] = [*SECURE_CSP["script-src"], _vite_origin]  # noqa: F405
SECURE_CSP["script-src-elem"] = [  # noqa: F405
    *SECURE_CSP["script-src-elem"],  # noqa: F405
    _vite_origin,
]
SECURE_CSP["connect-src"] = [  # noqa: F405
    *SECURE_CSP["connect-src"],  # noqa: F405
    _vite_origin,
    _vite_ws_origin,
]
SECURE_CSP["style-src"] = ["'self'", "'unsafe-inline'"]  # noqa: F405
SECURE_CSP["style-src-elem"] = ["'self'", "'unsafe-inline'"]  # noqa: F405
SECURE_CSP["font-src"] = [*SECURE_CSP["font-src"], _vite_origin]  # noqa: F405
