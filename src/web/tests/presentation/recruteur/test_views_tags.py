from datetime import UTC, datetime
from uuid import uuid4

import pytest
from django.urls import reverse
from rest_framework import status

from domain.recruteur.value_objects.roles import AgentOrganismeRole
from infrastructure.django_apps.commons.enums import AuditAction, ObjectType
from infrastructure.django_apps.commons.models import AuditLogModel
from infrastructure.django_apps.recruteur.models.organisme import OrganismeAgentModel
from infrastructure.django_apps.tag.models import (
    CandidatureTagModel,
    TagCategory,
    TagModel,
)
from infrastructure.factories.candidate.candidature_django_factory import (
    create_recrutement_with_candidature,
)
from infrastructure.factories.identite.organisme_django_factory import (
    create_organisme_with_agent,
)
from infrastructure.factories.identite.utilisateur_django_factory import (
    UtilisateurDjangoFactory,
)
from infrastructure.factories.tag.tag_django_factory import (
    CandidatureTagDjangoFactory,
    NoteTagDjangoFactory,
    RecrutementAgentTagDjangoFactory,
    TagDjangoFactory,
)

NOT_FOUND = {"code": "not_found", "message": "Ressource introuvable."}


def _tags_url(organisme_id) -> str:
    return reverse(
        "recruteur:organisme_parametres_tags",
        kwargs={"organisme_uuid": str(organisme_id)},
    )


def _tag_url(organisme_id, tag_id) -> str:
    return reverse(
        "recruteur:organisme_parametres_tag",
        kwargs={"organisme_uuid": str(organisme_id), "tag_uuid": str(tag_id)},
    )


def _logs(organisme_id, tag_id):
    return list(
        AuditLogModel.objects.filter(
            object_type=ObjectType.ORGANISME,
            object_id=organisme_id,
            details__id=str(tag_id),
        )
    )


@pytest.fixture(name="superviseur_organisme")
def superviseur_organisme_fixture(test_user):
    _, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.SUPERVISEUR, utilisateur=test_user
    )
    return organisme


@pytest.fixture(name="agent_organisme")
def agent_organisme_fixture(test_user):
    _, organisme = create_organisme_with_agent(
        role=AgentOrganismeRole.AGENT, utilisateur=test_user
    )
    return organisme


@pytest.fixture(name="staff_client")
def staff_client_fixture(api_client):
    api_client.force_login(UtilisateurDjangoFactory(is_staff=True))
    return api_client


NOMBRE_REQUETES_ATTENDU = (
    2  # authentification
    + 1  # organisme
    + 1  # agent's role
    + 2  # pagination : count + page
)


class TestListTags:
    def test_anonymous_access_is_unauthorized(self, api_client):
        response = api_client.get(_tags_url(uuid4()))

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_agent_of_another_organisme_is_not_found(
        self, authenticated_client, agent_organisme
    ):
        _, other_organisme = create_organisme_with_agent()

        response = authenticated_client.get(_tags_url(other_organisme.id))

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND

    def test_revoked_agent_is_not_found(
        self, authenticated_client, test_user, agent_organisme
    ):
        OrganismeAgentModel.objects.filter(
            organisme_id=agent_organisme.id, agent__utilisateur=test_user
        ).update(date_revocation=datetime.now(UTC))

        response = authenticated_client.get(_tags_url(agent_organisme.id))

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.json() == NOT_FOUND

    def test_unknown_organisme_is_not_found(self, authenticated_client):
        response = authenticated_client.get(_tags_url(uuid4()))

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_deleted_organisme_is_not_found(
        self, authenticated_client, superviseur_organisme
    ):
        TagDjangoFactory(organisme=superviseur_organisme)
        superviseur_organisme.supprime_le = datetime.now(UTC)
        superviseur_organisme.save(update_fields=["supprime_le"])

        response = authenticated_client.get(_tags_url(superviseur_organisme.id))

        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.parametrize(
        "role", [AgentOrganismeRole.SUPERVISEUR, AgentOrganismeRole.AGENT]
    )
    def test_member_gets_organisme_tags_sorted_by_name_ignoring_case(
        self, authenticated_client, test_user, role
    ):
        _, organisme = create_organisme_with_agent(role=role, utilisateur=test_user)
        expert_note = TagDjangoFactory(
            organisme=organisme, name="expert", category=TagCategory.NOTE
        )
        expert_candidature = TagDjangoFactory(
            organisme=organisme, name="Expert", category=TagCategory.CANDIDATURE
        )
        bon_profil = TagDjangoFactory(
            organisme=organisme, name="Bon profil", category=TagCategory.NOTE
        )
        a_rappeler = TagDjangoFactory(
            organisme=organisme, name="À rappeler", category=TagCategory.CANDIDATURE
        )
        TagDjangoFactory(name="Autre organisme")

        response = authenticated_client.get(_tags_url(organisme.id))

        assert response.status_code == status.HTTP_200_OK
        assert [tag["uuid"] for tag in response.json()["results"]] == [
            str(a_rappeler.id),
            str(bon_profil.id),
            str(expert_candidature.id),
            str(expert_note.id),
        ]

    def test_staff_gets_organisme_tags(self, staff_client):
        _, organisme = create_organisme_with_agent()
        tag = TagDjangoFactory(organisme=organisme)

        response = staff_client.get(_tags_url(organisme.id))

        assert response.status_code == status.HTTP_200_OK
        assert [t["uuid"] for t in response.json()["results"]] == [str(tag.id)]

    def test_returns_tag_fields(self, authenticated_client, agent_organisme):
        tag = TagDjangoFactory(
            organisme=agent_organisme,
            name="Expert",
            category=TagCategory.RECRUTEMENT_AGENT,
            color="violet",
        )

        response = authenticated_client.get(_tags_url(agent_organisme.id))

        assert response.json()["results"] == [
            {
                "uuid": str(tag.id),
                "name": "Expert",
                "category": "recrutement_agent",
                "color": "violet",
                "usage_count": 0,
            }
        ]

    @pytest.mark.parametrize(
        ("link_factory", "chemin_organisme"),
        [
            (CandidatureTagDjangoFactory, None),
            (
                RecrutementAgentTagDjangoFactory,
                "recrutement_agent__recrutement__organisme",
            ),
        ],
        ids=["candidature", "recrutement_agent"],
    )
    def test_counts_tag_usages(
        self, authenticated_client, agent_organisme, link_factory, chemin_organisme
    ):
        rattachement = {chemin_organisme: agent_organisme} if chemin_organisme else {}
        tag = link_factory(tag__organisme=agent_organisme, **rattachement).tag
        link_factory(tag=tag, **rattachement)

        response = authenticated_client.get(_tags_url(agent_organisme.id))

        assert [t["usage_count"] for t in response.json()["results"]] == [2]

    def test_counts_note_tag_usages(self, authenticated_client, agent_organisme):
        _, candidature = create_recrutement_with_candidature(agent_organisme)
        tag = TagDjangoFactory(organisme=agent_organisme, category=TagCategory.NOTE)
        NoteTagDjangoFactory.create_batch(2, tag=tag, note__candidature=candidature)

        response = authenticated_client.get(_tags_url(agent_organisme.id))

        assert [t["usage_count"] for t in response.json()["results"]] == [2]

    def test_does_not_count_deleted_notes(self, authenticated_client, agent_organisme):
        _, candidature = create_recrutement_with_candidature(agent_organisme)
        tag = TagDjangoFactory(organisme=agent_organisme, category=TagCategory.NOTE)
        NoteTagDjangoFactory(tag=tag, note__candidature=candidature)
        NoteTagDjangoFactory(
            tag=tag,
            note__candidature=candidature,
            note__supprimee_le=datetime.now(UTC),
        )

        response = authenticated_client.get(_tags_url(agent_organisme.id))

        assert [t["usage_count"] for t in response.json()["results"]] == [1]

    def test_does_not_count_revoked_recrutement_agents(
        self, authenticated_client, agent_organisme
    ):
        tag = TagDjangoFactory(
            organisme=agent_organisme, category=TagCategory.RECRUTEMENT_AGENT
        )
        RecrutementAgentTagDjangoFactory(
            tag=tag, recrutement_agent__recrutement__organisme=agent_organisme
        )
        RecrutementAgentTagDjangoFactory(
            tag=tag,
            recrutement_agent__recrutement__organisme=agent_organisme,
            recrutement_agent__date_revocation=datetime.now(UTC),
        )

        response = authenticated_client.get(_tags_url(agent_organisme.id))

        assert [t["usage_count"] for t in response.json()["results"]] == [1]

    def test_query_count_does_not_grow_with_tags(
        self, authenticated_client, agent_organisme, django_assert_num_queries
    ):
        for _ in range(4):
            CandidatureTagDjangoFactory(tag__organisme=agent_organisme)

        with django_assert_num_queries(NOMBRE_REQUETES_ATTENDU):
            response = authenticated_client.get(_tags_url(agent_organisme.id))

        assert response.status_code == status.HTTP_200_OK

    def test_filters_by_category(self, authenticated_client, agent_organisme):
        _, candidature = create_recrutement_with_candidature(agent_organisme)
        note_tag = NoteTagDjangoFactory(note__candidature=candidature).tag
        TagDjangoFactory(organisme=agent_organisme, category=TagCategory.CANDIDATURE)
        TagDjangoFactory(category=TagCategory.NOTE)

        response = authenticated_client.get(
            _tags_url(agent_organisme.id), {"category": "note"}
        )

        assert response.status_code == status.HTTP_200_OK
        assert [(t["uuid"], t["usage_count"]) for t in response.json()["results"]] == [
            (str(note_tag.id), 1)
        ]

    def test_unknown_category_is_a_bad_request(
        self, authenticated_client, agent_organisme
    ):
        response = authenticated_client.get(
            _tags_url(agent_organisme.id), {"category": "offre"}
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST


class TestCreateTag:
    def test_anonymous_access_is_unauthorized(self, api_client):
        response = api_client.post(
            _tags_url(uuid4()),
            data={"name": "Expert", "category": "candidature"},
            format="json",
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_superviseur_creates_tag(self, authenticated_client, superviseur_organisme):
        response = authenticated_client.post(
            _tags_url(superviseur_organisme.id),
            data={"name": "Expert", "category": "note", "color": "rose"},
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        tag = TagModel.objects.get()
        assert response.json() == {
            "uuid": str(tag.id),
            "name": "Expert",
            "category": "note",
            "color": "rose",
            "usage_count": 0,
        }
        assert tag.organisme_id == superviseur_organisme.id
        (log,) = _logs(tag.organisme_id, tag.id)
        assert log.action == "TagCree"
        assert log.details == {
            "type": "tag",
            "id": str(tag.id),
            "name": "Expert",
            "category": "note",
        }

    def test_color_defaults_to_bleu(self, authenticated_client, superviseur_organisme):
        response = authenticated_client.post(
            _tags_url(superviseur_organisme.id),
            data={"name": "Expert", "category": "candidature"},
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert response.json()["color"] == "bleu"

    def test_agent_is_forbidden(self, authenticated_client, agent_organisme):
        response = authenticated_client.post(
            _tags_url(agent_organisme.id),
            data={"name": "Expert", "category": "candidature"},
            format="json",
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert not TagModel.objects.exists()
        assert not AuditLogModel.objects.exists()

    def test_name_taken_in_category_ignoring_case_is_a_conflict(
        self, authenticated_client, superviseur_organisme
    ):
        existing = TagDjangoFactory(
            organisme=superviseur_organisme,
            name="Expert",
            category=TagCategory.CANDIDATURE,
        )

        response = authenticated_client.post(
            _tags_url(superviseur_organisme.id),
            data={"name": "EXPERT", "category": "candidature"},
            format="json",
        )

        assert response.status_code == status.HTTP_409_CONFLICT
        assert response.json()["code"] == "tag_already_exists"
        assert list(TagModel.objects.all()) == [existing]
        assert not AuditLogModel.objects.exists()

    def test_name_taken_in_another_category_is_accepted(
        self, authenticated_client, superviseur_organisme
    ):
        TagDjangoFactory(
            organisme=superviseur_organisme,
            name="Expert",
            category=TagCategory.CANDIDATURE,
        )

        response = authenticated_client.post(
            _tags_url(superviseur_organisme.id),
            data={"name": "Expert", "category": "note"},
            format="json",
        )

        assert response.status_code == status.HTTP_201_CREATED

    @pytest.mark.parametrize(
        "data",
        [
            {"category": "candidature"},
            {"name": "Expert"},
            {"name": "Expert", "category": "offre"},
            {"name": "Expert", "category": "candidature", "color": "#000091"},
        ],
        ids=["sans_nom", "sans_categorie", "categorie_inconnue", "couleur_hexa"],
    )
    def test_invalid_payload_is_a_bad_request(
        self, authenticated_client, superviseur_organisme, data
    ):
        response = authenticated_client.post(
            _tags_url(superviseur_organisme.id), data=data, format="json"
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert not TagModel.objects.exists()


class TestUpdateTag:
    def test_anonymous_access_is_unauthorized(self, api_client):
        response = api_client.put(
            _tag_url(uuid4(), uuid4()),
            data={"name": "Expert", "color": "bleu"},
            format="json",
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_superviseur_updates_name_and_color(
        self, authenticated_client, superviseur_organisme
    ):
        tag = TagDjangoFactory(
            organisme=superviseur_organisme,
            name="Expert",
            category=TagCategory.NOTE,
            color="bleu",
        )

        response = authenticated_client.put(
            _tag_url(superviseur_organisme.id, tag.id),
            data={"name": "Profil expert", "color": "rose"},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == {
            "uuid": str(tag.id),
            "name": "Profil expert",
            "category": "note",
            "color": "rose",
            "usage_count": 0,
        }
        tag.refresh_from_db()
        assert (tag.name, tag.category, tag.color) == ("Profil expert", "note", "rose")
        (log,) = _logs(tag.organisme_id, tag.id)
        assert log.action == "TagModifie"
        assert log.details == {
            "type": "tag",
            "id": str(tag.id),
            "name": "Profil expert",
            "color": "rose",
            "old_name": "Expert",
            "old_color": "bleu",
        }

    @pytest.mark.parametrize(
        ("data", "details_attendus"),
        [
            ({"name": "Expert", "color": "bleu"}, {"name": "Expert", "color": "bleu"}),
            (
                {"name": "Expert", "color": "rose"},
                {"name": "Expert", "color": "rose", "old_color": "bleu"},
            ),
            (
                {"name": "Profil expert", "color": "bleu"},
                {"name": "Profil expert", "color": "bleu", "old_name": "Expert"},
            ),
        ],
        ids=["inchangee", "couleur_seule", "nom_seul"],
    )
    def test_logs_only_changed_values(
        self, authenticated_client, superviseur_organisme, data, details_attendus
    ):
        tag = TagDjangoFactory(
            organisme=superviseur_organisme,
            name="Expert",
            category=TagCategory.NOTE,
            color="bleu",
        )

        response = authenticated_client.put(
            _tag_url(superviseur_organisme.id, tag.id), data=data, format="json"
        )

        assert response.status_code == status.HTTP_200_OK
        (log,) = _logs(tag.organisme_id, tag.id)
        assert log.details == {"type": "tag", "id": str(tag.id), **details_attendus}

    def test_name_taken_in_category_ignoring_case_is_a_conflict(
        self, authenticated_client, superviseur_organisme
    ):
        TagDjangoFactory(
            organisme=superviseur_organisme,
            name="Expert",
            category=TagCategory.CANDIDATURE,
        )
        tag = TagDjangoFactory(
            organisme=superviseur_organisme,
            name="Bon profil",
            category=TagCategory.CANDIDATURE,
        )

        response = authenticated_client.put(
            _tag_url(superviseur_organisme.id, tag.id),
            data={"name": "EXPERT", "color": "bleu"},
            format="json",
        )

        assert response.status_code == status.HTTP_409_CONFLICT
        assert response.json()["code"] == "tag_already_exists"
        tag.refresh_from_db()
        assert tag.name == "Bon profil"
        assert not AuditLogModel.objects.exists()

    def test_agent_is_forbidden(self, authenticated_client, agent_organisme):
        tag = TagDjangoFactory(organisme=agent_organisme, name="Expert")

        response = authenticated_client.put(
            _tag_url(agent_organisme.id, tag.id),
            data={"name": "Bon profil", "color": "bleu"},
            format="json",
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        tag.refresh_from_db()
        assert tag.name == "Expert"
        assert not AuditLogModel.objects.exists()

    def test_staff_updates_tag(self, staff_client):
        _, organisme = create_organisme_with_agent()
        tag = TagDjangoFactory(organisme=organisme, name="Expert")

        response = staff_client.put(
            _tag_url(organisme.id, tag.id),
            data={"name": "Bon profil", "color": "bleu"},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        tag.refresh_from_db()
        assert tag.name == "Bon profil"

    def test_tag_of_another_organisme_is_not_found(
        self, authenticated_client, superviseur_organisme
    ):
        other_tag = TagDjangoFactory(name="Expert")

        response = authenticated_client.put(
            _tag_url(superviseur_organisme.id, other_tag.id),
            data={"name": "Bon profil", "color": "bleu"},
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        other_tag.refresh_from_db()
        assert other_tag.name == "Expert"
        assert not AuditLogModel.objects.exists()

    def test_unknown_tag_is_not_found(
        self, authenticated_client, superviseur_organisme
    ):
        response = authenticated_client.put(
            _tag_url(superviseur_organisme.id, uuid4()),
            data={"name": "Bon profil", "color": "bleu"},
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_unknown_organisme_is_not_found(self, authenticated_client):
        response = authenticated_client.put(
            _tag_url(uuid4(), uuid4()),
            data={"name": "Bon profil", "color": "bleu"},
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_hexadecimal_color_is_a_bad_request(
        self, authenticated_client, superviseur_organisme
    ):
        tag = TagDjangoFactory(organisme=superviseur_organisme, color="bleu")

        response = authenticated_client.put(
            _tag_url(superviseur_organisme.id, tag.id),
            data={"name": "Expert", "color": "#000091"},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        tag.refresh_from_db()
        assert tag.color == "bleu"


class TestDeleteTag:
    def test_anonymous_access_is_unauthorized(self, api_client):
        response = api_client.delete(_tag_url(uuid4(), uuid4()))

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_superviseur_deletes_tag_and_its_usages(
        self, authenticated_client, superviseur_organisme
    ):
        _, first = create_recrutement_with_candidature(superviseur_organisme)
        _, second = create_recrutement_with_candidature(superviseur_organisme)
        tag = TagDjangoFactory(organisme=superviseur_organisme)
        CandidatureTagDjangoFactory(tag=tag, candidature=first)
        CandidatureTagDjangoFactory(tag=tag, candidature=second)
        other_usage = CandidatureTagDjangoFactory()

        response = authenticated_client.delete(
            _tag_url(superviseur_organisme.id, tag.id)
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not TagModel.objects.filter(pk=tag.pk).exists()
        assert not CandidatureTagModel.objects.filter(tag_id=tag.pk).exists()
        assert CandidatureTagModel.objects.filter(pk=other_usage.pk).exists()
        (log,) = _logs(tag.organisme_id, tag.id)
        assert log.action == AuditAction.TAG_DELETED
        detached = AuditLogModel.objects.filter(
            action=AuditAction.CANDIDATURE_TAG_DETACHED
        )
        assert {(log.object_type, log.object_id) for log in detached} == {
            (ObjectType.CANDIDATURE, first.pk),
            (ObjectType.CANDIDATURE, second.pk),
        }
        assert all(
            log.details
            == {
                "type": "tag",
                "id": str(tag.id),
                "name": tag.name,
                "cause": "suppression",
            }
            for log in detached
        )

    def test_logs_a_detachment_for_each_active_note_only(
        self, authenticated_client, superviseur_organisme
    ):
        _, candidature = create_recrutement_with_candidature(superviseur_organisme)
        tag = TagDjangoFactory(
            organisme=superviseur_organisme, category=TagCategory.NOTE
        )
        kept = NoteTagDjangoFactory(tag=tag, note__candidature=candidature)
        kept_private = NoteTagDjangoFactory(
            tag=tag, note__candidature=candidature, note__est_privee=True
        )
        NoteTagDjangoFactory()
        NoteTagDjangoFactory(
            tag=tag,
            note__candidature=candidature,
            note__supprimee_le=datetime.now(UTC),
        )

        response = authenticated_client.delete(
            _tag_url(superviseur_organisme.id, tag.id)
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT
        logs = AuditLogModel.objects.filter(action=AuditAction.NOTE_TAG_DETACHED)
        assert {(log.object_type, log.object_id) for log in logs} == {
            (ObjectType.CANDIDATURE, candidature.pk)
        }
        assert sorted(
            (log.details for log in logs), key=lambda d: d["related_id"]
        ) == sorted(
            (
                {
                    "type": "tag",
                    "id": str(tag.id),
                    "name": tag.name,
                    "related_type": "note",
                    "related_id": str(note_tag.note_id),
                    "cause": "suppression",
                    "is_private": is_private,
                }
                for note_tag, is_private in [(kept, False), (kept_private, True)]
            ),
            key=lambda d: d["related_id"],
        )

    def test_logs_a_detachment_for_each_active_recrutement_agent_only(
        self, authenticated_client, superviseur_organisme
    ):
        tag = TagDjangoFactory(
            organisme=superviseur_organisme, category=TagCategory.RECRUTEMENT_AGENT
        )
        kept = RecrutementAgentTagDjangoFactory(
            tag=tag, recrutement_agent__recrutement__organisme=superviseur_organisme
        )
        RecrutementAgentTagDjangoFactory()
        RecrutementAgentTagDjangoFactory(
            tag=tag,
            recrutement_agent__recrutement__organisme=superviseur_organisme,
            recrutement_agent__date_revocation=datetime.now(UTC),
        )

        response = authenticated_client.delete(
            _tag_url(superviseur_organisme.id, tag.id)
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT
        (log,) = AuditLogModel.objects.filter(
            action=AuditAction.RECRUTEMENT_AGENT_TAG_DETACHED
        )
        assert (log.object_type, log.object_id) == (
            ObjectType.RECRUTEMENT,
            kept.recrutement_agent.recrutement_id,
        )
        assert log.details == {
            "type": "tag",
            "id": str(tag.id),
            "name": tag.name,
            "related_type": "agent",
            "related_id": str(kept.recrutement_agent.agent_id),
            "cause": "suppression",
        }

    def test_unused_tag_writes_only_the_deletion(
        self, authenticated_client, superviseur_organisme
    ):
        tag = TagDjangoFactory(organisme=superviseur_organisme)

        response = authenticated_client.delete(
            _tag_url(superviseur_organisme.id, tag.id)
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert list(AuditLogModel.objects.values_list("action", flat=True)) == [
            AuditAction.TAG_DELETED
        ]

    def test_agent_is_forbidden(self, authenticated_client, agent_organisme):
        tag = TagDjangoFactory(organisme=agent_organisme)
        usage = CandidatureTagDjangoFactory(tag=tag)

        response = authenticated_client.delete(_tag_url(agent_organisme.id, tag.id))

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert TagModel.objects.filter(pk=tag.pk).exists()
        assert CandidatureTagModel.objects.filter(pk=usage.pk).exists()
        assert not AuditLogModel.objects.exists()

    def test_staff_deletes_tag(self, staff_client):
        _, organisme = create_organisme_with_agent()
        tag = TagDjangoFactory(organisme=organisme)

        response = staff_client.delete(_tag_url(organisme.id, tag.id))

        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not TagModel.objects.filter(pk=tag.pk).exists()

    def test_tag_of_another_organisme_is_not_found(
        self, authenticated_client, superviseur_organisme
    ):
        other_tag = TagDjangoFactory()

        response = authenticated_client.delete(
            _tag_url(superviseur_organisme.id, other_tag.id)
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert TagModel.objects.filter(pk=other_tag.pk).exists()
        assert not AuditLogModel.objects.exists()

    def test_unknown_tag_is_not_found(
        self, authenticated_client, superviseur_organisme
    ):
        response = authenticated_client.delete(
            _tag_url(superviseur_organisme.id, uuid4())
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_unknown_organisme_is_not_found(self, authenticated_client):
        response = authenticated_client.delete(_tag_url(uuid4(), uuid4()))

        assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.parametrize(
    ("method", "build_url", "data"),
    [
        (
            "post",
            lambda organisme_id, _: _tags_url(organisme_id),
            {"name": "Vivier", "category": "candidature"},
        ),
        ("put", _tag_url, {"name": "Vivier", "color": "bleu"}),
        ("delete", _tag_url, None),
    ],
    ids=["create", "update", "delete"],
)
def test_writing_a_tag_of_another_organisme_is_not_found(
    authenticated_client, agent_organisme, method, build_url, data
):
    _, other_organisme = create_organisme_with_agent()
    tag = TagDjangoFactory(organisme=other_organisme, name="Expert")

    response = getattr(authenticated_client, method)(
        build_url(other_organisme.id, tag.id), data=data, format="json"
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json() == NOT_FOUND
    assert list(TagModel.objects.values_list("id", "name")) == [(tag.id, "Expert")]
    assert not AuditLogModel.objects.exists()
