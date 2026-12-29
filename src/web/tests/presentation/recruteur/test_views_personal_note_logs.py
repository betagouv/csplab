from datetime import UTC, datetime
from uuid import uuid4

import pytest
from django.urls import reverse
from rest_framework import status

from domain.recruteur.value_objects.roles import AgentOrganismeRole
from infrastructure.django_apps.commons.enums import AuditAction, ObjectType
from infrastructure.django_apps.tag.models import TagCategory
from infrastructure.factories.candidate.candidature_django_factory import (
    create_recrutement_and_candidature_for_agent,
)
from infrastructure.factories.commons.audit_log_django_factory import (
    AuditLogDjangoFactory,
)
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeAgentDjangoFactory,
)
from infrastructure.factories.recruteur.note_django_factory import NoteDjangoFactory
from infrastructure.factories.recruteur.recrutement_django_factory import (
    RecrutementAgentDjangoFactory,
)
from infrastructure.factories.tag.tag_django_factory import (
    NoteTagDjangoFactory,
    TagDjangoFactory,
)

READERS = ["author", "contributeur", "superviseur"]
LIMITED_PAGE_SIZE = 2
TEAM_LOGS_COUNT = 3


class Team:
    def __init__(self):
        superviseur, self.organisme, self.recrutement, self.candidature = (
            create_recrutement_and_candidature_for_agent(
                role=AgentOrganismeRole.SUPERVISEUR
            )
        )
        self.author = self._contributeur()
        self.users = {
            "author": self.author.utilisateur,
            "contributeur": self._contributeur().utilisateur,
            "superviseur": superviseur.utilisateur,
        }
        self.recrutement_kwargs = {
            "organisme_uuid": self.organisme.id,
            "recrutement_uuid": self.recrutement.pk,
        }
        self.candidature_kwargs = {
            **self.recrutement_kwargs,
            "candidature_uuid": self.candidature.id,
        }

    def _contributeur(self):
        agent = OrganismeAgentDjangoFactory(organisme=self.organisme).agent
        RecrutementAgentDjangoFactory(recrutement=self.recrutement, agent=agent)
        return agent

    def note(self, **kwargs):
        return NoteDjangoFactory(
            candidature=self.candidature, publie_par=self.author, **kwargs
        )

    def log(self, action, details):
        return AuditLogDjangoFactory(
            object_type=ObjectType.CANDIDATURE,
            object_id=self.candidature.id,
            action=action,
            details=details,
        )


@pytest.fixture
def team(db):
    return Team()


def _candidature_logs(client, team, reader, **params):
    client.force_login(team.users[reader])
    return _body(
        client.get(
            reverse(
                "recruteur:organisme_recrutement_candidature_logs",
                kwargs=team.candidature_kwargs,
            ),
            params,
        )
    )


def _recrutement_logs(client, team, reader, **params):
    client.force_login(team.users[reader])
    return _body(
        client.get(
            reverse(
                "recruteur:organisme_recrutement_logs", kwargs=team.recrutement_kwargs
            ),
            params,
        )
    )


def _body(response):
    assert response.status_code == status.HTTP_200_OK
    return response.json()


def _event_names(body):
    assert body["count"] == len(body["results"])
    return [log["event_name"] for log in body["results"]]


def _note_details(note, **details):
    return {"type": "note", "id": str(note.id), **details}


def _tag_details(note, **details):
    return {
        "type": "tag",
        "id": str(uuid4()),
        "name": "Expert",
        "related_type": "note",
        "related_id": str(note.id),
        **details,
    }


def _attach_tag(client, team, note):
    tag = TagDjangoFactory(organisme=team.organisme, category=TagCategory.NOTE)
    client.force_login(team.users["author"])
    response = client.post(
        reverse(
            "recruteur:candidature_note_tags",
            kwargs={**team.candidature_kwargs, "note_uuid": note.id},
        ),
        data={"tag_uuid": str(tag.id)},
        format="json",
    )
    assert response.status_code == status.HTTP_201_CREATED
    return AuditAction.NOTE_TAG_ATTACHED


def _remove_tag(client, team, note):
    tag = NoteTagDjangoFactory(note=note).tag
    client.force_login(team.users["author"])
    response = client.delete(
        reverse(
            "recruteur:candidature_note_tag",
            kwargs={
                **team.candidature_kwargs,
                "note_uuid": note.id,
                "tag_uuid": tag.id,
            },
        )
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT
    return AuditAction.NOTE_TAG_DETACHED


def _delete_tag_as_superviseur(client, team, note):
    tag = NoteTagDjangoFactory(note=note).tag
    client.force_login(team.users["superviseur"])
    response = client.delete(
        reverse(
            "recruteur:organisme_parametres_tag",
            kwargs={"organisme_uuid": team.organisme.id, "tag_uuid": tag.id},
        )
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT
    return AuditAction.NOTE_TAG_DETACHED


def _note_access(body):
    assert body["count"] == len(body["results"])
    return [log["is_note_accessible"] for log in body["results"]]


NOTE_LOGS = pytest.mark.parametrize(
    ("action", "details"),
    [
        (AuditAction.NOTE_ADDED, _note_details),
        (AuditAction.NOTE_TAG_ATTACHED, _tag_details),
    ],
    ids=["note", "tag"],
)


TAG_CHANGES = pytest.mark.parametrize(
    "change_tag",
    [_attach_tag, _remove_tag, _delete_tag_as_superviseur],
    ids=lambda change_tag: change_tag.__name__.removeprefix("_"),
)


class TestPersonalNoteLogs:
    @TAG_CHANGES
    @pytest.mark.parametrize("reader", READERS)
    def test_only_the_author_reads_the_tag_logs_of_a_personal_note(
        self, api_client, team, reader, change_tag
    ):
        action = change_tag(api_client, team, team.note(est_privee=True))

        candidature_logs = _candidature_logs(api_client, team, reader)
        recrutement_logs = _recrutement_logs(api_client, team, reader)

        assert _event_names(candidature_logs) == (
            [action] if reader == "author" else []
        )
        assert _event_names(recrutement_logs) == []

    @TAG_CHANGES
    def test_every_member_reads_the_tag_logs_of_a_team_note(
        self, api_client, team, change_tag
    ):
        action = change_tag(api_client, team, team.note())

        assert _event_names(_candidature_logs(api_client, team, "contributeur")) == [
            action
        ]
        assert _event_names(_recrutement_logs(api_client, team, "contributeur")) == [
            action
        ]

    @pytest.mark.parametrize(
        "action",
        [AuditAction.NOTE_UNSHARED, AuditAction.NOTE_DELETED],
    )
    def test_the_logs_of_a_personal_note_stay_in_the_candidature_only(
        self, api_client, team, action
    ):
        note = team.note(est_privee=True)
        team.log(action, _note_details(note, is_private=True))

        assert _event_names(_candidature_logs(api_client, team, "contributeur")) == [
            action
        ]
        assert _event_names(_recrutement_logs(api_client, team, "author")) == []

    @pytest.mark.parametrize(
        ("was_private", "est_privee"), [(True, False), (False, True)]
    )
    def test_the_visibility_at_the_time_of_the_action_prevails(
        self, api_client, team, was_private, est_privee
    ):
        note = team.note(est_privee=est_privee)
        team.log(
            AuditAction.NOTE_TAG_ATTACHED, _tag_details(note, is_private=was_private)
        )
        expected = [] if was_private else [AuditAction.NOTE_TAG_ATTACHED]

        assert (
            _event_names(_candidature_logs(api_client, team, "contributeur"))
            == expected
        )
        assert (
            _event_names(_recrutement_logs(api_client, team, "contributeur"))
            == expected
        )

    @pytest.mark.parametrize("supprimee_le", [None, datetime(2026, 12, 1, tzinfo=UTC)])
    @pytest.mark.parametrize("est_privee", [True, False])
    def test_a_log_without_visibility_follows_the_note(
        self, api_client, team, est_privee, supprimee_le
    ):
        note = team.note(est_privee=est_privee, supprimee_le=supprimee_le)
        team.log(AuditAction.NOTE_TAG_ATTACHED, _tag_details(note))
        team.log(AuditAction.NOTE_ADDED, _note_details(note))
        both = {AuditAction.NOTE_ADDED, AuditAction.NOTE_TAG_ATTACHED}

        author_logs = _candidature_logs(api_client, team, "author")
        member_logs = _candidature_logs(api_client, team, "contributeur")
        recrutement_logs = _recrutement_logs(api_client, team, "contributeur")

        assert set(_event_names(author_logs)) == both
        assert set(_event_names(member_logs)) == (
            {AuditAction.NOTE_ADDED} if est_privee else both
        )
        assert set(_event_names(recrutement_logs)) == (set() if est_privee else both)

    @pytest.mark.parametrize("read_logs", [_candidature_logs, _recrutement_logs])
    def test_count_and_pages_ignore_the_hidden_logs(self, api_client, team, read_logs):
        team_note, personal_note = team.note(), team.note(est_privee=True)
        for _ in range(TEAM_LOGS_COUNT):
            team.log(
                AuditAction.NOTE_TAG_ATTACHED, _tag_details(team_note, is_private=False)
            )
            team.log(
                AuditAction.NOTE_TAG_ATTACHED,
                _tag_details(personal_note, is_private=True),
            )

        first, second = (
            read_logs(
                api_client, team, "contributeur", limit=LIMITED_PAGE_SIZE, page=page
            )
            for page in (1, 2)
        )

        assert first["count"] == TEAM_LOGS_COUNT
        assert len(first["results"]) == LIMITED_PAGE_SIZE
        assert len(second["results"]) == TEAM_LOGS_COUNT - LIMITED_PAGE_SIZE
        assert second["next"] is None


class TestNoteAccessInLogs:
    @NOTE_LOGS
    @pytest.mark.parametrize("reader", READERS)
    @pytest.mark.parametrize("read_logs", [_candidature_logs, _recrutement_logs])
    def test_every_member_opens_an_active_team_note(
        self, api_client, team, action, details, reader, read_logs
    ):
        team.log(action, details(team.note()))

        assert _note_access(read_logs(api_client, team, reader)) == [True]

    @NOTE_LOGS
    def test_the_author_opens_an_active_personal_note(
        self, api_client, team, action, details
    ):
        team.log(action, details(team.note(est_privee=True)))

        assert _note_access(_candidature_logs(api_client, team, "author")) == [True]

    def test_another_member_cannot_open_a_personal_note(self, api_client, team):
        team.log(AuditAction.NOTE_ADDED, _note_details(team.note(est_privee=True)))

        assert _note_access(_candidature_logs(api_client, team, "contributeur")) == [
            False
        ]

    @NOTE_LOGS
    @pytest.mark.parametrize("est_privee", [False, True])
    def test_a_deleted_note_cannot_be_opened(
        self, api_client, team, action, details, est_privee
    ):
        note = team.note(est_privee=est_privee)
        team.log(action, details(note))
        note.supprimee_le = datetime(2026, 12, 1, tzinfo=UTC)
        note.save(update_fields=["supprimee_le"])

        assert _note_access(_candidature_logs(api_client, team, "author")) == [False]

    def test_the_current_visibility_of_the_note_prevails(self, api_client, team):
        team.log(AuditAction.NOTE_ADDED, _note_details(team.note(), is_private=True))

        assert _note_access(_candidature_logs(api_client, team, "contributeur")) == [
            True
        ]

    @pytest.mark.parametrize(
        ("action", "details_type", "related_type"),
        [
            (AuditAction.CANDIDATURE_ETAPE_CHANGED, "etape", None),
            (AuditAction.MESSAGE_CREATED, "message", "conversation"),
            (AuditAction.DOCUMENT_ADDED, "document", "message"),
        ],
        ids=["etape", "message", "document"],
    )
    def test_a_log_without_note_cannot_open_one(
        self, api_client, team, action, details_type, related_type
    ):
        note_id = str(team.note().id)
        details = {"type": details_type, "id": note_id}
        if related_type:
            details |= {"related_type": related_type, "related_id": note_id}
        team.log(action, details)

        assert _note_access(_candidature_logs(api_client, team, "author")) == [False]
