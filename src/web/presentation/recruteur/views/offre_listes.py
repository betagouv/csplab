from django.db.models import QuerySet
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import serializers
from rest_framework.generics import ListAPIView
from rest_framework.response import Response

from application.recruteur.context_services.authorized_actions import (
    set_offre_actions,
)
from application.recruteur.services.list_offres import (
    count_offres,
    list_draft_offres,
    list_offres,
)
from infrastructure.django_apps.referentiel.models.offer import (
    OfferModel,
    OfferStatus,
)
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.commons.conditional_get import ConditionalGetMixin
from presentation.commons.pagination import LimitPaginationSchemaDuSerializer
from presentation.recruteur.serializers import (
    OffreBrouillonListeQuerySerializer,
    OffreBrouillonListeSerializer,
    OffreListeQuerySerializer,
    OffreListeSerializer,
    OffreResumeSerializer,
    OffreSerializer,
)


class _OffreListeView(
    ConditionalGetMixin, AtsErrorsMixin, SessionApiMixin, ListAPIView
):
    pagination_class = LimitPaginationSchemaDuSerializer
    query_serializer_class: type[serializers.Serializer]

    def _query_params(self) -> dict:
        query = self.query_serializer_class(data=self.request.query_params)
        query.is_valid(raise_exception=True)
        return query.validated_data

    def paginate_queryset(self, queryset: QuerySet[OfferModel]) -> list | None:
        page = super().paginate_queryset(queryset)
        return (
            None
            if page is None
            else set_offre_actions(
                page,
                organisme_id=self.kwargs["organisme_uuid"],
                utilisateur=self.request.user,
            )
        )

    def get_paginated_response(self, data: list) -> Response:
        response = super().get_paginated_response(data)
        response.data["compteurs"] = count_offres(
            organisme_id=self.kwargs["organisme_uuid"]
        )
        return response


@extend_schema_view(
    get=extend_schema(
        summary="Liste des offres en préparation d'un organisme",
        tags=["recruteur"],
        parameters=[OffreBrouillonListeQuerySerializer],
        responses={200: OffreBrouillonListeSerializer},
    ),
)
class OffreBrouillonsView(_OffreListeView):
    serializer_class = OffreResumeSerializer
    query_serializer_class = OffreBrouillonListeQuerySerializer

    def get_queryset(self) -> QuerySet[OfferModel]:
        params = self._query_params()
        return list_draft_offres(
            organisme_id=self.kwargs["organisme_uuid"],
            utilisateur=self.request.user,
            sort=params.get("tri"),
        )


@extend_schema_view(
    get=extend_schema(
        summary="Liste des offres publiées, dépubliées ou archivées d'un organisme",
        tags=["recruteur"],
        parameters=[OffreListeQuerySerializer],
        responses={200: OffreListeSerializer},
    ),
)
class OffresView(_OffreListeView):
    serializer_class = OffreSerializer
    query_serializer_class = OffreListeQuerySerializer

    def get_queryset(self) -> QuerySet[OfferModel]:
        params = self._query_params()
        return list_offres(
            organisme_id=self.kwargs["organisme_uuid"],
            utilisateur=self.request.user,
            status=OfferStatus(params["statut"]),
            sort=params.get("tri"),
        )
