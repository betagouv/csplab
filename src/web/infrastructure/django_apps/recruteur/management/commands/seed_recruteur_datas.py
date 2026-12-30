import logging

from django.core.management.base import BaseCommand, CommandError

from config.logger_names import LoggerName
from infrastructure.factories.seed_recruteur_datas import seed_recruteur_datas


class Command(BaseCommand):
    help = "Seed all necessary data for recruteur review apps"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.logger = logging.getLogger(LoggerName.RECRUTEUR.value)

    def add_arguments(self, parser):
        parser.add_argument(
            "--force",
            action="store_true",
            default=False,
            help=(
                "Supprime les données du seed et les recrée. "
                "Refusé si ses organismes portent d'autres données."
            ),
        )

    def handle(self, *args, **options):
        force = options["force"]
        suffix = " (--force activé)" if force else ""
        self.logger.info("Seeding recruteur data...%s", suffix)
        context = seed_recruteur_datas(force=force)
        if context["status"] == "production":
            raise CommandError("Seed refusé en production (SCALEWAY_ENV=prod).")
        if context["status"] == "foreign_data":
            raise CommandError(
                "Seed refusé : les organismes du seed portent "
                f"{context['nb_recrutements']} recrutement(s) et "
                f"{context['nb_agents']} agent(s) qui ne viennent pas du seed. "
                "En local, repartir d'une base vide : mise run web:db:reset"
            )
        if context.get("status") == "already_seeded":
            self.logger.warning("⚠️  Data already seeded, skipping.")
        else:
            self.logger.info(
                "✅ Seed terminé : %s offres actives, %s archivées, "
                "%s candidats, %s agents, %s conversations. "
                "Mot de passe des comptes seed : %s",
                context["nb_offres_actives"],
                context["nb_offres_archivees"],
                context["nb_candidats"],
                context["nb_agents"],
                context["nb_conversations"],
                context["seed_password"],
            )
