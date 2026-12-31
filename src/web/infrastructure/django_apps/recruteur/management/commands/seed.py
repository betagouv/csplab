import logging
from argparse import ArgumentTypeError
from uuid import UUID

from django.core.management.base import BaseCommand, CommandError

from config.logger_names import LoggerName
from infrastructure.factories.seed_demo_organisme import (
    find_seeded_organismes,
    seed_demo_organisme,
)
from infrastructure.factories.seed_demo_specs import SPECS_DEMO, SpecOrganisme
from infrastructure.factories.seed_recruteur_datas import seed_recruteur_datas
from infrastructure.factories.seed_recruteur_volume import seed_recruteur_volume

logger = logging.getLogger(LoggerName.RECRUTEUR.value)

_BASE_ERRORS = {
    "production": "Seed refusé en production (SCALEWAY_ENV=prod).",
    "foreign_data": (
        "Seed refusé : les organismes du seed portent {nb_recrutements} "
        "recrutement(s) et {nb_agents} agent(s) qui ne viennent pas du seed.\n"
        "Pour remettre à zéro les données de démo : "
        "python manage.py seed demo --force --dry-run, puis sans --dry-run.\n"
        "Pour repartir d'une base locale vide : mise run web:db:reset, "
        "qui efface toute la base."
    ),
}
_VOLUME_ERRORS = {
    "production": "Seed refusé en production (SCALEWAY_ENV=prod).",
    "base_missing": "Recrutements du seed absents : lancer « seed base » d'abord.",
    "etape_missing": (
        "Étape « {etape} » absente du recrutement {reference} : "
        "relancer « seed base --force »."
    ),
}
_DEMO_ERRORS = {
    "production": "Seed de démo refusé en production (SCALEWAY_ENV=prod).",
    "organisme_absent": "Organisme {cle} ({organisme_id}) introuvable ou supprimé.",
    "aucun_agent_actif": (
        "L'organisme {cle} ({organisme_id}) n'a aucun agent actif : rattacher au "
        "moins un agent avant de lancer le seed."
    ),
    "cle_seedee_ailleurs": (
        "La clé {cle} est déjà semée sur un autre organisme "
        "({autre_organisme_id}) : impossible de la semer sur {organisme_id}."
    ),
    "cible_en_double": (
        "Chaque clé et chaque organisme ne peuvent apparaître qu'une fois "
        "dans --organisme."
    ),
}


def _demo_target(value: str) -> tuple[UUID, SpecOrganisme]:
    cle, _, organisme_id = value.partition("=")
    if cle not in SPECS_DEMO:
        raise ArgumentTypeError(
            f"clé d'organisme inconnue : {cle}, format attendu : CLE=UUID "
            f"(clés connues : {', '.join(SPECS_DEMO)})"
        )
    try:
        return UUID(organisme_id), SPECS_DEMO[cle]
    except ValueError as exc:
        raise ArgumentTypeError(f"UUID d'organisme invalide : {organisme_id}") from exc


def _raise_on_error(context: dict, errors: dict[str, str]) -> None:
    if context["status"] in errors:
        raise CommandError(errors[context["status"]].format(**context))


class Command(BaseCommand):
    help = "Charge un jeu de données fictives : base, volume ou demo"

    def add_arguments(self, parser):
        datasets = parser.add_subparsers(dest="dataset", required=True, metavar="JEU")

        base = datasets.add_parser(
            "base",
            help="Organismes, comptes, offres et candidatures de l'espace recruteur.",
        )
        base.add_argument(
            "--force",
            action="store_true",
            help=(
                "Supprime les données du seed et les recrée. "
                "Refusé si ses organismes portent d'autres données."
            ),
        )

        volume = datasets.add_parser(
            "volume",
            help="Plusieurs centaines de candidatures sur les offres du jeu base.",
        )
        volume.add_argument(
            "--force",
            action="store_true",
            help="Supprime les candidatures en volume et les recrée.",
        )

        demo = datasets.add_parser(
            "demo", help="Recrutements de démo sur des organismes existants."
        )
        demo.add_argument(
            "--organisme",
            type=_demo_target,
            action="append",
            metavar="CLE=UUID",
            help=(
                "Spécification de démo et organisme qui la reçoit. Répétable. "
                "Sans cette option, --force reprend les organismes déjà semés."
            ),
        )
        demo.add_argument(
            "--force",
            action="store_true",
            help="Supprime les données de démo existantes et les recrée.",
        )
        demo.add_argument(
            "--dry-run",
            action="store_true",
            help="Affiche ce qui serait créé et supprimé, sans rien écrire.",
        )

    def handle(self, *args, **options):
        seed = {
            "base": self._seed_base,
            "volume": self._seed_volume,
            "demo": self._seed_demo,
        }[options["dataset"]]
        seed(options)

    def _seed_base(self, options):
        suffix = " (--force activé)" if options["force"] else ""
        logger.info("Seeding recruteur data...%s", suffix)
        context = seed_recruteur_datas(force=options["force"])
        _raise_on_error(context, _BASE_ERRORS)
        if context["status"] == "already_seeded":
            logger.warning("⚠️  Data already seeded, skipping.")
            return
        logger.info(
            "✅ Seed terminé : %s offres actives, %s archivées, "
            "%s candidats, %s agents, %s conversations.",
            context["nb_offres_actives"],
            context["nb_offres_archivees"],
            context["nb_candidats"],
            context["nb_agents"],
            context["nb_conversations"],
        )
        if context["mot_de_passe_configure"]:
            logger.info(
                "Les comptes du seed ont le mot de passe défini par SEED_USER_PASSWORD."
            )
        else:
            logger.info(
                "Les comptes du seed ont un mot de passe aléatoire, non affiché. "
                "Pour se connecter avec l'un d'eux, définir SEED_USER_PASSWORD "
                "puis relancer « seed base --force »."
            )

    def _seed_volume(self, options):
        context = seed_recruteur_volume(force=options["force"])
        _raise_on_error(context, _VOLUME_ERRORS)
        if context["status"] == "already_seeded":
            logger.warning("⚠️  Volume already seeded, skipping.")
            return
        logger.info(
            "✅ Seed volume terminé : %s candidatures.", context["nb_candidatures"]
        )

    def _seed_demo(self, options):
        if not options["organisme"] and not options["force"]:
            raise CommandError(
                "Préciser --organisme CLE=UUID, ou --force pour reprendre les "
                "organismes déjà semés."
            )
        context = seed_demo_organisme(
            options["organisme"] or self._seeded_targets(),
            force=options["force"],
            dry_run=options["dry_run"],
        )
        _raise_on_error(context, _DEMO_ERRORS)
        if options["dry_run"]:
            self.stdout.write("Simulation (--dry-run) : aucune écriture.")
        for result in context["organismes"]:
            self._write_organisme(result)

    def _seeded_targets(self) -> list[tuple[UUID, SpecOrganisme]]:
        targets = []
        for cle, organisme_id in find_seeded_organismes():
            if cle in SPECS_DEMO:
                targets.append((organisme_id, SPECS_DEMO[cle]))
            else:
                self.stdout.write(
                    self.style.WARNING(
                        f"Clé {cle} absente du jeu de démo : organisme "
                        f"{organisme_id} laissé tel quel."
                    )
                )
        if not targets:
            raise CommandError(
                "Aucun organisme à reprendre : préciser --organisme CLE=UUID."
            )
        return targets

    def _write_organisme(self, result):
        self.stdout.write(f"== {result['cle']} ({result['organisme_id']})")
        if result["status"] == "already_seeded":
            self.stdout.write(
                self.style.WARNING(
                    "Données de démo déjà présentes, rien n'a été modifié "
                    "(--force pour les recréer)."
                )
            )
            return
        if result["status"] == "dry_run":
            a_supprimer = result["a_supprimer"]
            self.stdout.write(
                f"À supprimer avec --force : {a_supprimer['offres']} offres, "
                f"{a_supprimer['candidatures']} candidatures, "
                f"{a_supprimer['candidats']} candidats."
            )
        self._write_comptes(result["comptes"])

    def _write_comptes(self, comptes):
        self.stdout.write(
            f"Offres : {comptes['offres']} ({comptes['recrutements_en_cours']} en "
            f"cours, {comptes['recrutements_archives']} archivées)."
        )
        self.stdout.write(f"Candidatures : {comptes['candidatures']}.")
        for etape, nombre in comptes["par_etape"].items():
            self.stdout.write(f"  {etape} : {nombre}")
        self.stdout.write(
            f"Notes : {comptes['notes']}, conversations : "
            f"{comptes['conversations']} (dont {comptes['conversations_lues']} lues "
            "par le responsable)."
        )
