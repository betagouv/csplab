from django.db.models import QuerySet
from django.http import Http404
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import exceptions, status
from rest_framework.generics import ListAPIView
from rest_framework.response import Response

from application.recruteur.errors.application_errors_recruteur import (
    CandidatureInaccessible,
)
from application.recruteur.services.list_candidature_logs import (
    list_candidature_logs,
)
from infrastructure.django_apps.commons.models import AuditLogModel
from presentation.api.authentication import SessionApiMixin
from presentation.api.serializers import GenericErrorSerializer, generic_response_format
from presentation.commons.conditional_get import ConditionalGetMixin
from presentation.commons.pagination import PageNumberLimitPagination
from presentation.recruteur.serializers import AuditLogSerializer
from presentation.recruteur.views.candidature_inaccessible import (
    candidature_inaccessible_response,
)


@extend_schema_view(
    get=extend_schema(
        summary="Journal d'activité d'une candidature",
        tags=["recruteur"],
        responses={
            **generic_response_format,
            200: AuditLogSerializer(many=True),
            400: GenericErrorSerializer,
        },
    ),
)
class CandidatureLogsView(ConditionalGetMixin, SessionApiMixin, ListAPIView):
    serializer_class = AuditLogSerializer
    pagination_class = PageNumberLimitPagination

    def get_queryset(self) -> QuerySet[AuditLogModel]:
        return list_candidature_logs(
            organisme_id=self.kwargs["organisme_uuid"],
            recrutement_id=self.kwargs["recrutement_uuid"],
            candidature_id=self.kwargs["candidature_uuid"],
            utilisateur=self.request.user,
        )

    def handle_exception(self, exc: Exception) -> Response:
        if isinstance(exc, CandidatureInaccessible):
            return candidature_inaccessible_response()
        if isinstance(exc, (exceptions.APIException, Http404)):
            return super().handle_exception(exc)
        return Response(
            GenericErrorSerializer({"error": "Unexpected error"}).data,
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
