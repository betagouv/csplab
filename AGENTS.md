# AGENTS.md

Ce fichier indique aux agents de code quels documents lire dans CSPLab selon la partie du dépôt modifiée.

## Ordre de lecture

Pour toute contribution, on lit [`README.md`](README.md), [`CONTRIBUTING.md`](CONTRIBUTING.md), le [glossaire métier](docs/domain/domain_glossary.md) et le [nommage des identifiants](docs/conventions/identifier_naming.md). Avant de suivre une décision d'architecture ou d'interface, on vérifie les champs `status`, `superseded-by` et `amended-by` dans son en-tête YAML.

- Sur `src/web/frontend/`, on lit les [conventions](docs/conventions/) du front ([organisation](docs/conventions/frontend_organisation.md), [code](docs/conventions/frontend_code.md), [tests](docs/conventions/frontend_tests.md)), les [décisions d'interface utilisateur](docs/user-interface-decisions/) et les [décisions d'architecture](docs/architecture-decisions/) qui concernent le front.
- Sur `src/web/` hors `frontend/`, on lit les [décisions d'architecture](docs/architecture-decisions/) en vigueur et le [guide SCSS](docs/conventions/scss_style_guide.md) pour les styles des pages Django.
- Sur `src/ingestion/`, `src/ocr/`, `src/notebook/` et `libs/`, on lit le `mise.toml` et, lorsqu'il existe, le `README.md` du sous-projet.

Les [guides](docs/guides/) détaillent les outils et les opérations propres au dépôt selon la tâche en cours.

## Commandes de vérification

Les vérifications passent par `mise`. Le [guide de mise](docs/guides/mise.md) décrit la convention `<projet>:lint` et `<projet>:test` pour chaque sous-projet ainsi que le passage d'arguments ciblés après `--`, et `mise tasks --all` affiche la liste complète des tâches.

- `mise run check` exécute le lint et les tests hors navigateur de tous les sous-projets.
- `mise run front:check` lance ESLint, la vérification TypeScript et les tests Vitest du front Vue, et `mise run front:build` vérifie la compilation de production du front.
- `mise run web:lint` et `mise run web:test` contrôlent le code Python, les gabarits, les styles, le schéma OpenAPI et les tests Django hors navigateur.
- `mise run web:test:e2e` et `mise run web:test:a11y` lancent les tests Playwright de bout en bout et d'accessibilité, qui complètent `mise run check` en CI.
- `mise run lint:files` exécute les contrôles `hk` sur les fichiers, dont le rangement dans `docs/` et les en-têtes des décisions.
