from django.conf import settings
from drf_spectacular.extensions import OpenApiAuthenticationExtension
from rest_framework import exceptions
from rest_framework.authentication import SessionAuthentication

SESSION_AUTH_SCHEME = "Session"


class CsrfFailed(exceptions.PermissionDenied):
    pass


class SessionApiAuthentication(SessionAuthentication):
    def authenticate_header(self, request):
        return SESSION_AUTH_SCHEME

    def enforce_csrf(self, request):
        try:
            super().enforce_csrf(request)
        except exceptions.PermissionDenied as exc:
            raise CsrfFailed(exc.detail) from exc


class SessionApiAuthenticationScheme(OpenApiAuthenticationExtension):
    # drf-spectacular does not match subclasses of SessionAuthentication, so the
    # `cookieAuth` scheme has to be declared again for this class.
    target_class = SessionApiAuthentication
    name = "cookieAuth"

    def get_security_definition(self, auto_schema):
        return {
            "type": "apiKey",
            "in": "cookie",
            "name": settings.SESSION_COOKIE_NAME,
        }
