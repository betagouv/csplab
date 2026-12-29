from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("referentiel", "0073_populate_offer_status"),
    ]

    operations = [
        migrations.AddConstraint(
            model_name='offermodel',
            constraint=models.CheckConstraint(condition=models.Q(models.Q(('archived_at__isnull', True), ('status__in', ['brouillon', 'publiee']), ('unpublication_reason__isnull', True)), models.Q(('archived_at__isnull', True), ('status', 'depubliee'), ('unpublication_reason__in', ['pause', 'date_fin']), ('unpublication_reason__isnull', False)), models.Q(('archived_at__isnull', False), ('status', 'archivee'), ('unpublication_reason__isnull', True)), _connector='OR'), name='offer_status_consistent'),
        ),
    ]
