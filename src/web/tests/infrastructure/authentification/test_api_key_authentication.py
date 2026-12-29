import logging
from unittest.mock import patch

import pytest
from django.contrib.auth.models import AnonymousUser
from django.core.cache import cache
from django.test import RequestFactory, override_settings
from rest_framework.exceptions import AuthenticationFailed, Throttled
from rest_framework.test import APIRequestFactory

from infrastructure.authentication.api_key_authentication import (
    ApiKeyAuthentication,
    ApiKeyRateThrottle,
    ApiKeyRateThrottleDaily,
    IngestionApiKeyUser,
    NonApiKeyUserRateThrottle,
)
from infrastructure.authentication.rejection import AuthRejectionRateThrottle
from infrastructure.django_apps.commons.enums import Canal, Resultat
from infrastructure.django_apps.commons.models import AuditLoginLogModel

API_KEY_USER = IngestionApiKeyUser()


@pytest.fixture
def rf():
    return RequestFactory()


class TestApiKeyAuthenticationIpRestriction:
    @pytest.fixture
    def rf(self):
        return RequestFactory()

    def _make_request(self, rf, ip="1.2.3.4", forwarded_for=None):
        request = rf.get("/", HTTP_X_REAL_IP=ip)
        if forwarded_for:
            request.META["HTTP_X_FORWARDED_FOR"] = forwarded_for
        request.META["HTTP_AUTHORIZATION"] = "Api-Key test-ingestion-api-key"
        return request

    @patch(
        "django.conf.settings.INGESTION_API_KEY_ALLOWED_IP_RANGES", ["192.168.1.0/24"]
    )
    def test_rejects_ip_outside_allowed_range(self, rf):
        auth = ApiKeyAuthentication()
        request = self._make_request(rf, ip="10.0.0.1")
        with pytest.raises(AuthenticationFailed, match="Adresse IP non autorisée"):
            auth.authenticate(request)

    @patch(
        "django.conf.settings.INGESTION_API_KEY_ALLOWED_IP_RANGES", ["192.168.1.0/24"]
    )
    def test_accepts_ip_inside_allowed_range(self, rf):
        auth = ApiKeyAuthentication()
        request = self._make_request(rf, ip="192.168.1.42")
        result = auth.authenticate(request)
        assert result is not None
        assert isinstance(result[0], IngestionApiKeyUser)

    @patch("django.conf.settings.INGESTION_API_KEY_ALLOWED_IP_RANGES", [])
    def test_accepts_any_ip_when_no_restriction(self, rf):
        auth = ApiKeyAuthentication()
        request = self._make_request(rf, ip="1.2.3.4")
        result = auth.authenticate(request)
        assert result is not None

    @patch(
        "django.conf.settings.INGESTION_API_KEY_ALLOWED_IP_RANGES", ["192.168.1.0/24"]
    )
    def test_ignores_spoofed_forwarded_for(self, rf):
        auth = ApiKeyAuthentication()
        request = self._make_request(
            rf, ip="10.0.0.1", forwarded_for="192.168.1.1, 10.0.0.1"
        )
        with pytest.raises(AuthenticationFailed, match="Adresse IP non autorisée"):
            auth.authenticate(request)

    @patch(
        "django.conf.settings.INGESTION_API_KEY_ALLOWED_IP_RANGES", ["10.240.0.0/22"]
    )
    def test_accepts_private_network_request(self, rf):
        auth = ApiKeyAuthentication()
        request = self._make_request(rf, ip="203.0.113.7")
        request.META["REMOTE_ADDR"] = "10.240.1.2"
        result = auth.authenticate(request)
        assert result is not None
        assert isinstance(result[0], IngestionApiKeyUser)

    @patch(
        "django.conf.settings.INGESTION_API_KEY_ALLOWED_IP_RANGES", ["10.240.0.0/22"]
    )
    def test_rejects_public_request_when_only_private_network_allowed(self, rf):
        auth = ApiKeyAuthentication()
        request = self._make_request(rf, ip="203.0.113.7")
        request.META["REMOTE_ADDR"] = "172.17.0.5"
        with pytest.raises(AuthenticationFailed, match="Adresse IP non autorisée"):
            auth.authenticate(request)

    @patch(
        "django.conf.settings.INGESTION_API_KEY_ALLOWED_IP_RANGES", ["192.168.1.0/24"]
    )
    def test_rejects_missing_client_ip(self, rf):
        auth = ApiKeyAuthentication()
        request = rf.get("/", HTTP_AUTHORIZATION="Api-Key test-ingestion-api-key")
        with pytest.raises(AuthenticationFailed, match="Adresse IP non autorisée"):
            auth.authenticate(request)

    @patch(
        "django.conf.settings.INGESTION_API_KEY_ALLOWED_IP_RANGES",
        ["10.0.0.0/8", "192.168.1.0/24"],
    )
    def test_accepts_ip_matched_by_any_range(self, rf):
        auth = ApiKeyAuthentication()
        request = self._make_request(rf, ip="192.168.1.5")
        result = auth.authenticate(request)
        assert result is not None


class TestApiKeyRateThrottle:
    def test_returns_cache_key_for_api_key_user(self, rf):
        request = rf.get("/")
        request.user = API_KEY_USER
        throttle = ApiKeyRateThrottle()
        cache_key = throttle.get_cache_key(request, view=None)
        assert cache_key is not None
        assert "ingestion-api-key" in cache_key

    def test_returns_none_for_non_api_key_user(self, rf):
        request = rf.get("/")
        request.user = object()
        throttle = ApiKeyRateThrottle()
        cache_key = throttle.get_cache_key(request, view=None)
        assert cache_key is None

    def test_all_api_key_requests_share_the_same_cache_key(self, rf):
        throttle = ApiKeyRateThrottle()
        request_a = rf.get("/foo")
        request_a.user = API_KEY_USER
        request_b = rf.post("/bar")
        request_b.user = API_KEY_USER
        assert throttle.get_cache_key(request_a, view=None) == throttle.get_cache_key(
            request_b, view=None
        )

    def test_scope_is_api_key(self):
        assert ApiKeyRateThrottle.scope == "api_key"

    @patch.object(ApiKeyRateThrottle, "THROTTLE_RATES", {"api_key": "3/hour"})
    def test_rate_limit_allows_requests_within_limit(self, rf):
        cache.clear()
        request = rf.get("/")
        request.user = API_KEY_USER
        for _ in range(3):
            assert ApiKeyRateThrottle().allow_request(request, view=None) is True

    @patch.object(ApiKeyRateThrottle, "THROTTLE_RATES", {"api_key": "3/hour"})
    def test_rate_limit_blocks_requests_over_limit(self, rf):
        cache.clear()
        request = rf.get("/")
        request.user = API_KEY_USER
        for _ in range(3):
            ApiKeyRateThrottle().allow_request(request, view=None)
        assert ApiKeyRateThrottle().allow_request(request, view=None) is False

    @patch.object(ApiKeyRateThrottle, "THROTTLE_RATES", {"api_key": "3/hour"})
    def test_rate_limit_is_not_applied_to_non_api_key_user(self, rf):
        cache.clear()
        request = rf.get("/")
        request.user = object()
        for _ in range(10):
            assert ApiKeyRateThrottle().allow_request(request, view=None) is True


class TestApiKeyRateThrottleDaily:
    def test_scope_is_api_key_daily(self):
        assert ApiKeyRateThrottleDaily.scope == "api_key_daily"

    def test_returns_cache_key_for_api_key_user(self, rf):
        request = rf.get("/")
        request.user = API_KEY_USER
        throttle = ApiKeyRateThrottleDaily()
        cache_key = throttle.get_cache_key(request, view=None)
        assert cache_key is not None
        assert "ingestion-api-key" in cache_key

    @patch.object(ApiKeyRateThrottleDaily, "THROTTLE_RATES", {"api_key_daily": "3/day"})
    def test_rate_limit_allows_requests_within_limit(self, rf):
        cache.clear()
        request = rf.get("/")
        request.user = API_KEY_USER
        for _ in range(3):
            assert ApiKeyRateThrottleDaily().allow_request(request, view=None) is True

    @patch.object(ApiKeyRateThrottleDaily, "THROTTLE_RATES", {"api_key_daily": "3/day"})
    def test_rate_limit_blocks_requests_over_limit(self, rf):
        cache.clear()
        request = rf.get("/")
        request.user = API_KEY_USER
        for _ in range(3):
            ApiKeyRateThrottleDaily().allow_request(request, view=None)
        assert ApiKeyRateThrottleDaily().allow_request(request, view=None) is False


class TestApiKeyRateThrottleAndDailyBothTrack:
    @patch.object(ApiKeyRateThrottle, "THROTTLE_RATES", {"api_key": "1000/hour"})
    @patch.object(
        ApiKeyRateThrottleDaily, "THROTTLE_RATES", {"api_key_daily": "1000/day"}
    )
    def test_a_single_request_increments_both_hourly_and_daily_counters(self, rf):
        cache.clear()
        request = rf.get("/")
        request.user = API_KEY_USER

        hourly = ApiKeyRateThrottle()
        daily = ApiKeyRateThrottleDaily()

        assert hourly.get_cache_key(request, view=None) != daily.get_cache_key(
            request, view=None
        )

        assert hourly.allow_request(request, view=None) is True
        assert daily.allow_request(request, view=None) is True

        assert len(cache.get(hourly.get_cache_key(request, view=None))) == 1
        assert len(cache.get(daily.get_cache_key(request, view=None))) == 1

    @patch.object(ApiKeyRateThrottle, "THROTTLE_RATES", {"api_key": "2/hour"})
    @patch.object(
        ApiKeyRateThrottleDaily, "THROTTLE_RATES", {"api_key_daily": "1000/day"}
    )
    def test_hourly_limit_can_block_while_daily_limit_still_allows(self, rf):
        cache.clear()
        request = rf.get("/")
        request.user = API_KEY_USER

        hourly = ApiKeyRateThrottle()
        daily = ApiKeyRateThrottleDaily()

        for _ in range(2):
            assert hourly.allow_request(request, view=None) is True
            assert daily.allow_request(request, view=None) is True

        assert hourly.allow_request(request, view=None) is False
        assert daily.allow_request(request, view=None) is True


class TestNonApiKeyUserRateThrottle:
    def test_returns_none_for_api_key_user(self, rf):
        request = rf.get("/")
        request.user = API_KEY_USER
        throttle = NonApiKeyUserRateThrottle()
        assert throttle.get_cache_key(request, view=None) is None

    @patch.object(NonApiKeyUserRateThrottle, "THROTTLE_RATES", {"user": "2/minute"})
    def test_does_not_throttle_api_key_user(self, rf):
        cache.clear()
        request = rf.get("/")
        request.user = API_KEY_USER
        for _ in range(10):
            assert NonApiKeyUserRateThrottle().allow_request(request, view=None) is True

    @patch.object(NonApiKeyUserRateThrottle, "THROTTLE_RATES", {"user": "2/minute"})
    def test_still_throttles_regular_authenticated_user(self, rf):
        cache.clear()
        request = rf.get("/")
        request.user = type("User", (), {"is_authenticated": True, "pk": 1})()
        for _ in range(2):
            assert NonApiKeyUserRateThrottle().allow_request(request, view=None) is True
        assert NonApiKeyUserRateThrottle().allow_request(request, view=None) is False

    @patch.object(NonApiKeyUserRateThrottle, "THROTTLE_RATES", {"user": "2/minute"})
    def test_anonymous_counter_ignores_x_forwarded_for(self, rf):
        cache.clear()

        def request(forwarded_for):
            anonymous = rf.get(
                "/",
                HTTP_X_REAL_IP="203.0.113.7",
                HTTP_X_FORWARDED_FOR=forwarded_for,
            )
            anonymous.user = AnonymousUser()
            return anonymous

        for forwarded_for in ("1.1.1.1", "2.2.2.2"):
            assert (
                NonApiKeyUserRateThrottle().allow_request(
                    request(forwarded_for), view=None
                )
                is True
            )
        assert (
            NonApiKeyUserRateThrottle().allow_request(request("3.3.3.3"), view=None)
            is False
        )


@pytest.fixture(name="logs")
def logs_fixture(caplog):
    caplog.set_level(logging.INFO, logger="identite")
    return caplog


def _request(key: str, **extra):
    return APIRequestFactory().get("/", HTTP_AUTHORIZATION=f"Api-Key {key}", **extra)


class TestApiKeyAuthenticationLog:
    def test_logs_invalid_key_without_the_key(self, db, logs):
        with pytest.raises(AuthenticationFailed):
            ApiKeyAuthentication().authenticate(
                _request("secret-wrong-key", HTTP_X_REAL_IP="10.0.0.1")
            )

        assert [r.getMessage() for r in logs.records] == [
            "Ingestion API key rejected (invalid key) from 10.0.0.1."
        ]
        assert "secret-wrong-key" not in logs.text
        attempt = AuditLoginLogModel.objects.get()
        assert attempt.canal == Canal.APIKEY
        assert attempt.resultat == Resultat.ECHEC
        assert attempt.utilisateur_id is None
        assert attempt.ip_address == "10.0.0.1"

    @override_settings(
        INGESTION_API_KEY="good-key", INGESTION_API_KEY_ALLOWED_IP_RANGES=["10.0.0.0/8"]
    )
    def test_logs_ip_not_allowed(self, db, logs):
        with pytest.raises(AuthenticationFailed):
            ApiKeyAuthentication().authenticate(
                _request("good-key", HTTP_X_REAL_IP="192.168.1.1")
            )

        assert [r.getMessage() for r in logs.records] == [
            "Ingestion API key rejected (IP not allowed) from 192.168.1.1."
        ]
        assert "good-key" not in logs.text
        assert AuditLoginLogModel.objects.get().ip_address == "192.168.1.1"

    @override_settings(INGESTION_API_KEY="good-key")
    def test_rejects_non_ascii_key(self, db):
        with pytest.raises(AuthenticationFailed, match="Clé d'API invalide"):
            ApiKeyAuthentication().authenticate(_request("good-keé"))

    @override_settings(INGESTION_API_KEY="good-key")
    def test_valid_key_logs_nothing(self, logs):
        ApiKeyAuthentication().authenticate(_request("good-key"))

        assert not logs.records


REJECTION_LIMIT = 2


@patch.object(
    AuthRejectionRateThrottle,
    "THROTTLE_RATES",
    {"auth_rejection": f"{REJECTION_LIMIT}/minute"},
)
class TestApiKeyRejectionThrottle:
    @pytest.fixture(autouse=True)
    def clear_cache(self):
        cache.clear()

    def _reject(self, ip="10.0.0.1", key="wrong-key"):
        ApiKeyAuthentication().authenticate(_request(key, HTTP_X_REAL_IP=ip))

    def test_throttles_rejections_over_limit_without_recording(self, db, logs):
        for _ in range(REJECTION_LIMIT):
            with pytest.raises(AuthenticationFailed):
                self._reject()

        with pytest.raises(Throttled):
            self._reject()

        assert AuditLoginLogModel.objects.count() == REJECTION_LIMIT
        assert len(logs.records) == REJECTION_LIMIT

    @override_settings(
        INGESTION_API_KEY="good-key", INGESTION_API_KEY_ALLOWED_IP_RANGES=["10.0.0.0/8"]
    )
    def test_throttles_ip_not_allowed_rejections(self, db):
        for _ in range(REJECTION_LIMIT):
            with pytest.raises(AuthenticationFailed):
                self._reject(ip="192.168.1.1", key="good-key")

        with pytest.raises(Throttled):
            self._reject(ip="192.168.1.1", key="good-key")

    def test_counts_rejections_per_ip(self, db):
        for _ in range(REJECTION_LIMIT):
            with pytest.raises(AuthenticationFailed):
                self._reject(ip="10.0.0.1")

        with pytest.raises(AuthenticationFailed):
            self._reject(ip="10.0.0.2")

    @override_settings(INGESTION_API_KEY="good-key")
    def test_valid_key_is_not_counted(self, db):
        for _ in range(5):
            ApiKeyAuthentication().authenticate(
                _request("good-key", HTTP_X_REAL_IP="10.0.0.1")
            )

        with pytest.raises(AuthenticationFailed):
            self._reject()
