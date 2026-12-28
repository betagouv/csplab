from uuid import uuid4

from django.db import migrations
from django.db.models import Exists, OuterRef
from django.utils import timezone


def remove_revoked_agents_from_teams(apps, schema_editor):
    organisme_agent_model = apps.get_model("recruteur", "OrganismeAgentModel")
    recrutement_agent_model = apps.get_model("recruteur", "RecrutementAgentModel")
    recrutement_agent_tag_model = apps.get_model("tag", "RecrutementAgentTagModel")
    audit_log_model = apps.get_model("commons", "AuditLogModel")

    active_members = recrutement_agent_model.objects.filter(
        date_revocation__isnull=True
    )
    revoked_links = (
        organisme_agent_model.objects.filter(
            Exists(
                active_members.filter(
                    agent_id=OuterRef("agent_id"),
                    recrutement__organisme_id=OuterRef("organisme_id"),
                )
            ),
            date_revocation__isnull=False,
        )
        .select_for_update(of=("self",))
        .order_by("pk")
    )
    for link in revoked_links:
        members = (
            active_members.filter(
                agent_id=link.agent_id, recrutement__organisme_id=link.organisme_id
            )
            .select_for_update(of=("self",))
            .order_by("pk")
        )
        for member in members:
            now = timezone.now()
            added_after_revocation = member.created_at > link.date_revocation
            removed_at = now if added_after_revocation else link.date_revocation
            recrutement_agent_tag_model.objects.filter(
                recrutement_agent_id=member.pk
            ).delete()
            recrutement_agent_model.objects.filter(pk=member.pk).update(
                date_revocation=removed_at, updated_at=now
            )
            audit_log_model.objects.create(
                id=uuid4(),
                occurred_at=removed_at,
                actor_id=None,
                actor_type="systeme",
                object_type="recrutement",
                object_id=member.recrutement_id,
                action="AgentRecrutementRevoque",
                details={
                    "type": "agent",
                    "id": member.agent_id,
                    "cause": "revocation",
                },
            )


class Migration(migrations.Migration):
    dependencies = [
        ("commons", "0010_auditlog_system_actor"),
        ("recruteur", "0015_unaccent_extension"),
        ("tag", "0002_tag_color_rouge"),
    ]

    operations = [
        migrations.RunPython(
            remove_revoked_agents_from_teams,
            migrations.RunPython.noop,
            elidable=True,
        ),
    ]
