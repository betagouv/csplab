import json
import logging

from django.conf import settings
from django.http import HttpRequest, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from application.notifications.services.handle_sns_message import handle_sns_message
from config.logger_names import LoggerName
from infrastructure.external_gateways.scaleway_sns import InvalidSnsMessage

logger = logging.getLogger(LoggerName.NOTIFICATIONS.value)


@csrf_exempt
@require_POST
def tem_webhook(request: HttpRequest) -> HttpResponse:
    if not settings.SCALEWAY_TEM_SNS_TOPIC_ARN:
        return HttpResponse(status=404)
    try:
        message = json.loads(request.body)
    except ValueError:
        return HttpResponse(status=400)
    if not isinstance(message, dict):
        return HttpResponse(status=400)
    try:
        handle_sns_message(message)
    except InvalidSnsMessage as error:
        logger.warning("Rejected SNS message %s: %s", message.get("MessageId"), error)
        return HttpResponse(status=403)
    return HttpResponse(status=200)
