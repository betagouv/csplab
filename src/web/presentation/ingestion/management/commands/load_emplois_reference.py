from django.core.management.base import BaseCommand

from presentation.ingestion.tasks import ingest_emplois_reference


class Command(BaseCommand):
    help = (
        "Import emplois de référence (RMFP_EMPL_REF_CSP) from INGRES and link metiers"
    )

    def handle(self, *args, **options):
        ingest_emplois_reference.call_local()
