import json
from typing import Any

from django.conf import settings
from django.utils import timezone

from application.notifications.services.handle_tem_event import handle_tem_event
from infrastructure.external_gateways.scaleway_sns import (
    InvalidSnsMessage,
    confirm_subscription,
    verify_sns_message,
)


def handle_sns_message(message: dict[str, Any]) -> None:
    verify_sns_message(
        message,
        expected_topic_arn=settings.SCALEWAY_TEM_SNS_TOPIC_ARN,
        now=timezone.now(),
    )
    if message["Type"] == "SubscriptionConfirmation":
        confirm_subscription(message.get("SubscribeURL", ""))
        return
    try:
        event = json.loads(message["Message"])
    except (KeyError, ValueError) as error:
        raise InvalidSnsMessage("malformed TEM event") from error
    handle_tem_event(event)
