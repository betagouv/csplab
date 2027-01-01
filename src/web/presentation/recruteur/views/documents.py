from uuid import UUID

from django.conf import settings
from django.http import FileResponse
from django.utils.decorators import method_decorator
from django.views.decorators.clickjacking import xframe_options_sameorigin
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework.generics import ListAPIView
from rest_framework.request import Request
from rest_framework.views import APIView

from application.recruteur.services.list_documents import list_documents
from application.recruteur.services.read_document import read_document
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.api.serializers import ApiErrorSerializer
from presentation.commons.conditional_get import ConditionalGetMixin, NoStoreMixin
from presentation.commons.pagination import PageNumberLimitPagination
from presentation.recruteur.serializers import DocumentListeSerializer


@extend_schema(
    summary="Télécharger un document de candidature",
    tags=["recruteur"],
    responses={
        **{
            (200, content_type): OpenApiTypes.BINARY
            for content_type in sorted(settings.ALLOWED_DOCUMENT_CONTENT_TYPES)
        },
        415: ApiErrorSerializer,
    },
)
class DocumentView(NoStoreMixin, AtsErrorsMixin, SessionApiMixin, APIView):
    @method_decorator(xframe_options_sameorigin)
    def get(
        self,
        request: Request,
        organisme_uuid: UUID,
        recrutement_uuid: UUID,
        candidature_uuid: UUID,
        document_uuid: UUID,
    ) -> FileResponse:
        document, content_type = read_document(
            organisme_id=organisme_uuid,
            recrutement_id=recrutement_uuid,
            candidature_id=candidature_uuid,
            document_id=document_uuid,
            utilisateur=request.user,
        )
        return FileResponse(
            document.fichier.open("rb"),
            content_type=content_type,
            as_attachment=False,
            filename=document.nom_original,
        )


@extend_schema(
    summary="Lister les documents d'une candidature",
    tags=["recruteur"],
    responses={200: DocumentListeSerializer(many=True)},
)
class CandidatureDocumentsView(
    ConditionalGetMixin, AtsErrorsMixin, SessionApiMixin, ListAPIView
):
    serializer_class = DocumentListeSerializer
    pagination_class = PageNumberLimitPagination

    def get_queryset(self):
        return list_documents(
            organisme_id=self.kwargs["organisme_uuid"],
            recrutement_id=self.kwargs["recrutement_uuid"],
            candidature_id=self.kwargs["candidature_uuid"],
            utilisateur=self.request.user,
        )
