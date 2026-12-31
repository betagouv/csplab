from unittest.mock import MagicMock

from infrastructure.authentication.proconnect_client import fetch_userinfo_claims, oauth


class TestFetchUserinfoClaims:
    def test_returns_plain_json_body(self, monkeypatch):
        response = MagicMock()
        response.raise_for_status.return_value = None
        response.json.return_value = {"email": "user@example.com"}
        monkeypatch.setattr(oauth.proconnect, "get", MagicMock(return_value=response))

        claims = fetch_userinfo_claims({"access_token": "fake-access-token"})

        assert claims == {"email": "user@example.com"}
