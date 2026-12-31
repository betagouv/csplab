from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from news.export import export_news


class Command(BaseCommand):
    help = "Remet le stockage éditorial dans l'état des actualités en ligne."

    def handle(self, *args, **options):
        if "editorial" not in settings.STORAGES:
            raise CommandError("Aucun stockage éditorial n'est configuré.")
        export_news()
        self.stdout.write("Le stockage éditorial est à jour.")
