from zoneinfo import ZoneInfo

from django.db import migrations
from django.db.models import F, Q
from django.utils import timezone


def populate_status(apps, schema_editor):
    offers = apps.get_model("referentiel", "OfferModel").objects.all()
    today = timezone.localtime(timezone=ZoneInfo("Europe/Paris")).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    ended = Q(end_publication_date__lt=today)
    offers.filter(archived_at__isnull=False).update(
        status="archivee", status_changed_at=F("archived_at")
    )
    offers.filter(ended, archived_at__isnull=True).update(
        status="depubliee",
        status_changed_at=F("end_publication_date"),
        unpublication_reason="date_fin",
    )
    offers.filter(~ended, archived_at__isnull=True).update(
        status_changed_at=F("publication_date")
    )


class Migration(migrations.Migration):
    dependencies = [
        ("referentiel", "0072_offer_status"),
    ]

    operations = [
        migrations.RunPython(
            populate_status, migrations.RunPython.noop, elidable=True
        ),
    ]
