import pytest
from django.db import IntegrityError
from faker import Faker

from application.recruteur.services.create_note import create_note
from infrastructure.django_apps.commons.enums import ObjectType
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.recruteur.models.note import NoteModel
from infrastructure.factories.candidate.candidature_django_factory import (
    create_recrutement_and_candidature_for_agent,
)
from infrastructure.factories.identite.utilisateur_django_factory import (
    UtilisateurDjangoFactory,
)

fake = Faker("fr_FR")


def _logs(candidature_id, note_id):
    return list(
        AuditLogModel.objects.filter(
            object_type=ObjectType.CANDIDATURE,
            object_id=candidature_id,
            details__id=str(note_id),
        )
    )


class TestCreateNote:
    def test_create_note_persists_and_logs(self, db):
        agent, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent()
        )
        message = fake.sentence()

        note = create_note(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.id,
            message=message,
            utilisateur=agent.utilisateur,
        )

        saved = NoteModel.objects.get(pk=note.id)
        assert saved.message == message
        assert saved.candidature_id == candidature.id
        assert saved.publie_par_id == agent.utilisateur_id
        assert saved.supprimee_le is None
        (log,) = _logs(candidature.id, note.id)
        assert log.action == "NoteAjoutee"
        assert str(log.actor_id) == str(agent.utilisateur_id)

    @pytest.mark.xfail(
        strict=True,
        raises=IntegrityError,
        reason="publie_par exige un ProfilAgent, absent pour un staff hors organisme",
    )
    # transactional_db : les FK Postgres sont DEFERRABLE INITIALLY DEFERRED,
    # l'IntegrityError n'apparaît qu'au COMMIT, que le fixture `db` n'atteint jamais
    def test_staff_without_profil_agent_can_create_note(self, transactional_db):
        _, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent()
        )
        staff = UtilisateurDjangoFactory(is_staff=True)

        note = create_note(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.id,
            message="x",
            utilisateur=staff,
        )

        assert NoteModel.objects.filter(pk=note.id).exists()
