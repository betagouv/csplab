from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID

from django.core.files.base import ContentFile
from django.utils import timezone
from referentiel.value_objects.category import Category
from referentiel.value_objects.verse import Verse

from infrastructure.django_apps.candidate.enums.type_document import TypeDocument
from infrastructure.django_apps.candidate.models.candidature import CandidatureModel
from infrastructure.django_apps.candidate.models.document import DocumentModel
from infrastructure.django_apps.messagerie.models import (
    ConversationModel,
    MessageDocumentModel,
    MessageModel,
)
from infrastructure.django_apps.recruteur.models.note import NoteModel
from infrastructure.django_apps.referentiel.models.offer import (
    OfferModel,
    OfferQuerySet,
)
from infrastructure.django_apps.users.models import UserModel
from infrastructure.factories.candidate.document_django_factory import (
    DocumentDjangoFactory,
)

SEED_CV = Path(__file__).parent / "seed_documents" / "cv.pdf"

OFFRES_ACTIVES_SPECS = [
    {
        "title": "Chargé de mission numérique",
        "reference": "REF-2025-001",
        "verse": Verse.FPE.value,
        "categories": [Category.A.value],
        "publication_date": datetime(2025, 6, 22, tzinfo=UTC),
    },
    {
        "title": "Responsable RH",
        "reference": "REF-2025-002",
        "verse": Verse.FPE.value,
        "categories": [Category.A.value],
        "publication_date": datetime(2025, 6, 22, tzinfo=UTC),
    },
    {
        "title": "Ingénieur infrastructure cloud",
        "reference": "REF-2025-003",
        "verse": Verse.FPE.value,
        "categories": [Category.A.value],
        "publication_date": datetime(2025, 6, 21, tzinfo=UTC),
    },
    {
        "title": "Juriste droit public",
        "reference": "REF-2025-004",
        "verse": Verse.FPT.value,
        "categories": [Category.A.value],
        "publication_date": datetime(2025, 6, 21, tzinfo=UTC),
    },
    {
        "title": "Chargé de communication",
        "reference": "REF-2025-005",
        "verse": Verse.FPE.value,
        "categories": [Category.B.value],
        "publication_date": datetime(2025, 6, 2, tzinfo=UTC),
    },
    {
        "title": "Analyste budgétaire",
        "reference": "REF-2025-006",
        "verse": Verse.FPE.value,
        "categories": [Category.A.value],
        "publication_date": datetime(2025, 6, 1, tzinfo=UTC),
    },
    {
        "title": "Chargé de mission",
        "reference": "REF-2025-007",
        "verse": Verse.FPE.value,
        "categories": [Category.A.value],
        "publication_date": datetime(2025, 6, 1, tzinfo=UTC),
    },
]

OFFRES_ARCHIVEES_SPECS = [
    {
        "title": "Directeur des systèmes d'information",
        "reference": "REF-2024-A01",
        "verse": Verse.FPE.value,
        "categories": [Category.A.value],
        "publication_date": datetime(2024, 12, 1, tzinfo=UTC),
        "archived_at": timezone.make_aware(datetime(2025, 3, 1)),
    },
    {
        "title": "Chef de projet transformation numérique",
        "reference": "REF-2024-A02",
        "verse": Verse.FPE.value,
        "categories": [Category.A.value],
        "publication_date": datetime(2024, 11, 15, tzinfo=UTC),
        "archived_at": timezone.make_aware(datetime(2025, 2, 15)),
    },
    {
        "title": "Conseiller en mobilité professionnelle",
        "reference": "REF-2024-A03",
        "verse": Verse.FPT.value,
        "categories": [Category.B.value],
        "publication_date": datetime(2024, 10, 1, tzinfo=UTC),
        "archived_at": timezone.make_aware(datetime(2025, 1, 15)),
    },
]

OFFRES_BRIANCON_SPECS = [
    {
        "title": "Agent technique polyvalent",
        "reference": "REF-2025-B01",
        "verse": Verse.FPT.value,
        "categories": [Category.C.value],
        "publication_date": datetime(2025, 5, 12, tzinfo=UTC),
    },
    {
        "title": "Responsable des services techniques",
        "reference": "REF-2025-B02",
        "verse": Verse.FPT.value,
        "categories": [Category.B.value],
        "publication_date": datetime(2025, 5, 20, tzinfo=UTC),
    },
]


def seed_cv(
    candidature: CandidatureModel, utilisateur: UserModel, content: bytes
) -> None:
    nom_original = f"CV {utilisateur.get_full_name()}.pdf"
    DocumentDjangoFactory(
        candidature=candidature,
        type_document=TypeDocument.CV.value,
        fichier=ContentFile(content, name=nom_original),
        nom_original=nom_original,
        content_type="application/pdf",
        taille=len(content),
        depose_par=utilisateur,
    )


def delete_candidatures(candidature_ids: list[UUID]) -> None:
    MessageDocumentModel.objects.filter(
        message__conversation__candidature_id__in=candidature_ids
    ).delete()
    DocumentModel.objects.filter(candidature_id__in=candidature_ids).delete()
    MessageModel.objects.filter(
        conversation__candidature_id__in=candidature_ids
    ).delete()
    ConversationModel.objects.filter(candidature_id__in=candidature_ids).delete()
    NoteModel.objects.filter(candidature_id__in=candidature_ids).delete()
    CandidatureModel.objects.filter(id__in=candidature_ids).delete()


def seed_offres() -> OfferQuerySet:
    specs = OFFRES_ACTIVES_SPECS + OFFRES_ARCHIVEES_SPECS + OFFRES_BRIANCON_SPECS
    # Not by source: former seeds gave each offer its own random source.
    return OfferModel.objects.filter(
        reference__in=[spec["reference"] for spec in specs],
        title__in=[spec["title"] for spec in specs],
    )
