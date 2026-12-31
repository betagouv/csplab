import pytest
from django.core.management import CommandError, call_command

from infrastructure.django_apps.candidate.models.candidature import CandidatureModel
from infrastructure.django_apps.recruteur.models.etape import EtapeModel
from infrastructure.factories.messagerie.conversation_django_factory import (
    ConversationDjangoFactory,
)
from infrastructure.factories.recruteur.note_django_factory import NoteDjangoFactory
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementDjangoFactory,
)
from infrastructure.factories.seed_recruteur_datas import seed_recruteur_datas
from infrastructure.factories.seed_recruteur_volume import (
    _VOLUME_EMAIL_DOMAIN,
    _VOLUMES_BY_OFFER_REFERENCE,
    seed_recruteur_volume,
)

NB_VOLUME_CANDIDATURES = sum(
    volume
    for volumes in _VOLUMES_BY_OFFER_REFERENCE.values()
    for volume in volumes.values()
)


def _volume_candidatures():
    return CandidatureModel.objects.filter(
        candidat__utilisateur__email__endswith=_VOLUME_EMAIL_DOMAIN
    )


def _annotate_one_volume_candidature():
    candidature = _volume_candidatures().first()
    NoteDjangoFactory(candidature=candidature)
    ConversationDjangoFactory(candidature=candidature)


class TestSeedRecruteurVolume:
    def test_refuses_to_run_in_production(self, db, monkeypatch):
        seed_recruteur_datas()
        monkeypatch.setenv("SCALEWAY_ENV", "prod")

        with pytest.raises(CommandError, match="production"):
            call_command("seed", "volume", "--force")

        assert not _volume_candidatures().exists()

    def test_requires_the_base_seed(self, db):
        with pytest.raises(CommandError, match="lancer « seed base » d'abord"):
            call_command("seed", "volume")

    def test_ignores_foreign_offres_with_the_same_references(self, db):
        for reference in _VOLUMES_BY_OFFER_REFERENCE:
            RecrutementDjangoFactory(offre__reference=reference)

        assert seed_recruteur_volume() == {"status": "base_missing"}
        assert not CandidatureModel.objects.exists()

    def test_spreads_candidatures_over_every_etape_and_survives_a_reseed(self, db):
        seed_recruteur_datas()
        nb_base_candidatures = CandidatureModel.objects.count()

        seed_recruteur_volume()
        _annotate_one_volume_candidature()
        seed_recruteur_volume(force=True)

        assert (
            CandidatureModel.objects.count()
            == nb_base_candidatures + NB_VOLUME_CANDIDATURES
        )
        etapes_remplies = (
            CandidatureModel.objects.filter(
                etape__recrutement__offre__reference="REF-2025-001"
            )
            .values("etape")
            .distinct()
        )
        assert etapes_remplies.count() == len(
            _VOLUMES_BY_OFFER_REFERENCE["REF-2025-001"]
        )
        assert not CandidatureModel.objects.filter(
            etape__nom="Refus", motif_refus__isnull=True
        ).exists()
        assert _volume_candidatures().values("created_at").distinct().count() > 1

    def test_base_reseed_removes_volume_candidatures(self, db):
        seed_recruteur_datas()
        nb_base_candidatures = CandidatureModel.objects.count()
        seed_recruteur_volume()
        _annotate_one_volume_candidature()

        seed_recruteur_datas(force=True)
        assert CandidatureModel.objects.count() == nb_base_candidatures

        assert seed_recruteur_volume()["status"] == "seeded"

    def test_names_a_renamed_etape(self, db):
        seed_recruteur_datas()
        EtapeModel.objects.filter(
            recrutement__offre__reference="REF-2025-001", nom="Entretien"
        ).update(nom="Entretien RH")

        with pytest.raises(
            CommandError, match="« Entretien » absente du recrutement REF-2025-001"
        ):
            call_command("seed", "volume")

        assert not _volume_candidatures().exists()
