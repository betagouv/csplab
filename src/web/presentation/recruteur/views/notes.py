from uuid import UUID

from django.db.models import QuerySet
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from application.recruteur.services.create_note import create_note
from application.recruteur.services.delete_note import delete_note
from application.recruteur.services.list_notes import (
    list_notes,
    with_authorized_actions,
)
from application.recruteur.services.update_note import update_note
from application.recruteur.services.update_note_visibility import (
    update_note_visibility,
)
from infrastructure.django_apps.recruteur.models.note import NoteModel
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.commons.conditional_get import NoStoreMixin
from presentation.commons.pagination import TaillePageNumberPagination
from presentation.recruteur.serializers import (
    CreateNoteSerializer,
    NoteDetailSerializer,
    NoteSerializer,
    NoteVisibiliteSerializer,
    UpdateNoteSerializer,
)


class NoteBaseView(AtsErrorsMixin, SessionApiMixin, APIView):
    pass


@extend_schema_view(
    get=extend_schema(
        summary="Liste des notes d'une candidature",
        tags=["recruteur"],
        responses={200: NoteSerializer(many=True)},
    ),
    post=extend_schema(
        summary="Ajouter une note à une candidature",
        tags=["recruteur"],
        request=CreateNoteSerializer,
        responses={201: NoteDetailSerializer},
    ),
)
class CandidatureNotesView(NoStoreMixin, NoteBaseView, ListAPIView):
    serializer_class = NoteSerializer
    pagination_class = TaillePageNumberPagination

    def get_queryset(self):
        return list_notes(
            organisme_id=self.kwargs["organisme_uuid"],
            recrutement_id=self.kwargs["recrutement_uuid"],
            candidature_id=self.kwargs["candidature_uuid"],
            utilisateur=self.request.user,
        )

    def paginate_queryset(self, queryset: QuerySet[NoteModel]) -> list | None:
        page = super().paginate_queryset(queryset)
        return (
            None
            if page is None
            else with_authorized_actions(page, utilisateur=self.request.user)
        )

    def post(
        self,
        request: Request,
        organisme_uuid: UUID,
        recrutement_uuid: UUID,
        candidature_uuid: UUID,
    ) -> Response:
        serializer = CreateNoteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        note = create_note(
            organisme_id=organisme_uuid,
            recrutement_id=recrutement_uuid,
            candidature_id=candidature_uuid,
            utilisateur=request.user,
            **serializer.validated_data,
        )
        return Response(
            NoteDetailSerializer(note).data,
            status=status.HTTP_201_CREATED,
        )


@extend_schema_view(
    patch=extend_schema(
        summary="Modifier une note d'une candidature",
        tags=["recruteur"],
        request=UpdateNoteSerializer,
        responses={200: NoteDetailSerializer},
    ),
    delete=extend_schema(
        summary="Supprimer une note d'une candidature",
        tags=["recruteur"],
        responses={204: None},
    ),
)
class CandidatureNoteDetailView(NoteBaseView):
    def patch(
        self,
        request: Request,
        organisme_uuid: UUID,
        recrutement_uuid: UUID,
        candidature_uuid: UUID,
        note_uuid: UUID,
    ) -> Response:
        serializer = UpdateNoteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        note = update_note(
            organisme_id=organisme_uuid,
            recrutement_id=recrutement_uuid,
            candidature_id=candidature_uuid,
            note_id=note_uuid,
            utilisateur=request.user,
            **serializer.validated_data,
        )
        return Response(NoteDetailSerializer(note).data)

    def delete(
        self,
        request: Request,
        organisme_uuid: UUID,
        recrutement_uuid: UUID,
        candidature_uuid: UUID,
        note_uuid: UUID,
    ) -> Response:
        delete_note(
            organisme_id=organisme_uuid,
            recrutement_id=recrutement_uuid,
            candidature_id=candidature_uuid,
            note_id=note_uuid,
            utilisateur=request.user,
        )
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema_view(
    put=extend_schema(
        summary="Modifier la visibilité d'une note d'une candidature",
        tags=["recruteur"],
        request=NoteVisibiliteSerializer,
        responses={200: NoteDetailSerializer},
    ),
)
class CandidatureNoteVisibiliteView(NoteBaseView):
    def put(
        self,
        request: Request,
        organisme_uuid: UUID,
        recrutement_uuid: UUID,
        candidature_uuid: UUID,
        note_uuid: UUID,
    ) -> Response:
        serializer = NoteVisibiliteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        note = update_note_visibility(
            organisme_id=organisme_uuid,
            recrutement_id=recrutement_uuid,
            candidature_id=candidature_uuid,
            note_id=note_uuid,
            utilisateur=request.user,
            **serializer.validated_data,
        )
        return Response(NoteDetailSerializer(note).data)
