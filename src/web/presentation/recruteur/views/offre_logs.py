from django.db.models import QuerySet
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework.generics import ListAPIView

from application.recruteur.services.list_offre_logs import list_offre_logs
from infrastructure.django_apps.commons.models import AuditLogModel
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.commons.conditional_get import ConditionalGetMixin
from presentation.commons.pagination import PageNumberLimitPagination
from presentation.recruteur.serializers import AuditLogSerializer


@extend_schema_view(
    get=extend_schema(
        summary="Historique d'activité d'une offre",
        tags=["recruteur"],
        responses={200: AuditLogSerializer(many=True)},
    ),
)
class OffreLogsView(ConditionalGetMixin, AtsErrorsMixin, SessionApiMixin, ListAPIView):
    serializer_class = AuditLogSerializer
    pagination_class = PageNumberLimitPagination

    def get_queryset(self) -> QuerySet[AuditLogModel]:
        return list_offre_logs(
            organisme_id=self.kwargs["organisme_uuid"],
            offre_id=self.kwargs["offre_uuid"],
            utilisateur=self.request.user,
        )
