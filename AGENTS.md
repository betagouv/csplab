# Repères pour les agents de code

Toutes les commandes du dépôt passent par `mise` (il charge `env.d/`, les `.venv` et les secrets Scaleway). Ne pas lancer `pytest`, `python manage.py` ou `pnpm` directement. Ne jamais lire ni afficher `env.d/*` ni `dumps/*` (secrets et dumps locaux).

## Selon la tâche

- Commits, PR ou ajout de documentation : lire [`CONTRIBUTING.md`](CONTRIBUTING.md).
- Nommage d'un identifiant ou d'un terme métier : lire le [nommage des identifiants](docs/conventions/identifier_naming.md) et le [glossaire métier](docs/domain/domain_glossary.md).
- Décisions (`docs/architecture-decisions/`, `docs/user-interface-decisions/`) : vérifier `status`, `superseded-by` et `amended-by` dans l'en-tête YAML avant de les suivre.
- `src/web/` (Django, API, pages serveur) : ne pas imiter le code DDD historique en cours de migration ; suivre les [décisions d'architecture](docs/architecture-decisions/) en vigueur. Pour l'API interne de l'ATS, consulter [`internal-schema.yaml`](src/web/presentation/static/api/internal-schema.yaml) et les [erreurs de l'ATS](docs/guides/ats_errors.md). Pour l'API publique (`/api/v1`, `/api/fake-ts`), consulter [`schema.yaml`](src/web/presentation/static/api/schema.yaml), le [guide de l'API](src/web/presentation/static/api/guide_api.md), la [mise à jour du schéma](docs/guides/updating_API_schema.md) et le [changelog de l'API](docs/guides/changelog_api.md). Pour le SCSS des pages Django, voir le [guide SCSS](docs/conventions/scss_style_guide.md).
- `src/web/frontend/` (Vue) : lire les conventions `frontend_*.md` dans [`docs/conventions/`](docs/conventions/), les [décisions d'interface utilisateur](docs/user-interface-decisions/) et les [décisions d'architecture](docs/architecture-decisions/) liées au front.
- `src/cms/`, `src/ingestion/` et `libs/` : lire le `README.md` du dossier touché (outil éditorial Wagtail dans `src/cms/` ; Talentsoft et Flower dans `src/ingestion/` ; règles de dépendances ou usage dans `libs/`).
- Environnement local, outils et worktrees : voir [`docs/guides/`](docs/guides/), notamment [mise](docs/guides/mise.md) et les [services locaux](docs/guides/local_services.md). Les tests `web`, `ingestion` et `cms` partagent les bases Docker du clone principal : ne pas les lancer en parallèle entre deux worktrees.

## Vérifications

- Tout le dépôt : `mise run check` (lint et tests hors navigateur), `mise run lint:fix` (corrections automatiques).
- Un sous-projet : `mise run <projet>:lint` et `mise run <projet>:test` (arguments ciblés après `--` ; `mise tasks --all` liste les préfixes).
- Compléments hors `check` : `mise run front:check`, `mise run front:build`, `mise run web:test:e2e`, `mise run web:test:a11y`.
- Après changement d'une route ou d'un sérialiseur : `mise run web:schema` (régénère les schémas OpenAPI et les types TypeScript du front).
