import logging
import secrets
from uuid import UUID

import filetype
import pytest
from django.contrib.auth import authenticate
from django.core.management import CommandError, call_command
from django.db import models
from django.utils import timezone

from config.logger_names import LoggerName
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
from infrastructure.django_apps.recruteur.models.organisme import (
    OrganismeAgentModel,
    OrganismeModel,
)
from infrastructure.django_apps.recruteur.models.recrutement import RecrutementModel
from infrastructure.django_apps.referentiel.models.metier import MetierModel
from infrastructure.django_apps.referentiel.models.offer import OfferModel
from infrastructure.django_apps.users.models import ProfilAgentModel, UserModel
from infrastructure.factories.candidate.candidature_django_factory import (
    create_recrutement_with_candidature,
)
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeAgentDjangoFactory,
)
from infrastructure.factories.identite.utilisateur_django_factory import (
    UtilisateurDjangoFactory,
)
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementAgentDjangoFactory,
    RecrutementDjangoFactory,
)
from infrastructure.factories.referentiel.metier_django_factory import (
    MetierDjangoFactory,
)
from infrastructure.factories.seed_recruteur_datas import (
    _ADMIN_SPEC,
    _AGENTS_SPECS,
    _CANDIDATS_SPECS,
    _CONVERSATIONS_SPECS,
    _ORGANISME_SIRET,
    seed_recruteur_datas,
)
from infrastructure.factories.seed_shared import OFFRES_ACTIVES_SPECS

SEED_EMAILS = [
    _AGENTS_SPECS[0]["email"],
    _ADMIN_SPEC["email"],
    _CANDIDATS_SPECS[0]["email"],
]


def _seed_organisme() -> OrganismeModel:
    return OrganismeModel.objects.get(siret=_ORGANISME_SIRET)


def _state() -> dict[str, set]:
    return {
        model.__name__: set(model.objects.values_list("pk", flat=True))
        for model in (
            CandidatureModel,
            MetierModel,
            OfferModel,
            OrganismeAgentModel,
            RecrutementModel,
            SourceModel,
            UserModel,
        )
    }


@pytest.fixture(name="seed_output")
def seed_output_fixture(caplog, capsys):
    logger = logging.getLogger(LoggerName.RECRUTEUR.value)
    caplog.set_level(logging.INFO, logger=logger.name)
    logger.addHandler(caplog.handler)

    def read() -> str:
        captured = capsys.readouterr()
        return caplog.text + captured.out + captured.err

    yield read
    logger.removeHandler(caplog.handler)


class TestSeedRecruteurDatas:
    def test_refuses_to_run_in_production(self, db, monkeypatch):
        seed_recruteur_datas()
        ids_before = set(
            UserModel.objects.filter(email__in=SEED_EMAILS).values_list("pk", flat=True)
        )
        monkeypatch.setenv("SCALEWAY_ENV", "prod")

        with pytest.raises(CommandError, match="production"):
            call_command("seed", "base", "--force")

        ids_after = set(
            UserModel.objects.filter(email__in=SEED_EMAILS).values_list("pk", flat=True)
        )
        assert ids_after == ids_before
        assert len(ids_before) == len(SEED_EMAILS)

    def test_configured_password_opens_accounts_and_stays_hidden(
        self, db, monkeypatch, seed_output
    ):
        password = secrets.token_urlsafe()
        monkeypatch.setenv("SEED_USER_PASSWORD", password)

        call_command("seed", "base")

        for email in SEED_EMAILS:
            assert authenticate(username=email, password=password) is not None, email
        output = seed_output()
        assert "mot de passe défini par SEED_USER_PASSWORD" in output
        assert "aléatoire" not in output
        assert password not in output

    def test_generated_password_opens_accounts_and_stays_hidden(
        self, db, monkeypatch, seed_output
    ):
        password = secrets.token_urlsafe()
        monkeypatch.delenv("SEED_USER_PASSWORD", raising=False)
        monkeypatch.setattr(secrets, "token_urlsafe", lambda _: password)

        call_command("seed", "base")

        for email in SEED_EMAILS:
            assert authenticate(username=email, password=password) is not None, email
        output = seed_output()
        assert "mot de passe aléatoire, non affiché" in output
        assert (
            "définir SEED_USER_PASSWORD puis relancer « seed base --force »" in output
        )
        assert password not in output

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

    def test_offres_belong_to_the_organisme_of_their_recrutement(self, db):
        seed_recruteur_datas()

        offres = OfferModel.objects.all()
        assert offres.exists()
        assert not offres.exclude(
            organisme_id=models.F("recrutement__organisme_id")
        ).exists()

    def test_reseed_keeps_only_the_seed_sources(self, db):
        seed_recruteur_datas()
        seed_recruteur_datas(force=True)

        # miroir de _SOURCES_SPECS au 19/10
        assert set(SourceModel.objects.values_list("source_id", flat=True)) == {
            UUID("00000000-0000-0000-0000-0000000000a1"),
            UUID("00000000-0000-0000-0000-0000000000a2"),
        }

    def test_reseed_refuses_an_organisme_with_another_recrutement(self, db):
        seed_recruteur_datas()
        RecrutementDjangoFactory(organisme=_seed_organisme())
        before = _state()

        with pytest.raises(
            CommandError, match=r"1 recrutement\(s\) et 0 agent"
        ) as error:
            call_command("seed", "base", "--force")

        message = str(error.value)
        assert "démo : python manage.py seed demo --force --dry-run" in message
        assert "mise run web:db:reset, qui efface toute la base" in message
        assert _state() == before

    def test_reseed_refuses_an_organisme_with_another_agent(self, db):
        seed_recruteur_datas()
        liaison = OrganismeAgentDjangoFactory(organisme=_seed_organisme())
        before = _state()

        with pytest.raises(
            CommandError, match=r"0 recrutement\(s\) et 1 agent"
        ) as error:
            call_command("seed", "base", "--force")

        assert liaison.agent.utilisateur.email not in str(error.value)
        assert _state() == before

    def test_reseed_ignores_revoked_agents(self, db):
        seed_recruteur_datas()
        OrganismeAgentDjangoFactory(
            organisme=_seed_organisme(), date_revocation=timezone.now()
        )

        assert seed_recruteur_datas(force=True)["status"] == "seeded"

    def test_failed_deletion_changes_nothing(self, db):
        seed_recruteur_datas()
        agent = ProfilAgentModel.objects.get(
            utilisateur__email=_AGENTS_SPECS[0]["email"]
        )
        RecrutementAgentDjangoFactory(agent=agent)
        before = _state()

        with pytest.raises(models.ProtectedError):
            seed_recruteur_datas(force=True)

        assert _state() == before

    def test_failed_creation_changes_nothing(self, db, monkeypatch, tmp_path):
        seed_recruteur_datas()
        before = _state()
        monkeypatch.setattr(
            "infrastructure.factories.seed_recruteur_datas.SEED_CV",
            tmp_path / "missing.pdf",
        )

        with pytest.raises(FileNotFoundError):
            seed_recruteur_datas(force=True)

        assert _state() == before

    @pytest.mark.parametrize("field", ["reference", "title"])
    def test_reseed_keeps_an_offre_sharing_only_one_field(self, db, field):
        seed_recruteur_datas()
        recrutement, candidature = create_recrutement_with_candidature(
            **{f"offre__{field}": OFFRES_ACTIVES_SPECS[0][field]}
        )

        seed_recruteur_datas(force=True)

        assert OfferModel.objects.filter(pk=recrutement.pk).exists()
        assert RecrutementModel.objects.filter(pk=recrutement.pk).exists()
        assert CandidatureModel.objects.filter(pk=candidature.pk).exists()

    def test_reseed_keeps_a_metier_with_the_same_code(self, db):
        seed_recruteur_datas()
        metier = MetierDjangoFactory(
            offer_family_code="ERJUR001", libelle_long="Cadre juridique"
        )

        seed_recruteur_datas(force=True)

        assert MetierModel.objects.filter(pk=metier.pk).exists()

    def test_reseed_removes_offres_of_former_seeds(self, db):
        seed_recruteur_datas()
        # Former seeds gave this title another reference and each offer its own source.
        former = RecrutementDjangoFactory(
            organisme=_seed_organisme(),
            offre__reference="REF-2025-006",
            offre__title="Chargé de mission",
        )

        seed_recruteur_datas(force=True)

        assert not OfferModel.objects.filter(pk=former.pk).exists()
