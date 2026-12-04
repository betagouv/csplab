from django.core.serializers.json import DjangoJSONEncoder
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("commons", "0004_rename_metrics_to_french"),
    ]

    operations = [
        migrations.RemoveIndex(
            model_name="auditlogmodel",
            name="audit_logs_ressource_idx",
        ),
        migrations.RemoveIndex(
            model_name="auditlogmodel",
            name="audit_logs_utilisateur_idx",
        ),
        migrations.RenameField(
            model_name="auditlogmodel",
            old_name="utilisateur_id",
            new_name="actor_id",
        ),
        migrations.RenameField(
            model_name="auditlogmodel",
            old_name="event_name",
            new_name="action",
        ),
        migrations.RenameField(
            model_name="auditlogmodel",
            old_name="ressource_kind",
            new_name="object_type",
        ),
        migrations.RenameField(
            model_name="auditlogmodel",
            old_name="ressource_id",
            new_name="object_id",
        ),
        migrations.AddField(
            model_name="auditlogmodel",
            name="actor_type",
            field=models.CharField(
                choices=[("agent", "Agent"), ("candidat", "Candidat")],
                default="agent",
                max_length=10,
            ),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="auditlogmodel",
            name="details",
            field=models.JSONField(blank=True, default=dict, encoder=DjangoJSONEncoder),
        ),
    ]
