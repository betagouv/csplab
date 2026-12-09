from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from presentation.editorial.page_import import ImportPageError, import_page, read_json


class Command(BaseCommand):
    help = "Crée un brouillon de page libre à partir d'un fichier JSON."

    def add_arguments(self, parser):
        parser.add_argument("fichier", type=Path)

    def handle(self, *args, **options):
        path = options["fichier"].resolve()
        try:
            page = import_page(read_json(path), base_dir=path.parent)
        except ImportPageError as exc:
            raise CommandError(
                "Import refusé :\n" + "\n".join(f"- {error}" for error in exc.errors)
            ) from exc
        self.stdout.write(
            self.style.SUCCESS(
                f"Brouillon créé : /cockpit-facile/pages/{page.pk}/edit/"
            )
        )
