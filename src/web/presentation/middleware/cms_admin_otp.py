from urllib.parse import urlencode

from django.conf import settings
from django.contrib.auth import BACKEND_SESSION_KEY
from django.shortcuts import redirect
from django.urls import reverse

PROCONNECT_BACKEND = (
    "infrastructure.authentication.proconnect_backend.ProconnectBackend"
)


class CmsAdminOTPMiddleware:
    """Protects the Wagtail admin with ProConnect or, failing that, an OTP.

    Anonymous visitors are sent to ProConnect when it is enabled. A session
    opened by ProConnect is let through; any other session must be OTP-verified
    and is otherwise sent to the Django admin login, which asks for the code.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        prefix = f"/{settings.WAGTAILADMIN_PATH.lstrip('/')}"
        if request.path.startswith(prefix) and not self._is_wagtail_auth_page(
            request.path, prefix
        ):
            login_url = self._login_url(request)
            if login_url:
                query = urlencode({"next": request.get_full_path()})
                return redirect(f"{login_url}?{query}")
        return self.get_response(request)

    @staticmethod
    def _is_wagtail_auth_page(path, prefix):
        return path in (f"{prefix}login/", f"{prefix}logout/")

    @staticmethod
    def _login_url(request):
        user = request.user
        if not user.is_authenticated:
            if settings.PROCONNECT_LOGIN_ENABLED:
                return reverse("identite:proconnect_login")
            return reverse("admin:login") if settings.ADMIN_OTP_REQUIRED else None
        opened_by_proconnect = (
            request.session.get(BACKEND_SESSION_KEY) == PROCONNECT_BACKEND
        )
        if (
            settings.ADMIN_OTP_REQUIRED
            and not user.is_verified()
            and not opened_by_proconnect
        ):
            return reverse("admin:login")
        return None
