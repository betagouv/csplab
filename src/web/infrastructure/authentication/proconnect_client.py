from authlib.integrations.django_client import OAuth
from django.conf import settings
from proconnect.client import (
    AUTHORIZATION_ENDPOINT,
    JWKS_ENDPOINT,
    TOKEN_ENDPOINT,
    USERINFO_ENDPOINT,
)
from proconnect.client import fetch_userinfo_claims as fetch_claims

oauth = OAuth()
oauth.register(
    name="proconnect",
    client_id=settings.PROCONNECT_CLIENT_ID,
    client_secret=settings.PROCONNECT_CLIENT_SECRET,
    authorize_url=f"{settings.PROCONNECT_BASE_URL}{AUTHORIZATION_ENDPOINT}",
    access_token_url=f"{settings.PROCONNECT_BASE_URL}{TOKEN_ENDPOINT}",
    userinfo_endpoint=f"{settings.PROCONNECT_BASE_URL}{USERINFO_ENDPOINT}",
    jwks_uri=f"{settings.PROCONNECT_BASE_URL}{JWKS_ENDPOINT}",
    client_kwargs={"scope": "openid email given_name usual_name organization_label"},
)


def fetch_userinfo_claims(token: dict) -> dict:
    return fetch_claims(oauth.proconnect, settings.PROCONNECT_BASE_URL, token)
