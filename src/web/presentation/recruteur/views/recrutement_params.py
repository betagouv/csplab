from uuid import UUID

from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from application.recruteur.services.get_recrutement_etapes import (
    get_recrutement_etapes,
)
from application.recruteur.services.initialize_recrutement_etapes import (
    initialize_recrutement_etapes,
)
from application.recruteur.services.update_recrutement_etapes import (
    update_recrutement_etapes,
)
from domain.recruteur.value_objects.categorie_etapes_recrutement import (
    CategorieEtapeRecrutement,
)
from domain.recruteur.value_objects.etape_data import EtapeData
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.api.serializers import ApiErrorSerializer
from presentation.commons.conditional_get import ConditionalGetMixin
from presentation.recruteur.serializers import (
    EtapeRecrutementActionsSerializer,
    UpdateEtapeRecrutementSerializer,
)


@extend_schema_view(
    get=extend_schema(
        summary="Étapes d'un recrutement",
        tags=["recruteur"],
        responses={200: EtapeRecrutementActionsSerializer(many=True)},
    ),
    patch=extend_schema(
        summary="Modifier les étapes d'un recrutement",
        tags=["recruteur"],
        request=UpdateEtapeRecrutementSerializer(many=True),
        responses={
            200: EtapeRecrutementActionsSerializer(many=True),
            409: ApiErrorSerializer,
        },
    ),
)
class RecrutementEtapeView(
    ConditionalGetMixin, AtsErrorsMixin, SessionApiMixin, APIView
):
    def get(
        self, request: Request, organisme_uuid: UUID, recrutement_uuid: UUID
    ) -> Response:
        etapes = get_recrutement_etapes(
            organisme_id=organisme_uuid,
            recrutement_id=recrutement_uuid,
            utilisateur=request.user,
        )
        return Response(EtapeRecrutementActionsSerializer(etapes, many=True).data)

    def patch(
        self, request: Request, organisme_uuid: UUID, recrutement_uuid: UUID
    ) -> Response:
        serializer = UpdateEtapeRecrutementSerializer(data=request.data, many=True)
        serializer.is_valid(raise_exception=True)

        validated_etapes: list = serializer.validated_data  # type: ignore[assignment]
        etapes = update_recrutement_etapes(
            organisme_id=organisme_uuid,
            recrutement_id=recrutement_uuid,
            utilisateur=request.user,
            etapes=[
                EtapeData(
                    etape_uuid=etape.get("etape_uuid"),
                    nom=etape["nom"],
                    categorie=CategorieEtapeRecrutement[etape["categorie"]],
                )
                for etape in validated_etapes
            ],
        )
        return Response(EtapeRecrutementActionsSerializer(etapes, many=True).data)


@extend_schema(
    summary="Réinitialiser les étapes par défaut d'un recrutement",
    tags=["recruteur"],
    request=None,
    responses={
        201: EtapeRecrutementActionsSerializer(many=True),
        400: ApiErrorSerializer,
    },
)
class InitRecrutementEtapeView(AtsErrorsMixin, SessionApiMixin, APIView):
    def post(
        self, request: Request, organisme_uuid: UUID, recrutement_uuid: UUID
    ) -> Response:
        etapes = initialize_recrutement_etapes(
            organisme_id=organisme_uuid,
            recrutement_id=recrutement_uuid,
            utilisateur=request.user,
        )
        serializer = EtapeRecrutementActionsSerializer(etapes, many=True)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
