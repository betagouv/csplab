import secrets
from uuid import UUID

import filetype
import pytest
from django.contrib.auth import authenticate
from django.core.management import CommandError, call_command
from django.db import models

from domain.candidate.value_objects.statut_candidature import StatutCandidature
from infrastructure.django_apps.candidate.enums.type_document import TypeDocument
from infrastructure.django_apps.candidate.models.candidature import CandidatureModel
from infrastructure.django_apps.candidate.models.document import DocumentModel
from infrastructure.django_apps.ingestion.models.source import SourceModel
from infrastructure.django_apps.messagerie.models import (
    ConversationModel,
    MessageDocumentModel,
    MessageModel,
)
from infrastructure.django_apps.users.models import UserModel
from infrastructure.factories.identite.utilisateur_django_factory import (
    UtilisateurDjangoFactory,
)
from infrastructure.factories.seed_recruteur_datas import (
    _ADMIN_SPEC,
    _AGENTS_SPECS,
    _CANDIDATS_SPECS,
    _CONVERSATIONS_SPECS,
    seed_recruteur_datas,
)

SEED_EMAILS = [
    _AGENTS_SPECS[0]["email"],
    _ADMIN_SPEC["email"],
    _CANDIDATS_SPECS[0]["email"],
]


class TestSeedRecruteurDatas:
    def test_refuses_to_run_in_production(self, db, monkeypatch):
        seed_recruteur_datas()
        ids_before = set(
            UserModel.objects.filter(email__in=SEED_EMAILS).values_list("pk", flat=True)
        )
        monkeypatch.setenv("SCALEWAY_ENV", "prod")

        with pytest.raises(CommandError, match="production"):
            call_command("seed_recruteur_datas", "--force")

        ids_after = set(
            UserModel.objects.filter(email__in=SEED_EMAILS).values_list("pk", flat=True)
        )
        assert ids_after == ids_before
        assert len(ids_before) == len(SEED_EMAILS)

    def test_accounts_log_in_with_the_configured_password(self, db, monkeypatch):
        password = secrets.token_urlsafe()
        monkeypatch.setenv("SEED_USER_PASSWORD", password)

        seed_recruteur_datas()

        for email in SEED_EMAILS:
            assert authenticate(username=email, password=password) is not None, email

    def test_accounts_log_in_with_the_generated_password(self, db, monkeypatch):
        monkeypatch.delenv("SEED_USER_PASSWORD", raising=False)

        context = seed_recruteur_datas()

        user = authenticate(
            username=_AGENTS_SPECS[0]["email"], password=context["seed_password"]
        )
        assert user is not None

    def test_submitted_candidatures_carry_a_pdf_cv_and_survive_a_reseed(self, db):
        seed_recruteur_datas()
        seed_recruteur_datas(force=True)

        submitted = CandidatureModel.objects.filter(
            statut=StatutCandidature.SOUMISE.value
        )
        cvs = DocumentModel.objects.filter(type_document=TypeDocument.CV.value)
        assert set(cvs.values_list("candidature_id", flat=True)) == set(
            submitted.values_list("id", flat=True)
        )
        with cvs.first().fichier.open("rb") as cv_file:  # type: ignore[union-attr]
            assert filetype.guess(cv_file.read(262)).mime == "application/pdf"

    def test_reseed_removes_candidats_seeded_with_their_former_address(self, db):
        seed_recruteur_datas()
        former_email = "alice.martin" + "@candidat.fr"
        UtilisateurDjangoFactory(email=former_email)

        seed_recruteur_datas(force=True)

        assert not UserModel.objects.filter(email=former_email).exists()

    def test_seed_messagerie_survives_a_reseed(self, db):
        seed_recruteur_datas()
        seed_recruteur_datas(force=True)

        assert ConversationModel.objects.count() == len(_CONVERSATIONS_SPECS)
        assert MessageModel.objects.filter(
            auteur_id=models.F("conversation__candidature__candidat_id")
        ).exists()
        attachment = MessageDocumentModel.objects.get()
        assert (
            attachment.document.candidature
            == attachment.message.conversation.candidature
        )
        agent_email = _AGENTS_SPECS[0]["email"]
        assert ConversationModel.objects.exclude(
            lectures__utilisateur__email=agent_email
        ).exists()

    def test_reseed_keeps_only_the_seed_sources(self, db):
        seed_recruteur_datas()
        seed_recruteur_datas(force=True)

        # miroir de _SOURCES_SPECS au 19/10
        assert set(SourceModel.objects.values_list("source_id", flat=True)) == {
            UUID("00000000-0000-0000-0000-0000000000a1"),
            UUID("00000000-0000-0000-0000-0000000000a2"),
        }
