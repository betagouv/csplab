from datetime import datetime, timezone
from uuid import uuid4

from django.db import connection
from django.db.migrations.executor import MigrationExecutor

from infrastructure.django_apps.recruteur.models.organisme import OrganismeModel
from infrastructure.factories.identite.organisme_django_factory import (
    OrganismeDjangoFactory,
)
from infrastructure.factories.messagerie.conversation_django_factory import (
    ConversationDjangoFactory,
    MessageDjangoFactory,
)
from infrastructure.factories.recruteur.note_django_factory import NoteDjangoFactory
from infrastructure.factories.recruteur.recrutement_django_factory import (
    EtapeDjangoFactory,
    RecrutementDjangoFactory,
)
from infrastructure.factories.tag.tag_django_factory import TagDjangoFactory

BEFORE = ("commons", "0006_auditlog_action_choices")
AFTER = ("commons", "0007_auditlog_object_scope")

# TODO! Migration tests to remove after deployment and migrations are OK


def migrate_to(target):
    executor = MigrationExecutor(connection)
    executor.loader.build_graph()
    executor.migrate([target])
    return executor.loader.project_state([target]).apps


def migrate_to_latest():
    executor = MigrationExecutor(connection)
    executor.loader.build_graph()
    executor.migrate(executor.loader.graph.leaf_nodes())


def _old_row(model, *, kind, event, target_id=None, actor_id=None, details=None):
    return model.objects.create(
        id=uuid4(),
        occurred_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        actor_id=actor_id or uuid4(),
        actor_type="agent",
        object_type=kind,
        object_id=target_id or uuid4(),
        action=event,
        details=details or {},
    )


def _legacy(kind):
    return {"ressource_kind": kind}


def _scenario(old):
    note = NoteDjangoFactory()
    conversation = ConversationDjangoFactory()
    message_by_candidat = MessageDjangoFactory(par_candidat=True)
    message_by_agent = MessageDjangoFactory()
    tag = TagDjangoFactory()
    etape = EtapeDjangoFactory()
    recrutement = RecrutementDjangoFactory()
    organisme = OrganismeDjangoFactory()
    etape_id = uuid4()
    OrganismeModel.objects.filter(pk=organisme.pk).update(
        etapes=[{"entity_id": str(etape_id), "nom": "Phase de l'organisme"}]
    )
    candidature_id = uuid4()
    organisme_id = uuid4()
    conversation_of_candidat = message_by_candidat.conversation
    conversation_of_agent = message_by_agent.conversation
    orphan_tag_id = uuid4()
    already_scoped_id = uuid4()

    def row(name, expected, **kwargs):
        return name, _old_row(old, **kwargs), expected

    return [
        row(
            "candidature",
            ("candidature", None, "MotifRefusModifie", "agent", {}),
            kind="CandidatureRecruteur",
            event="MotifRefusModifie",
            target_id=candidature_id,
        ),
        row(
            "organisme",
            ("organisme", organisme_id, "OrganismeModifie", "agent", {}),
            kind="OrganismeRecruteur",
            event="OrganismeModifie",
            target_id=organisme_id,
        ),
        row(
            "agent",
            ("utilisateur", None, "ProfilAgentCree", "agent", {}),
            kind="Agent",
            event="ProfilAgentCree",
        ),
        row(
            "candidat",
            ("utilisateur", None, "ProfilCandidatCree", "candidat", {}),
            kind="Candidat",
            event="ProfilCandidatCree",
        ),
        row(
            "soumise",
            ("candidature", None, "CandidatureSoumise", "candidat", {}),
            kind="Candidature",
            event="CandidatureSoumise",
        ),
        row(
            "dossier",
            ("candidature", None, "DossierCandidatureInitialise", "candidat", {}),
            kind="Candidature",
            event="DossierCandidatureInitialise",
        ),
        row(
            "note",
            (
                "candidature",
                note.candidature_id,
                "NoteAjoutee",
                "agent",
                {"type": "note", "id": str(note.id)},
            ),
            kind="Note",
            event="NoteAjoutee",
            target_id=note.id,
        ),
        row(
            "note_tag",
            (
                "candidature",
                note.candidature_id,
                "NoteEtiquettePosee",
                "agent",
                {
                    "type": "tag",
                    "related_type": "note",
                    "related_id": str(note.id),
                },
            ),
            kind="Note",
            event="EtiquettePosee",
            target_id=note.id,
        ),
        row(
            "note_tag_retiree",
            (
                "candidature",
                note.candidature_id,
                "NoteEtiquetteRetiree",
                "agent",
                {
                    "type": "tag",
                    "related_type": "note",
                    "related_id": str(note.id),
                },
            ),
            kind="Note",
            event="EtiquetteRetiree",
            target_id=note.id,
        ),
        row(
            "candidature_tag",
            (
                "candidature",
                candidature_id,
                "CandidatureEtiquetteRetiree",
                "agent",
                {},
            ),
            kind="Candidature",
            event="EtiquetteRetiree",
            target_id=candidature_id,
        ),
        row(
            "conversation",
            (
                "candidature",
                conversation.candidature_id,
                "ConversationCreee",
                "agent",
                {"type": "conversation", "id": str(conversation.id)},
            ),
            kind="Conversation",
            event="ConversationCreee",
            target_id=conversation.id,
        ),
        row(
            "message_by_candidat",
            (
                "candidature",
                conversation_of_candidat.candidature_id,
                "MessageCree",
                "candidat",
                {
                    "type": "message",
                    "id": str(message_by_candidat.id),
                    "related_type": "conversation",
                    "related_id": str(conversation_of_candidat.id),
                },
            ),
            kind="Message",
            event="MessageCree",
            target_id=message_by_candidat.id,
            actor_id=message_by_candidat.auteur_id,
        ),
        row(
            "message_by_agent",
            (
                "candidature",
                conversation_of_agent.candidature_id,
                "MessageCree",
                "agent",
                {
                    "type": "message",
                    "id": str(message_by_agent.id),
                    "related_type": "conversation",
                    "related_id": str(conversation_of_agent.id),
                },
            ),
            kind="Message",
            event="MessageCree",
            target_id=message_by_agent.id,
        ),
        row(
            "tag",
            (
                "organisme",
                tag.organisme_id,
                "TagCree",
                "agent",
                {"type": "tag", "id": str(tag.id), "name": tag.name},
            ),
            kind="Tag",
            event="TagCree",
            target_id=tag.id,
        ),
        row(
            "deleted_tag",
            ("legacy", orphan_tag_id, "TagSupprime", "agent", _legacy("Tag")),
            kind="Tag",
            event="TagSupprime",
            target_id=orphan_tag_id,
        ),
        row(
            "etape_recrutement",
            (
                "recrutement",
                etape.recrutement_id,
                "EtapeAjoutee",
                "agent",
                {"type": "etape", "id": str(etape.id), "name": etape.nom},
            ),
            kind="EtapeRecrutement",
            event="EtapeAjoutee",
            target_id=etape.id,
        ),
        row(
            "etape_organisme",
            (
                "organisme",
                organisme.id,
                "EtapeRenommee",
                "agent",
                {
                    "type": "etape",
                    "id": str(etape_id),
                    "name": "Phase de l'organisme",
                },
            ),
            kind="EtapeRecrutement",
            event="EtapeRenommee",
            target_id=etape_id,
        ),
        row(
            "etape_deleted",
            ("legacy", None, "EtapeSupprimee", "agent", _legacy("EtapeRecrutement")),
            kind="EtapeRecrutement",
            event="EtapeSupprimee",
        ),
        row(
            "responsable",
            (
                "recrutement",
                recrutement.pk,
                "AgentRecrutementAjoute",
                "agent",
                {},
            ),
            kind="RecrutementAgent",
            event="AgentRecrutementAjoute",
            target_id=recrutement.pk,
        ),
        row(
            "recrutement_agent_tag",
            (
                "legacy",
                None,
                "AgentRecrutementEtiquettePosee",
                "agent",
                _legacy("RecrutementAgent"),
            ),
            kind="RecrutementAgent",
            event="EtiquettePosee",
        ),
        row(
            "recrutement_agent_tag_retiree",
            (
                "legacy",
                None,
                "AgentRecrutementEtiquetteRetiree",
                "agent",
                _legacy("RecrutementAgent"),
            ),
            kind="RecrutementAgent",
            event="EtiquetteRetiree",
        ),
        row(
            "already_scoped",
            (
                "candidature",
                already_scoped_id,
                "NoteAjoutee",
                "agent",
                {"type": "note", "id": "kept"},
            ),
            kind="candidature",
            event="NoteAjoutee",
            target_id=already_scoped_id,
            details={"type": "note", "id": "kept"},
        ),
        row(
            "already_legacy",
            (
                "legacy",
                already_scoped_id,
                "TagSupprime",
                "agent",
                _legacy("Tag"),
            ),
            kind="legacy",
            event="TagSupprime",
            target_id=already_scoped_id,
            details=_legacy("Tag"),
        ),
        row(
            "unknown_kind",
            ("legacy", None, "Y", "agent", _legacy("Offre")),
            kind="Offre",
            event="Y",
        ),
    ]


def test_backfills_every_kind_of_existing_row(transactional_db):
    try:
        old = migrate_to(BEFORE).get_model("commons", "AuditLogModel")
        scenario = _scenario(old)

        migrated = {
            log.id: log
            for log in migrate_to(AFTER)
            .get_model("commons", "AuditLogModel")
            .objects.all()
        }

        for name, old_log, (
            object_type,
            object_id,
            action,
            actor_type,
            details,
        ) in scenario:
            log = migrated[old_log.id]
            assert (
                name,
                log.object_type,
                log.object_id,
                log.action,
                log.actor_type,
                log.details,
            ) == (
                name,
                object_type,
                object_id or old_log.object_id,
                action,
                actor_type,
                details,
            )
    finally:
        migrate_to_latest()
