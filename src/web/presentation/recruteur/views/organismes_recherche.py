from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from application.recruteur.services.search_organismes import search_organismes
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.commons.conditional_get import ConditionalGetMixin
from presentation.recruteur.serializers import (
    OrganismeRechercheSerializer,
    RechercheOrganismeQuerySerializer,
)


@extend_schema_view(
    get=extend_schema(
        summary="Rechercher des organismes par nom",
        tags=["recruteur"],
        parameters=[RechercheOrganismeQuerySerializer],
        responses={200: OrganismeRechercheSerializer(many=True)},
    ),
)
class OrganismesRechercheView(
    ConditionalGetMixin, AtsErrorsMixin, SessionApiMixin, APIView
):
    def get(self, request: Request) -> Response:
        query = RechercheOrganismeQuerySerializer(data=request.query_params)
        query.is_valid(raise_exception=True)

        organismes = search_organismes(
            utilisateur=request.user,
            nom=query.validated_data["nom"],
            taille=query.validated_data["taille"],
        )
        return Response(OrganismeRechercheSerializer(organismes, many=True).data)
