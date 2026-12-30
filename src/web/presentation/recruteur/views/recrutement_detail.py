from collections.abc import Sequence
from functools import partial
from uuid import UUID

from django.db.models import QuerySet
from django.http import HttpResponseBase
from drf_spectacular.utils import extend_schema
from rest_framework.generics import ListAPIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from application.recruteur.services.change_etape_candidatures import (
    change_etape_candidatures,
)
from application.recruteur.services.get_recrutement import (
    get_recrutement,
)
from application.recruteur.services.list_candidatures import (
    list_candidatures,
)
from infrastructure.django_apps.candidate.models.candidature import CandidatureModel
from infrastructure.django_apps.recruteur.models.etape import (
    EtapeModel,
    etapes_ordonnees,
)
from infrastructure.django_apps.recruteur.models.recrutement import RecrutementModel
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.commons.conditional_get import ConditionalGetMixin
from presentation.commons.pagination import PaginationSchemaDuSerializer
from presentation.recruteur.serializers import (
    CandidatureListeSerializer,
    ChangerEtapeCandidaturesSerializer,
    ChangerEtapeResultatSerializer,
    EtapeRecrutementModelSerializer,
    RecrutementDetailSerializer,
    RecrutementListeSerializer,
)


@extend_schema(
    summary="Détail d'un recrutement",
    tags=["recruteur"],
    responses={200: RecrutementDetailSerializer},
)
class RecrutementDetailView(
    ConditionalGetMixin, AtsErrorsMixin, SessionApiMixin, APIView
):
    def get(
        self, request: Request, organisme_uuid: UUID, recrutement_uuid: UUID
    ) -> Response:
        recrutement = get_recrutement(
            organisme_id=organisme_uuid,
            recrutement_id=recrutement_uuid,
            utilisateur=request.user,
        )
        return Response(RecrutementDetailSerializer(recrutement).data)


@extend_schema(
    summary="Détail d'un recrutement — vue liste (paginée)",
    tags=["recruteur"],
    responses={200: RecrutementListeSerializer},
)
class RecrutementListeView(
    ConditionalGetMixin, AtsErrorsMixin, SessionApiMixin, ListAPIView
):
    serializer_class = CandidatureListeSerializer
    pagination_class = PaginationSchemaDuSerializer
    recrutement: RecrutementModel
    candidatures: QuerySet[CandidatureModel]
    etapes: QuerySet[EtapeModel]

    def list(self, request: Request, *args, **kwargs) -> HttpResponseBase:
        self.recrutement, self.candidatures, self.etapes = list_candidatures(
            organisme_id=self.kwargs["organisme_uuid"],
            recrutement_id=self.kwargs["recrutement_uuid"],
            utilisateur=request.user,
        )
        return self.respond_unless_unchanged(
            request,
            self.recrutement.list_version,
            partial(super().list, request, *args, **kwargs),
        )

    def get_queryset(self) -> QuerySet[CandidatureModel]:
        return self.candidatures

    def get_paginated_response(self, data: Sequence[dict]) -> Response:
        response = super().get_paginated_response(data)
        response.data["etapes"] = EtapeRecrutementModelSerializer(
            etapes_ordonnees(self.recrutement, self.etapes), many=True
        ).data
        return response


@extend_schema(
    summary="Changer l'étape d'une ou plusieurs candidatures (batch, statique)",
    tags=["recruteur"],
    request=ChangerEtapeCandidaturesSerializer,
    responses={200: ChangerEtapeResultatSerializer},
)
class RecrutementCandidaturesEtapeView(AtsErrorsMixin, SessionApiMixin, APIView):
    def patch(
        self, request: Request, organisme_uuid: UUID, recrutement_uuid: UUID
    ) -> Response:
        serializer = ChangerEtapeCandidaturesSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        reussites, echecs = change_etape_candidatures(
            organisme_id=organisme_uuid,
            recrutement_id=recrutement_uuid,
            utilisateur=request.user,
            etape_cible_id=data["etape_cible_uuid"],
            candidature_ids=[c["candidature_uuid"] for c in data["candidatures"]],
            motif_refus=data.get("motif_refus"),
        )
        return Response(
            ChangerEtapeResultatSerializer(
                {
                    "reussites": reussites,
                    "echecs": [
                        {"candidature_uuid": cid, "raison": reason}
                        for cid, reason in echecs
                    ],
                }
            ).data
        )
