from django.db.models import QuerySet
from django.http import Http404
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import exceptions, status
from rest_framework.generics import ListAPIView
from rest_framework.response import Response

from application.recruteur.services.list_recrutement_logs import (
    list_recrutement_logs,
)
from domain.commons.errors.organisme_errors import OrganismeNexistePas
from domain.identite.errors.organisme_permission_errors import OrganismePermissionError
from domain.recruteur.errors.recrutement_errors import RecrutementInexistant
from infrastructure.django_apps.commons.models import AuditLogModel
from presentation.api.authentication import SessionApiMixin
from presentation.api.serializers import GenericErrorSerializer, generic_response_format
from presentation.commons.conditional_get import ConditionalGetMixin
from presentation.commons.pagination import PageNumberLimitPagination
from presentation.recruteur.serializers import (
    AuditLogListQuerySerializer,
    AuditLogSerializer,
)


@extend_schema_view(
    get=extend_schema(
        summary="Journal d'activité d'un recrutement et de ses candidatures",
        tags=["recruteur"],
        parameters=[AuditLogListQuerySerializer],
        responses={
            **generic_response_format,
            200: AuditLogSerializer(many=True),
            400: {
                "type": "object",
                "additionalProperties": {"type": "array", "items": {"type": "string"}},
            },
        },
    ),
)
class RecrutementLogsView(ConditionalGetMixin, SessionApiMixin, ListAPIView):
    serializer_class = AuditLogSerializer
    pagination_class = PageNumberLimitPagination

    def get_queryset(self) -> QuerySet[AuditLogModel]:
        query = AuditLogListQuerySerializer(data=self.request.query_params)
        query.is_valid(raise_exception=True)
        return list_recrutement_logs(
            organisme_id=self.kwargs["organisme_uuid"],
            recrutement_id=self.kwargs["recrutement_uuid"],
            utilisateur=self.request.user,
            event_types=query.validated_data["event_type"],
        )

    def handle_exception(self, exc: Exception) -> Response:
        if isinstance(
            exc, (OrganismePermissionError, OrganismeNexistePas, RecrutementInexistant)
        ):
            return Response(
                GenericErrorSerializer({"error": "Not found."}).data,
                status=status.HTTP_404_NOT_FOUND,
            )
        if isinstance(exc, (exceptions.APIException, Http404)):
            return super().handle_exception(exc)
        return Response(
            GenericErrorSerializer({"error": "Unexpected error"}).data,
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
