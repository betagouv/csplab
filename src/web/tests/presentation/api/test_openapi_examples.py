import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from infrastructure.django_apps.users.models import AllowedNetworkModel
from presentation.api import openapi_examples
from tests.utils.openapi_test_utils import assert_matches_openapi_schema

OTHER_IP = "198.51.100.1"
JWT_ROUTE = reverse("ingestion:offers_list")


def _jwt(user):
    return f"Bearer {RefreshToken.for_user(user).access_token}"


def _missing_credentials(api_client, user):
    return api_client.get(JWT_ROUTE)


def _invalid_jwt(api_client, user):
    return api_client.get(JWT_ROUTE, HTTP_AUTHORIZATION="Bearer invalid")


def _jwt_ip_not_allowed(api_client, user):
    AllowedNetworkModel.objects.create(user=user, cidr="203.0.113.0/24", label="NAT")
    return api_client.get(
        JWT_ROUTE, HTTP_AUTHORIZATION=_jwt(user), HTTP_X_REAL_IP=OTHER_IP
    )


def _invalid_credentials(api_client, user):
    return api_client.post(
        reverse("api:token_obtain_pair"),
        {"email": user.email, "password": "wrong"},
        format="json",
    )


def _invalid_refresh_token(api_client, user):
    return api_client.post(
        reverse("api:token_refresh"), {"refresh": "invalid"}, format="json"
    )


def _refresh_ip_not_allowed(api_client, user):
    AllowedNetworkModel.objects.create(user=user, cidr="203.0.113.0/24", label="NAT")
    return api_client.post(
        reverse("api:token_refresh"),
        {"refresh": str(RefreshToken.for_user(user))},
        format="json",
        HTTP_X_REAL_IP=OTHER_IP,
    )


@pytest.mark.parametrize(
    "example, call",
    [
        (openapi_examples.MISSING_CREDENTIALS, _missing_credentials),
        (openapi_examples.INVALID_JWT, _invalid_jwt),
        (openapi_examples.JWT_IP_NOT_ALLOWED, _jwt_ip_not_allowed),
        (openapi_examples.INVALID_CREDENTIALS, _invalid_credentials),
        (openapi_examples.INVALID_REFRESH_TOKEN, _invalid_refresh_token),
        (openapi_examples.REFRESH_IP_NOT_ALLOWED, _refresh_ip_not_allowed),
    ],
    ids=lambda value: getattr(value, "name", None),
)
def test_example_matches_the_returned_body(api_client, test_user, example, call):
    response = call(api_client, test_user)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json() == example.value
    assert_matches_openapi_schema(
        response.json(),
        response.request["PATH_INFO"],
        method=response.request["REQUEST_METHOD"],
        status_code="401",
    )
