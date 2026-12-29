from urllib.parse import urlencode

from authlib.integrations.base_client.errors import OAuthError
from joserfc import jwt
from joserfc.jwk import KeySet

AUTHORIZATION_ENDPOINT = "/api/v2/authorize"
TOKEN_ENDPOINT = "/api/v2/token"  # noqa S105
USERINFO_ENDPOINT = "/api/v2/userinfo"
JWKS_ENDPOINT = "/api/v2/jwks"
END_SESSION_ENDPOINT = "/api/v2/session/end"


def fetch_userinfo_claims(client, base_url: str, token: dict) -> dict:
    """Fetch and return the userinfo claims.

    ProConnect returns the userinfo response as a signed JWT rather than
    plain JSON, so a plain `.json()` read fails; fall back to verifying and
    decoding it with the same JWKS used for the ID token.
    """
    try:
        resp = client.get(f"{base_url}{USERINFO_ENDPOINT}", token=token)
        resp.raise_for_status()
        try:
            return resp.json()
        except ValueError:
            key_set = KeySet.import_key_set(client.fetch_jwk_set())
            return dict(jwt.decode(resp.text, key=key_set).claims)
    except OAuthError:
        raise
    except Exception as exc:
        raise OAuthError(description=f"Invalid userinfo response: {exc}") from exc


def build_logout_url(
    base_url: str, id_token: str, post_logout_redirect_uri: str
) -> str:
    params = {
        "id_token_hint": id_token,
        "post_logout_redirect_uri": post_logout_redirect_uri,
    }
    return f"{base_url}{END_SESSION_ENDPOINT}?{urlencode(params)}"
