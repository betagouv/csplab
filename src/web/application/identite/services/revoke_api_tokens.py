import logging

from django.db import transaction

from application.commons.services.log_action import log_action
from config.logger_names import LoggerName
from infrastructure.django_apps.commons.enums import ActorType, AuditAction, ObjectType
from infrastructure.django_apps.users.models import UserModel

logger = logging.getLogger(LoggerName.IDENTITE)


def revoke_api_tokens(
    *, account: UserModel, actor: UserModel, deactivate: bool = False
) -> int:
    with transaction.atomic():
        if deactivate:
            account.is_active = False
            account.save(update_fields=["is_active"])
        revoked = account.revoke_refresh_tokens()
        log_action(
            actor_id=actor.username,
            actor_type=ActorType.AGENT,
            object_type=ObjectType.USER,
            object_id=account.username,
            action=AuditAction.API_ACCOUNT_DEACTIVATED
            if deactivate
            else AuditAction.API_TOKENS_REVOKED,
        )
    logger.warning(
        "Revoked %d refresh token(s) of user %s (deactivated: %s), by user %s.",
        revoked,
        account.pk,
        deactivate,
        actor.pk,
    )
    return revoked
