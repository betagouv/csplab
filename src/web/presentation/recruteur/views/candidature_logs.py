from django.db.models import QuerySet
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework.generics import ListAPIView

from application.recruteur.services.list_candidature_logs import (
    list_candidature_logs,
)
from infrastructure.django_apps.commons.models import AuditLogModel
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.commons.conditional_get import ConditionalGetMixin
from presentation.commons.pagination import PageNumberLimitPagination
from presentation.recruteur.serializers import AuditLogSerializer


@extend_schema_view(
    get=extend_schema(
        summary="Journal d'activité d'une candidature",
        tags=["recruteur"],
        responses={200: AuditLogSerializer(many=True)},
    ),
)
class CandidatureLogsView(
    ConditionalGetMixin, AtsErrorsMixin, SessionApiMixin, ListAPIView
):
    serializer_class = AuditLogSerializer
    pagination_class = PageNumberLimitPagination

    def get_queryset(self) -> QuerySet[AuditLogModel]:
        return list_candidature_logs(
            organisme_id=self.kwargs["organisme_uuid"],
            recrutement_id=self.kwargs["recrutement_uuid"],
            candidature_id=self.kwargs["candidature_uuid"],
            utilisateur=self.request.user,
        )
