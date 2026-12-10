# Contribuer à CSPLab

La documentation, les PR et les commits sont en français.

## Avant de coder

- Les [décisions d'architecture](docs/architecture-decisions/) et [d'interface utilisateur](docs/user-interface-decisions/) expliquent les choix structurants.
- Les [conventions](docs/conventions/) donnent les règles d'écriture du code, dont le [nommage](docs/conventions/identifier_naming.md).
- Le [glossaire](docs/domain/domain_glossary.md) définit les termes métier.
- Les [guides](docs/guides/) aident à utiliser les outils du dépôt.

## Commits

On utilise [Conventional Commits](https://www.conventionalcommits.org/fr/), par exemple `fix(recruteur): corrige le filtre des offres`. Les types et scopes acceptés sont lisibles dans [`cz.toml`](cz.toml) et proposés par `mise x -- cz commit`. Le [guide de commitizen](docs/guides/commitizen.md) décrit le contrôle du message au commit et du titre de la PR. Un changement technique prend le scope du domaine fonctionnel qu'il touche, et un composant d'interface commun à plusieurs domaines prend `design-system`.

## PR

- Le titre a le même format qu'un commit, et le [modèle](.github/pull_request_template.md) guide la description souhaitée.
- La PR est reliée à une issue ou au tableau du projet GitHub de l'équipe.
- Une nouvelle décision suit le format de l'[ADR-014](docs/architecture-decisions/ADR-014-recording-decisions.md).
- L'[ADR-015](docs/architecture-decisions/ADR-015-documents-by-nature.md) indique où ranger un document.
- Un guide renvoie à la documentation officielle pour ce qu'elle décrit, et garde les usages propres au dépôt. On essaie chaque commande qu'il cite. Le guide d'un outil commence par un paragraphe sur ce que l'outil apporte au projet, puis donne ses usages dans « Dans csplab » et, quand il y en a, les blocages connus dans « En cas de blocage », comme le [guide de hk](docs/guides/hk.md).
