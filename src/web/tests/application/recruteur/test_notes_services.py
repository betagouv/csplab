from datetime import timedelta
from uuid import uuid4

import pytest
from django.db import IntegrityError
from django.utils import timezone
from faker import Faker

from application.recruteur.services.create_note import create_note
from application.recruteur.services.delete_note import delete_note
from application.recruteur.services.list_notes import list_notes
from application.recruteur.services.update_note import update_note
from application.recruteur.services.update_note_visibility import (
    update_note_visibility,
)
from domain.recruteur.errors.note_errors import NoteIntrouvable
from domain.recruteur.value_objects.roles import (
    AgentOrganismeRole,
    AgentRecrutementRole,
)
from infrastructure.django_apps.commons.enums import ObjectType
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.recruteur.models.note import NoteModel
from infrastructure.factories.candidate.candidature_django_factory import (
    CandidatureDjangoFactory,
    create_recrutement_and_candidature_for_agent,
)
from infrastructure.factories.identite.organisme_django_factory import (
    create_organisme_with_agent,
)
from infrastructure.factories.identite.utilisateur_django_factory import (
    UtilisateurDjangoFactory,
)
from infrastructure.factories.recruteur.note_django_factory import NoteDjangoFactory
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementDjangoFactory,
)
from infrastructure.factories.tag.tag_django_factory import NoteTagDjangoFactory

fake = Faker("fr_FR")


def _logs(note_id):
    return list(
        AuditLogModel.objects.filter(
            object_type=ObjectType.CANDIDATURE, details__id=str(note_id)
        )
    )


class TestListNotes:
    def test_returns_notes_newest_first(self, db):
        agent, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent()
        )
        older = NoteDjangoFactory(candidature=candidature)
        newer = NoteDjangoFactory(candidature=candidature)
        NoteModel.objects.filter(pk=older.pk).update(
            created_at=timezone.now() - timedelta(days=1)
        )

        notes = list_notes(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.id,
            utilisateur=agent.utilisateur,
        )

        assert [note.pk for note in notes] == [newer.pk, older.pk]

    def test_ignores_soft_deleted_notes(self, db):
        agent, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent()
        )
        kept = NoteDjangoFactory(candidature=candidature)
        NoteDjangoFactory(candidature=candidature, supprimee_le=timezone.now())

        notes = list_notes(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.id,
            utilisateur=agent.utilisateur,
        )

        assert [note.pk for note in notes] == [kept.pk]

    def test_ignores_other_candidatures(self, db):
        agent, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent()
        )
        NoteDjangoFactory()

        notes = list_notes(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.id,
            utilisateur=agent.utilisateur,
        )

        assert list(notes) == []

    # TODO(#2404): remove — nominal case covered by the view's query-budget test
    def test_loads_author_without_extra_queries(self, db, django_assert_num_queries):
        agent, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent()
        )
        notes = NoteDjangoFactory.create_batch(3, candidature=candidature)

        result = list(
            list_notes(
                organisme_id=organisme.id,
                recrutement_id=recrutement.pk,
                candidature_id=candidature.id,
                utilisateur=agent.utilisateur,
            )
        )

        # notes already loaded above: only the author access is measured
        with django_assert_num_queries(0):
            author_ids = [note.publie_par.utilisateur.pk for note in result]

        assert len(author_ids) == len(notes)

    def test_allowed_for_agent_role_attached_as_contributeur(self, db):
        membre, organisme = create_organisme_with_agent(role=AgentOrganismeRole.AGENT)
        recrutement = RecrutementDjangoFactory(
            organisme=organisme,
            agent_link__agent=membre,
            agent_link__role=AgentRecrutementRole.CONTRIBUTEUR.value,
        )
        candidature = CandidatureDjangoFactory(etape__recrutement=recrutement)
        note = NoteDjangoFactory(candidature=candidature)

        notes = list_notes(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.id,
            utilisateur=membre.utilisateur,
        )

        assert [n.pk for n in notes] == [note.pk]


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
        (log,) = _logs(note.id)
        assert log.action == "NoteAjoutee"
        assert log.actor_id == agent.utilisateur_id

    def test_create_note_has_no_tags_to_load(self, db, django_assert_num_queries):
        agent, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent()
        )

        note = create_note(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.id,
            message=fake.sentence(),
            utilisateur=agent.utilisateur,
        )

        with django_assert_num_queries(0):
            assert note.tags == []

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


class TestUpdateNote:
    def test_update_note_persists_and_logs(self, db):
        agent, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent()
        )
        note = NoteDjangoFactory(
            candidature=candidature, publie_par=agent, message="avant"
        )

        edited = update_note(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.id,
            note_id=note.id,
            message="après",
            utilisateur=agent.utilisateur,
        )

        assert edited.message == "après"
        assert NoteModel.objects.get(pk=note.id).message == "après"
        (log,) = _logs(note.id)
        assert log.action == "NoteEditee"

    def test_update_note_loads_its_tags(self, db, django_assert_num_queries):
        agent, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent()
        )
        note = NoteDjangoFactory(candidature=candidature, publie_par=agent)
        liaisons = NoteTagDjangoFactory.create_batch(2, note=note)

        edited = update_note(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.id,
            note_id=note.id,
            message="après",
            utilisateur=agent.utilisateur,
        )

        with django_assert_num_queries(0):
            tag_ids = [tag.id for tag in edited.tags]

        assert sorted(tag_ids) == sorted(liaison.tag_id for liaison in liaisons)

    def test_update_note_unknown_note(self, db):
        agent, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent()
        )

        with pytest.raises(NoteIntrouvable):
            update_note(
                organisme_id=organisme.id,
                recrutement_id=recrutement.pk,
                candidature_id=candidature.id,
                note_id=uuid4(),
                message="x",
                utilisateur=agent.utilisateur,
            )

    def test_update_note_of_another_author_is_not_found(self, db):
        agent, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent()
        )
        note = NoteDjangoFactory(candidature=candidature, message="avant")

        with pytest.raises(NoteIntrouvable):
            update_note(
                organisme_id=organisme.id,
                recrutement_id=recrutement.pk,
                candidature_id=candidature.id,
                note_id=note.id,
                message="après",
                utilisateur=agent.utilisateur,
            )

        assert NoteModel.objects.get(pk=note.id).message == "avant"
        assert not _logs(note.id)

    def test_update_note_of_another_candidature_is_not_found(self, db):
        agent, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent()
        )
        note = NoteDjangoFactory(publie_par=agent, message="avant")

        with pytest.raises(NoteIntrouvable):
            update_note(
                organisme_id=organisme.id,
                recrutement_id=recrutement.pk,
                candidature_id=candidature.id,
                note_id=note.id,
                message="après",
                utilisateur=agent.utilisateur,
            )

        assert NoteModel.objects.get(pk=note.id).message == "avant"
        assert not _logs(note.id)

    def test_update_note_soft_deleted_is_not_found(self, db):
        agent, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent()
        )
        note = NoteDjangoFactory(
            candidature=candidature, publie_par=agent, supprimee_le=timezone.now()
        )

        with pytest.raises(NoteIntrouvable):
            update_note(
                organisme_id=organisme.id,
                recrutement_id=recrutement.pk,
                candidature_id=candidature.id,
                note_id=note.id,
                message="x",
                utilisateur=agent.utilisateur,
            )


class TestUpdateNoteVisibility:
    def test_loads_the_note_tags(self, db, django_assert_num_queries):
        agent, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent()
        )
        note = NoteDjangoFactory(
            candidature=candidature, publie_par=agent, est_privee=False
        )
        liaisons = NoteTagDjangoFactory.create_batch(2, note=note)

        edited = update_note_visibility(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.id,
            note_id=note.id,
            est_privee=True,
            utilisateur=agent.utilisateur,
        )

        with django_assert_num_queries(0):
            tag_ids = [tag.id for tag in edited.tags]

        assert sorted(tag_ids) == sorted(liaison.tag_id for liaison in liaisons)


class TestDeleteNote:
    def test_delete_note_soft_deletes_and_logs(self, db):
        agent, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent()
        )
        note = NoteDjangoFactory(candidature=candidature, publie_par=agent)

        delete_note(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.id,
            note_id=note.id,
            utilisateur=agent.utilisateur,
        )

        assert NoteModel.objects.get(pk=note.id).supprimee_le is not None
        (log,) = _logs(note.id)
        assert log.action == "NoteSupprimee"

    def test_delete_note_unknown_note(self, db):
        agent, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent()
        )

        with pytest.raises(NoteIntrouvable):
            delete_note(
                organisme_id=organisme.id,
                recrutement_id=recrutement.pk,
                candidature_id=candidature.id,
                note_id=uuid4(),
                utilisateur=agent.utilisateur,
            )

    def test_delete_note_of_another_author_is_not_found(self, db):
        agent, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent()
        )
        note = NoteDjangoFactory(candidature=candidature)

        with pytest.raises(NoteIntrouvable):
            delete_note(
                organisme_id=organisme.id,
                recrutement_id=recrutement.pk,
                candidature_id=candidature.id,
                note_id=note.id,
                utilisateur=agent.utilisateur,
            )

        assert NoteModel.objects.get(pk=note.id).supprimee_le is None
        assert not _logs(note.id)

    def test_delete_note_of_another_candidature_is_not_found(self, db):
        agent, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent()
        )
        note = NoteDjangoFactory(publie_par=agent)

        with pytest.raises(NoteIntrouvable):
            delete_note(
                organisme_id=organisme.id,
                recrutement_id=recrutement.pk,
                candidature_id=candidature.id,
                note_id=note.id,
                utilisateur=agent.utilisateur,
            )

        assert NoteModel.objects.get(pk=note.id).supprimee_le is None
        assert not _logs(note.id)

    def test_delete_note_twice_is_not_found(self, db):
        agent, organisme, recrutement, candidature = (
            create_recrutement_and_candidature_for_agent()
        )
        note = NoteDjangoFactory(candidature=candidature, publie_par=agent)
        delete_note(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.id,
            note_id=note.id,
            utilisateur=agent.utilisateur,
        )

        with pytest.raises(NoteIntrouvable):
            delete_note(
                organisme_id=organisme.id,
                recrutement_id=recrutement.pk,
                candidature_id=candidature.id,
                note_id=note.id,
                utilisateur=agent.utilisateur,
            )
