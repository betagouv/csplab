from django.db.models import QuerySet
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework.generics import ListAPIView

from application.recruteur.services.list_recrutements import (
    list_actives_recrutements,
    list_archived_recrutements,
    with_authorized_actions,
)
from infrastructure.django_apps.recruteur.models.recrutement import RecrutementModel
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.commons.conditional_get import ConditionalGetMixin
from presentation.commons.pagination import PageNumberLimitPagination
from presentation.recruteur.serializers import (
    RecrutementsActifsSerializer,
    RecrutementsArchivesSerializer,
)


class RecrutementsListView(
    ConditionalGetMixin, AtsErrorsMixin, SessionApiMixin, ListAPIView
):
    pagination_class = PageNumberLimitPagination

    def paginate_queryset(self, queryset: QuerySet[RecrutementModel]) -> list | None:
        page = super().paginate_queryset(queryset)
        return None if page is None else with_authorized_actions(page)


@extend_schema_view(
    get=extend_schema(
        summary="Liste des recrutements actifs d'un organisme",
        description=("Retourne la liste paginée des recrutements d'un organisme. "),
        tags=["recruteur"],
        responses={200: RecrutementsActifsSerializer(many=True)},
    ),
)
class RecrutementsActifsView(RecrutementsListView):
    serializer_class = RecrutementsActifsSerializer

    def get_queryset(self) -> QuerySet[RecrutementModel]:
        return list_actives_recrutements(
            organisme_id=self.kwargs["organisme_uuid"], utilisateur=self.request.user
        )


@extend_schema_view(
    get=extend_schema(
        summary="Liste des recrutements archivés d'un organisme",
        description=(
            "Retourne la liste paginée des recrutements archivés d'un organisme. "
        ),
        tags=["recruteur"],
        responses={200: RecrutementsArchivesSerializer(many=True)},
    ),
)
class RecrutementsArchivesView(RecrutementsListView):
    serializer_class = RecrutementsArchivesSerializer

    def get_queryset(self) -> QuerySet[RecrutementModel]:
        return list_archived_recrutements(
            organisme_id=self.kwargs["organisme_uuid"], utilisateur=self.request.user
        )
