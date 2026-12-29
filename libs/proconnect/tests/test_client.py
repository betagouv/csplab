from unittest.mock import MagicMock

import pytest
from authlib.integrations.base_client.errors import OAuthError
from joserfc import jwt
from joserfc.jwk import KeySet, OctKey

from proconnect.client import build_logout_url, fetch_userinfo_claims

BASE_URL = "https://fake-proconnect.example.com"


def _signed_jwt(claims: dict, key: OctKey) -> str:
    return jwt.encode({"alg": "HS256", "kid": key.kid}, claims, key)


class TestFetchUserinfoClaims:
    def test_returns_plain_json_body(self):
        response = MagicMock()
        response.raise_for_status.return_value = None
        response.json.return_value = {"email": "user@example.com"}
        client = MagicMock()
        client.get.return_value = response
        token = {"access_token": "fake-access-token"}

        claims = fetch_userinfo_claims(client, BASE_URL, token)

        assert claims == {"email": "user@example.com"}
        client.get.assert_called_once_with(
            "https://fake-proconnect.example.com/api/v2/userinfo", token=token
        )

    def test_decodes_signed_jwt_body(self):
        key = OctKey.generate_key(parameters={"kid": "test-key"})
        claims = {"email": "user@example.com"}
        response = MagicMock()
        response.raise_for_status.return_value = None
        response.json.side_effect = ValueError("Expecting value")
        response.text = _signed_jwt(claims, key)
        client = MagicMock()
        client.get.return_value = response
        client.fetch_jwk_set.return_value = KeySet([key]).as_dict()

        result = fetch_userinfo_claims(
            client, BASE_URL, {"access_token": "fake-access-token"}
        )

        assert result == claims

    def test_raises_oautherror_on_unverifiable_body(self):
        wrong_key = OctKey.generate_key(parameters={"kid": "other-key"})
        response = MagicMock()
        response.raise_for_status.return_value = None
        response.json.side_effect = ValueError("Expecting value")
        response.text = "not-a-jwt"
        client = MagicMock()
        client.get.return_value = response
        client.fetch_jwk_set.return_value = KeySet([wrong_key]).as_dict()

        with pytest.raises(OAuthError):
            fetch_userinfo_claims(
                client, BASE_URL, {"access_token": "fake-access-token"}
            )

    def test_raises_oautherror_on_error_response(self):
        response = MagicMock()
        response.raise_for_status.side_effect = RuntimeError("503 Server Error")
        response.json.return_value = {"email": "user@example.com"}
        client = MagicMock()
        client.get.return_value = response

        with pytest.raises(OAuthError):
            fetch_userinfo_claims(
                client, BASE_URL, {"access_token": "fake-access-token"}
            )


class TestBuildLogoutUrl:
    def test_encodes_the_id_token_and_the_return_url(self):
        url = build_logout_url(
            BASE_URL, "fake+id/token=", "https://example.com/utilisateur/connexion"
        )

        assert url == (
            "https://fake-proconnect.example.com/api/v2/session/end"
            "?id_token_hint=fake%2Bid%2Ftoken%3D"
            "&post_logout_redirect_uri=https%3A%2F%2Fexample.com%2Futilisateur%2Fconnexion"
        )
