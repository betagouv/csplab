from datetime import UTC, datetime, timedelta
from importlib import import_module

from django.apps import apps
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.utils import timezone

from infrastructure.django_apps.commons.enums import (
    ActorType,
    AuditAction,
    ObjectType,
)
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.messagerie.models import MessageModel
from infrastructure.django_apps.recruteur.models.note import NoteModel
from infrastructure.django_apps.recruteur.models.recrutement import (
    RecrutementAgentModel,
)
from infrastructure.django_apps.tag.models import RecrutementAgentTagModel
from infrastructure.factories.commons.audit_log_django_factory import (
    AuditLogDjangoFactory,
)
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeAgentDjangoFactory,
)
from infrastructure.factories.messagerie.conversation_django_factory import (
    MessageDjangoFactory,
)
from infrastructure.factories.recruteur.note_django_factory import NoteDjangoFactory
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementAgentDjangoFactory,
    RecrutementDjangoFactory,
)
from infrastructure.factories.tag.tag_django_factory import (
    RecrutementAgentTagDjangoFactory,
)

BEFORE = ("recruteur", "0015_unaccent_extension")
AFTER = ("recruteur", "0016_remove_revoked_agents_from_teams")
REVOKED_AT = datetime(2026, 9, 1, tzinfo=UTC)

# TODO! Migration tests to remove after deployment and migrations are OK


def _run():
    migration = import_module(
        f"infrastructure.django_apps.recruteur.migrations.{AFTER[1]}"
    )
    migration.remove_revoked_agents_from_teams(apps, None)


def _migrate(targets=None):
    executor = MigrationExecutor(connection)
    executor.migrate(targets or executor.loader.graph.leaf_nodes())


def _link(**kwargs):
    return OrganismeAgentDjangoFactory(**{"date_revocation": REVOKED_AT, **kwargs})


def _member(link, created_at=REVOKED_AT - timedelta(days=30), **kwargs):
    member = RecrutementAgentDjangoFactory(
        **{
            "recrutement__organisme": link.organisme,
            "agent": link.agent,
            **kwargs,
        }
    )
    RecrutementAgentModel.objects.filter(pk=member.pk).update(created_at=created_at)
    return member


def _rows(model):
    return list(model.objects.order_by("pk").values())


def _removals():
    return set(
        AuditLogModel.objects.values_list(
            "object_type",
            "object_id",
            "action",
            "actor_type",
            "actor_id",
            "occurred_at",
            "details__type",
            "details__id",
            "details__cause",
        )
    )


def _removal(member, occurred_at=REVOKED_AT):
    return (
        ObjectType.RECRUTEMENT,
        member.recrutement_id,
        AuditAction.RECRUTEMENT_AGENT_REVOKED,
        ActorType.SYSTEM,
        None,
        occurred_at,
        "agent",
        str(member.agent_id),
        "revocation",
    )


def _assert_nothing_changes():
    members = _rows(RecrutementAgentModel)

    _run()

    assert _rows(RecrutementAgentModel) == members
    assert not AuditLogModel.objects.exists()


def test_removes_a_revoked_agent_from_every_team_of_the_organisme(db):
    link = _link()
    members = [_member(link), _member(link)]

    _run()

    for member in members:
        member.refresh_from_db()
        assert member.date_revocation == REVOKED_AT
        assert member.updated_at > REVOKED_AT
    assert AuditLogModel.objects.count() == len(members)
    assert _removals() == {_removal(member) for member in members}


def test_keeps_an_agent_reinstated_in_the_organisme(db):
    _member(_link(date_revocation=None))

    _assert_nothing_changes()


def test_keeps_the_teams_of_another_organisme(db):
    link = _link()
    removed = _member(link)
    kept = _member(_link(agent=link.agent, date_revocation=None))

    _run()

    removed.refresh_from_db()
    kept.refresh_from_db()
    assert (removed.date_revocation, kept.date_revocation) == (REVOKED_AT, None)
    assert _removals() == {_removal(removed)}


def test_keeps_the_date_of_a_member_already_removed_from_the_team(db):
    _member(_link(), date_revocation=REVOKED_AT - timedelta(days=1))

    _assert_nothing_changes()


def test_keeps_a_member_without_a_link_to_the_organisme(db):
    RecrutementAgentDjangoFactory()

    _assert_nothing_changes()


def test_dates_each_member_added_after_the_revocation_at_its_own_removal(db):
    recrutement = RecrutementDjangoFactory()
    members = [
        _member(
            _link(organisme=recrutement.organisme),
            recrutement=recrutement,
            created_at=REVOKED_AT + timedelta(days=1),
        )
        for _ in range(2)
    ]
    started_at = timezone.now()

    _run()

    for member in members:
        member.refresh_from_db()
        assert started_at < member.date_revocation < timezone.now()
    assert members[0].date_revocation != members[1].date_revocation
    assert _removals() == {
        _removal(member, occurred_at=member.date_revocation) for member in members
    }


def test_a_second_run_changes_nothing(db):
    _member(_link())
    _run()
    members, logs = _rows(RecrutementAgentModel), _rows(AuditLogModel)

    _run()

    assert _rows(RecrutementAgentModel) == members
    assert _rows(AuditLogModel) == logs


def test_keeps_the_messages_notes_and_past_logs_of_the_agent(db):
    link = _link()
    _member(link)
    NoteDjangoFactory(publie_par=link.agent)
    MessageDjangoFactory(auteur=link.agent.utilisateur)
    past_log = AuditLogDjangoFactory(actor_id=link.agent_id)
    notes, messages, logs = map(_rows, (NoteModel, MessageModel, AuditLogModel))

    _run()

    assert _rows(NoteModel) == notes
    assert _rows(MessageModel) == messages
    assert list(AuditLogModel.objects.filter(pk=past_log.pk).values()) == logs


def test_deletes_the_tag_of_a_removed_member_without_a_log(db):
    member = _member(_link())
    RecrutementAgentTagDjangoFactory(recrutement_agent=member)
    kept_tag = RecrutementAgentTagDjangoFactory()

    _run()

    assert list(RecrutementAgentTagModel.objects.all()) == [kept_tag]
    assert _removals() == {_removal(member)}


def test_runs_as_a_migration(transactional_db):
    try:
        _migrate([BEFORE])
        member = _member(_link())
        RecrutementAgentTagDjangoFactory(recrutement_agent=member)

        _migrate([AFTER])

        member.refresh_from_db()
        assert member.date_revocation == REVOKED_AT
        assert not RecrutementAgentTagModel.objects.exists()
        assert _removals() == {_removal(member)}
    finally:
        _migrate()
