import logging
from datetime import timedelta
from unittest.mock import patch

import pytest
from django.utils import timezone
from rest_framework_simplejwt.token_blacklist.models import (
    BlacklistedToken,
    OutstandingToken,
)
from rest_framework_simplejwt.tokens import RefreshToken

from application.identite.services.revoke_api_tokens import revoke_api_tokens
from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    ObjectType,
)
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.factories.identite.utilisateur_django_factory import (
    UtilisateurDjangoFactory,
)


@pytest.fixture(name="accounts")
def accounts_fixture(db):
    return UtilisateurDjangoFactory(), UtilisateurDjangoFactory()


def test_revokes_only_the_active_tokens_of_the_account(accounts):
    account, admin = accounts
    tokens = [RefreshToken.for_user(account) for _ in range(2)]
    RefreshToken.for_user(admin)
    RefreshToken.for_user(account).blacklist()
    OutstandingToken.objects.create(
        user=account,
        jti="expired",
        token="",
        expires_at=timezone.now() - timedelta(minutes=1),
    )

    revoked = revoke_api_tokens(account=account, actor=admin)

    assert revoked == len(tokens)
    assert {token["jti"] for token in tokens} < set(
        BlacklistedToken.objects.values_list("token__jti", flat=True)
    )
    assert not BlacklistedToken.objects.filter(token__user=admin).exists()
    account.refresh_from_db()
    assert account.is_active


def test_deactivates_the_account_on_demand(accounts):
    account, admin = accounts

    revoke_api_tokens(account=account, actor=admin, deactivate=True)

    account.refresh_from_db()
    assert not account.is_active


@pytest.mark.parametrize(
    ("deactivate", "action"),
    [
        (False, AuditAction.API_TOKENS_REVOKED),
        (True, AuditAction.API_ACCOUNT_DEACTIVATED),
    ],
)
def test_audits_and_logs_even_without_token(accounts, caplog, deactivate, action):
    caplog.set_level(logging.WARNING, logger="identite")
    account, admin = accounts

    revoke_api_tokens(account=account, actor=admin, deactivate=deactivate)

    log = AuditLogModel.objects.get()
    assert (log.actor_id, log.actor_type, log.object_type, log.object_id) == (
        admin.username,
        ActorType.AGENT,
        ObjectType.USER,
        account.username,
    )
    assert log.action == action
    expected = (
        f"Revoked 0 refresh token(s) of user {account.pk} "
        f"(deactivated: {deactivate}), by user {admin.pk}."
    )
    assert [r.getMessage() for r in caplog.records] == [expected]


def test_rolls_back_when_the_audit_fails(accounts):
    account, admin = accounts
    token = RefreshToken.for_user(account)

    with (
        patch.object(AuditLogModel, "save", side_effect=RuntimeError("boom")),
        pytest.raises(RuntimeError),
    ):
        revoke_api_tokens(account=account, actor=admin, deactivate=True)

    account.refresh_from_db()
    assert account.is_active
    assert not BlacklistedToken.objects.filter(token__jti=token["jti"]).exists()
