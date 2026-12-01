from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.views import TokenRefreshView as SimpleJWTTokenRefreshView

from application.identite.context_services.login_log import (
    log_login_failed,
    log_login_succeeded,
)
from infrastructure.authentication.ip_restricted_jwt_authentication import (
    ensure_api_ip_allowed,
    ensure_refresh_ip_allowed,
)
from infrastructure.authentication.refresh_token import (
    TokenObtainPairSerializer,
    track_refresh_token,
)
from infrastructure.django_apps.commons.enums import Canal
from infrastructure.django_apps.utils.ip import get_client_ip
from presentation.api.authentication import UnauthenticatedMixin
from presentation.api.openapi_examples import (
    INVALID_CREDENTIALS,
    INVALID_REFRESH_TOKEN,
    REFRESH_IP_NOT_ALLOWED,
)
from presentation.api.serializers import (
    DetailErrorSerializer,
    TokenRefreshErrorSerializer,
)


class LoggedTokenObtainPairView(  # type: ignore[misc]
    UnauthenticatedMixin, TokenObtainPairView
):
    serializer_class = TokenObtainPairSerializer

    @extend_schema(
        responses={
            200: TokenObtainPairSerializer,
            401: OpenApiResponse(
                DetailErrorSerializer,
                description="Identifiants invalides ou adresse IP non autorisée.",
                examples=[INVALID_CREDENTIALS],
            ),
        }
    )
    def post(self, request: Request, *args, **kwargs) -> Response:
        email = str(request.data.get("email", ""))
        ip_address = get_client_ip(request)
        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
        except AuthenticationFailed:
            log_login_failed(canal=Canal.JWT, email=email, ip_address=ip_address)
            raise
        except TokenError as e:
            raise InvalidToken(e.args[0]) from e
        ensure_api_ip_allowed(
            serializer.user,
            request,
            message=serializer.error_messages["no_active_account"],
            throttled=False,
        )
        track_refresh_token(serializer.user, serializer.validated_data["refresh"])
        log_login_succeeded(
            canal=Canal.JWT, user=serializer.user, ip_address=ip_address
        )
        return Response(serializer.validated_data, status=status.HTTP_200_OK)


class TokenRefreshView(  # type: ignore[misc]
    UnauthenticatedMixin, SimpleJWTTokenRefreshView
):
    # ensure_refresh_ip_allowed() goes through the throttled reject().
    throttles_auth_rejection = True

    @extend_schema(
        responses={
            200: TokenRefreshSerializer,
            401: OpenApiResponse(
                TokenRefreshErrorSerializer,
                description=(
                    "Jeton de rafraîchissement refusé ou adresse IP non autorisée."
                ),
                examples=[INVALID_REFRESH_TOKEN, REFRESH_IP_NOT_ALLOWED],
            ),
        }
    )
    def post(self, request: Request, *args, **kwargs) -> Response:
        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
        except TokenError as e:
            raise InvalidToken(e.args[0]) from e
        ensure_refresh_ip_allowed(serializer.initial_data["refresh"], request)
        return Response(serializer.validated_data, status=status.HTTP_200_OK)
