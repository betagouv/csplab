from unittest.mock import Mock, patch
from uuid import uuid4

import pytest
from django.db import OperationalError, connections
from django.db.models.sql.subqueries import DeleteQuery

from application.recruteur.services.add_candidature_tag import add_candidature_tag
from application.recruteur.services.add_note_tag import add_note_tag
from application.recruteur.services.create_tag import create_tag
from application.recruteur.services.delete_tag import delete_tag
from application.recruteur.services.remove_candidature_tag import (
    remove_candidature_tag,
)
from application.recruteur.services.remove_note_tag import remove_note_tag
from application.recruteur.services.update_tag import update_tag
from domain.recruteur.value_objects.roles import AgentOrganismeRole
from infrastructure.django_apps.commons.enums import AuditAction
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.tag.models import (
    CandidatureTagModel,
    NoteTagModel,
    TagCategory,
    TagColor,
    TagModel,
)
from infrastructure.factories.candidate.candidature_django_factory import (
    create_recrutement_and_candidature_for_agent,
)
from infrastructure.factories.identite.organisme_django_factory import (
    create_organisme_with_agent,
)
from infrastructure.factories.recruteur.note_django_factory import NoteDjangoFactory
from infrastructure.factories.tag.tag_django_factory import (
    CandidatureTagDjangoFactory,
    NoteTagDjangoFactory,
    RecrutementAgentTagDjangoFactory,
    TagDjangoFactory,
)


@pytest.fixture(name="superviseur")
def superviseur_fixture(db):
    return create_organisme_with_agent(role=AgentOrganismeRole.SUPERVISEUR)


@patch.object(
    AuditLogModel,
    "save",
    new=Mock(side_effect=RuntimeError("audit log write failed")),
)
def test_rolls_back_when_audit_log_fails(superviseur):
    agent, organisme = superviseur

    with pytest.raises(RuntimeError):
        create_tag(
            organisme_id=organisme.id,
            utilisateur=agent.utilisateur,
            name="Expert",
            category=TagCategory.CANDIDATURE,
        )

    assert not TagModel.objects.exists()


@patch.object(
    AuditLogModel,
    "save",
    new=Mock(side_effect=RuntimeError("audit log write failed")),
)
def test_update_rolls_back_when_audit_log_fails(superviseur):
    agent, organisme = superviseur
    tag = TagDjangoFactory(organisme=organisme, name="Expert")

    with pytest.raises(RuntimeError):
        update_tag(
            organisme_id=organisme.id,
            tag_id=tag.id,
            utilisateur=agent.utilisateur,
            name="Bon profil",
            color=TagColor.BLEU,
        )

    tag.refresh_from_db()
    assert tag.name == "Expert"


_save_original = AuditLogModel.save


def _audit_fails_on(action):
    def save(self, *args, **kwargs):
        if self.action == action:
            raise RuntimeError("audit log write failed")
        return _save_original(self, *args, **kwargs)

    return patch.object(AuditLogModel, "save", save)


@pytest.mark.parametrize(
    ("category", "usage_factory", "failing_action"),
    [
        (TagCategory.CANDIDATURE, None, AuditAction.TAG_DELETED),
        (
            TagCategory.CANDIDATURE,
            CandidatureTagDjangoFactory,
            AuditAction.CANDIDATURE_TAG_DETACHED,
        ),
        (TagCategory.NOTE, NoteTagDjangoFactory, AuditAction.NOTE_TAG_DETACHED),
        (
            TagCategory.RECRUTEMENT_AGENT,
            RecrutementAgentTagDjangoFactory,
            AuditAction.RECRUTEMENT_AGENT_TAG_DETACHED,
        ),
    ],
    ids=["unused", "candidature", "note", "recrutement_agent"],
)
def test_delete_rolls_back_when_audit_log_fails(
    superviseur, category, usage_factory, failing_action
):
    agent, organisme = superviseur
    tag = TagDjangoFactory(organisme=organisme, category=category)
    usage = usage_factory(tag=tag) if usage_factory else None

    with _audit_fails_on(failing_action), pytest.raises(RuntimeError):
        delete_tag(
            organisme_id=organisme.id, tag_id=tag.id, utilisateur=agent.utilisateur
        )

    assert TagModel.objects.filter(pk=tag.pk).exists()
    if usage:
        assert type(usage).objects.filter(pk=usage.pk).exists()


@patch.object(
    AuditLogModel,
    "save",
    new=Mock(side_effect=RuntimeError("audit log write failed")),
)
def test_add_note_tag_rolls_back_when_audit_log_fails(db):
    agent, organisme, recrutement, candidature = (
        create_recrutement_and_candidature_for_agent()
    )
    note = NoteDjangoFactory(candidature=candidature, publie_par=agent)
    tag = TagDjangoFactory(organisme=organisme, category=TagCategory.NOTE)

    with pytest.raises(RuntimeError):
        add_note_tag(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.id,
            note_id=note.id,
            tag_id=tag.id,
            utilisateur=agent.utilisateur,
        )

    assert not NoteTagModel.objects.filter(note=note, tag=tag).exists()


@patch.object(
    AuditLogModel,
    "save",
    new=Mock(side_effect=RuntimeError("audit log write failed")),
)
def test_remove_note_tag_rolls_back_when_audit_log_fails(db):
    agent, organisme, recrutement, candidature = (
        create_recrutement_and_candidature_for_agent()
    )
    pose = NoteTagDjangoFactory(note__candidature=candidature, note__publie_par=agent)

    with pytest.raises(RuntimeError):
        remove_note_tag(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.id,
            note_id=pose.note_id,
            tag_id=pose.tag_id,
            utilisateur=agent.utilisateur,
        )

    assert NoteTagModel.objects.filter(pk=pose.pk).exists()


@patch.object(
    AuditLogModel,
    "save",
    new=Mock(side_effect=RuntimeError("audit log write failed")),
)
def test_add_candidature_tag_rolls_back_when_audit_log_fails(db):
    agent, organisme, recrutement, candidature = (
        create_recrutement_and_candidature_for_agent()
    )
    tag = TagDjangoFactory(organisme=organisme, category=TagCategory.CANDIDATURE)

    with pytest.raises(RuntimeError):
        add_candidature_tag(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.id,
            tag_id=tag.id,
            utilisateur=agent.utilisateur,
        )

    assert not CandidatureTagModel.objects.filter(
        candidature=candidature, tag=tag
    ).exists()


@patch.object(
    AuditLogModel,
    "save",
    new=Mock(side_effect=RuntimeError("audit log write failed")),
)
def test_remove_candidature_tag_rolls_back_when_audit_log_fails(db):
    agent, organisme, recrutement, candidature = (
        create_recrutement_and_candidature_for_agent()
    )
    pose = CandidatureTagDjangoFactory(
        candidature=candidature,
        tag=TagDjangoFactory(organisme=organisme, category=TagCategory.CANDIDATURE),
    )

    with pytest.raises(RuntimeError):
        remove_candidature_tag(
            organisme_id=organisme.id,
            recrutement_id=recrutement.pk,
            candidature_id=candidature.id,
            tag_id=pose.tag_id,
            utilisateur=agent.utilisateur,
        )

    assert CandidatureTagModel.objects.filter(pk=pose.pk).exists()


# transactional_db : le fixture `db` ouvre une transaction autour du test, qui
# masquerait un select_for_update appelé hors de transaction.atomic()
def test_remove_note_tag_runs_in_its_own_transaction(transactional_db):
    agent, organisme, recrutement, candidature = (
        create_recrutement_and_candidature_for_agent()
    )
    pose = NoteTagDjangoFactory(note__candidature=candidature, note__publie_par=agent)

    remove_note_tag(
        organisme_id=organisme.id,
        recrutement_id=recrutement.pk,
        candidature_id=candidature.id,
        note_id=pose.note_id,
        tag_id=pose.tag_id,
        utilisateur=agent.utilisateur,
    )

    assert not NoteTagModel.objects.filter(pk=pose.pk).exists()


def _concurrent_pose_from_a_second_connection(note_id, tag_id):
    connexion = connections.create_connection("default")
    try:
        connexion.set_autocommit(True)
        with connexion.cursor() as cursor:
            cursor.execute("SET lock_timeout = '500ms'")
            cursor.execute(
                "INSERT INTO note_tag (id, note_id, tag_id, created_at, updated_at)"
                " VALUES (%s, %s, %s, now(), now())",
                [str(uuid4()), str(note_id), str(tag_id)],
            )
        return "posée"
    except OperationalError as error:
        assert getattr(error.__cause__, "sqlstate", None) == "55P03"  # lock_timeout
        return "bloquée par le verrou"
    finally:
        connexion.close()


# Course du ticket #2170 : une pose commitée pendant la suppression de l'étiquette.
def test_delete_tag_locks_the_tag_against_a_concurrent_pose(transactional_db):
    agent, organisme = create_organisme_with_agent(role=AgentOrganismeRole.SUPERVISEUR)
    tag = TagDjangoFactory(organisme=organisme, category=TagCategory.NOTE)
    NoteTagDjangoFactory(tag=tag)
    note_concurrente = NoteDjangoFactory()
    resultat = {}

    original = DeleteQuery.delete_batch

    def delete_batch_avec_pose_concurrente(self, pk_list, using):
        if self.model is TagModel:
            resultat["pose"] = _concurrent_pose_from_a_second_connection(
                note_concurrente.pk, tag.pk
            )
        return original(self, pk_list, using)

    with patch.object(DeleteQuery, "delete_batch", delete_batch_avec_pose_concurrente):
        delete_tag(
            organisme_id=organisme.id, tag_id=tag.id, utilisateur=agent.utilisateur
        )

    assert resultat == {"pose": "bloquée par le verrou"}
    assert not TagModel.objects.filter(pk=tag.pk).exists()
    assert not NoteTagModel.objects.exists()
