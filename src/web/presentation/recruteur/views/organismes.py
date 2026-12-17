from django.db.models import QuerySet
from drf_spectacular.utils import extend_schema, extend_schema_view
from referentiel.value_objects.verse import Verse
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.request import Request
from rest_framework.response import Response

from application.recruteur.services.create_organisme import create_organisme
from application.recruteur.services.list_organismes import (
    list_organismes,
    with_authorized_actions,
)
from infrastructure.django_apps.recruteur.models.organisme import OrganismeModel
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.api.serializers import ApiErrorSerializer
from presentation.commons.conditional_get import ConditionalGetMixin
from presentation.commons.pagination import TaillePageNumberPagination
from presentation.recruteur.serializers import (
    CreateOrganismeSerializer,
    ListOrganismesFiltersSerializer,
    OrganismeDetailSerializer,
    OrganismesListSerializer,
)


@extend_schema_view(
    get=extend_schema(
        summary="Lister les organismes",
        tags=["recruteur"],
        parameters=[ListOrganismesFiltersSerializer],
        responses={200: OrganismesListSerializer(many=True)},
    ),
    post=extend_schema(
        summary="Créer un organisme",
        tags=["recruteur"],
        request=CreateOrganismeSerializer,
        responses={201: OrganismeDetailSerializer, 409: ApiErrorSerializer},
    ),
)
class OrganismesView(ConditionalGetMixin, AtsErrorsMixin, SessionApiMixin, ListAPIView):
    serializer_class = OrganismesListSerializer
    pagination_class = TaillePageNumberPagination

    def get_queryset(self) -> QuerySet[OrganismeModel]:
        filters = ListOrganismesFiltersSerializer(data=self.request.query_params)
        filters.is_valid(raise_exception=True)
        return list_organismes(utilisateur=self.request.user, **filters.validated_data)

    def paginate_queryset(self, queryset: QuerySet[OrganismeModel]) -> list | None:
        page = super().paginate_queryset(queryset)
        return (
            None
            if page is None
            else with_authorized_actions(page, utilisateur=self.request.user)
        )

    def post(self, request: Request) -> Response:
        serializer = CreateOrganismeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        organisme = create_organisme(
            nom=serializer.validated_data["nom"],
            versant=Verse(serializer.validated_data["versant"]),
            siret=serializer.validated_data["siret"],
            gestion_ats=serializer.validated_data["gestion_ats"],
            utilisateur=request.user,
        )
        return Response(
            OrganismeDetailSerializer(organisme).data,
            status=status.HTTP_201_CREATED,
        )
