from unittest.mock import MagicMock

import pytest
from authlib.integrations.base_client.errors import OAuthError
from django.conf import settings
from django.contrib.messages import get_messages
from django.http import HttpResponse
from django.test import override_settings
from django.urls import reverse
from proconnect.client import END_SESSION_ENDPOINT
from rest_framework import status

from infrastructure.authentication.proconnect_client import oauth
from presentation.identite.views import UNKNOWN_ACCOUNT_SESSION_KEY


class TestProconnectLoginView:
    @override_settings(PROCONNECT_LOGIN_ENABLED=False)
    def test_get_returns_404_when_disabled(self, db, client):
        response = client.get(reverse("identite:proconnect_login"))

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_get_stores_safe_next_in_session(self, db, client, monkeypatch):
        monkeypatch.setattr(
            oauth.proconnect,
            "authorize_redirect",
            MagicMock(return_value=HttpResponse()),
        )

        client.get(reverse("identite:proconnect_login"), {"next": "/ats/some/page"})

        assert client.session["login_next"] == "/ats/some/page"

    @pytest.mark.parametrize(
        "next_url", ["https://evil.example.com/", "//evil.example.com/", ""]
    )
    def test_get_does_not_store_unsafe_next(self, db, client, monkeypatch, next_url):
        monkeypatch.setattr(
            oauth.proconnect,
            "authorize_redirect",
            MagicMock(return_value=HttpResponse()),
        )

        client.get(reverse("identite:proconnect_login"), {"next": next_url})

        assert "login_next" not in client.session


class TestProconnectCallbackView:
    @override_settings(PROCONNECT_LOGIN_ENABLED=False)
    def test_get_returns_404_when_disabled(self, db, client):
        response = client.get(reverse("identite:proconnect_callback"))

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_callback_oauth_error_shows_error_message_and_redirects_to_login(
        self, db, client, monkeypatch
    ):
        monkeypatch.setattr(
            oauth.proconnect,
            "authorize_access_token",
            MagicMock(side_effect=OAuthError("mismatching_state")),
        )

        response = client.get(reverse("identite:proconnect_callback"))

        assert response.status_code == status.HTTP_302_FOUND
        assert response.url == "/utilisateur/connexion"
        messages = [str(m) for m in get_messages(response.wsgi_request)]
        assert any(
            "La connexion avec ProConnect a échoué" in message for message in messages
        )

    @override_settings(LOGOUT_REDIRECT_URL="pages:home")
    def test_callback_unknown_email_ends_proconnect_session_and_flags_the_notice(
        self, db, client, monkeypatch
    ):
        monkeypatch.setattr(
            oauth.proconnect,
            "authorize_access_token",
            MagicMock(return_value={"id_token": "fake-id-token"}),
        )
        monkeypatch.setattr(
            "presentation.identite.views.fetch_userinfo_claims",
            MagicMock(return_value={"email": "unknown@example.com"}),
        )

        response = client.get(reverse("identite:proconnect_callback"))

        assert response.status_code == status.HTTP_302_FOUND
        expected_logout_url = f"{settings.PROCONNECT_BASE_URL}{END_SESSION_ENDPOINT}"
        assert response.url.startswith(expected_logout_url)
        assert "id_token_hint=fake-id-token" in response.url
        assert (
            "post_logout_redirect_uri=http%3A%2F%2Ftestserver%2Futilisateur%2Fconnexion"
            in response.url
        )
        assert client.session[UNKNOWN_ACCOUNT_SESSION_KEY] is True
        assert list(get_messages(response.wsgi_request)) == []

    def test_callback_unknown_email_without_id_token_flags_the_notice(
        self, db, client, monkeypatch
    ):
        monkeypatch.setattr(
            oauth.proconnect, "authorize_access_token", MagicMock(return_value={})
        )
        monkeypatch.setattr(
            "presentation.identite.views.fetch_userinfo_claims",
            MagicMock(return_value={"email": "unknown@example.com"}),
        )

        response = client.get(reverse("identite:proconnect_callback"))

        assert response.status_code == status.HTTP_302_FOUND
        assert response.url == "/utilisateur/connexion"
        assert client.session[UNKNOWN_ACCOUNT_SESSION_KEY] is True

    def test_callback_matching_user_logs_in_and_redirects(
        self, db, client, monkeypatch, test_user
    ):
        monkeypatch.setattr(
            oauth.proconnect,
            "authorize_access_token",
            MagicMock(return_value={"id_token": "fake-id-token"}),
        )
        monkeypatch.setattr(
            "presentation.identite.views.fetch_userinfo_claims",
            MagicMock(return_value={"email": test_user.email}),
        )

        response = client.get(reverse("identite:proconnect_callback"))

        assert response.status_code == status.HTTP_302_FOUND
        assert response.url == reverse(settings.LOGIN_REDIRECT_URL)
        assert "_auth_user_id" in client.session
        assert client.session["oidc_id_token"] == "fake-id-token"  # noqa S105

    def test_callback_session_cookie_lasts_at_least_20_hours(
        self, db, client, monkeypatch, test_user
    ):
        # RGAA 13.1
        monkeypatch.setattr(
            oauth.proconnect,
            "authorize_access_token",
            MagicMock(return_value={"id_token": "fake-id-token"}),
        )
        monkeypatch.setattr(
            "presentation.identite.views.fetch_userinfo_claims",
            MagicMock(return_value={"email": test_user.email}),
        )

        response = client.get(reverse("identite:proconnect_callback"))

        assert response.cookies[settings.SESSION_COOKIE_NAME]["max-age"] >= 20 * 3600

    def test_session_cookie_age_is_at_least_20_hours(self):
        # RGAA 13.1
        assert settings.SESSION_COOKIE_AGE >= 20 * 3600
        assert not settings.SESSION_EXPIRE_AT_BROWSER_CLOSE

    @pytest.mark.parametrize(
        ("stored_next", "expected"),
        [
            ("/ats/organismes/1/messages/2", "/ats/organismes/1/messages/2"),
            ("/fret/some/page", "/fret/some/page"),
            ("https://evil.example.com/", None),
            (None, None),
        ],
    )
    def test_callback_redirects_to_stored_next(
        self, db, client, monkeypatch, test_user, stored_next, expected
    ):
        monkeypatch.setattr(
            oauth.proconnect,
            "authorize_access_token",
            MagicMock(return_value={"id_token": "fake-id-token"}),
        )
        monkeypatch.setattr(
            "presentation.identite.views.fetch_userinfo_claims",
            MagicMock(return_value={"email": test_user.email}),
        )
        if stored_next:
            session = client.session
            session["login_next"] = stored_next
            session.save()

        response = client.get(reverse("identite:proconnect_callback"))

        assert response.status_code == status.HTTP_302_FOUND
        assert response.url == (expected or reverse(settings.LOGIN_REDIRECT_URL))
        assert "login_next" not in client.session


class TestProconnectLogoutView:
    def test_logs_out_locally_when_no_oidc_session(self, db, client, test_user):
        client.force_login(test_user)

        response = client.post(reverse("identite:logout"))

        assert response.status_code == status.HTTP_302_FOUND
        assert response.url == reverse("identite:login")
        assert "_auth_user_id" not in client.session
        assert response["Clear-Site-Data"] == '"cache"'

    def test_redirects_to_proconnect_end_session_when_oidc_session(
        self, db, client, test_user
    ):
        client.force_login(test_user)
        session = client.session
        session["oidc_id_token"] = "fake-id-token"  # noqa S105
        session.save()

        response = client.post(reverse("identite:logout"))

        assert response.status_code == status.HTTP_302_FOUND
        expected_logout_url = f"{settings.PROCONNECT_BASE_URL}{END_SESSION_ENDPOINT}"
        assert response.url.startswith(expected_logout_url)
        assert "id_token_hint=fake-id-token" in response.url
        assert (
            "post_logout_redirect_uri=http%3A%2F%2Ftestserver%2Futilisateur%2Fconnexion"
            in response.url
        )
        assert "_auth_user_id" not in client.session
        assert response["Clear-Site-Data"] == '"cache"'
