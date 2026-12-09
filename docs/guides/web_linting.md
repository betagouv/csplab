# Lint du service web

Chaque langage a son outil, et la [tâche mise](mise.md) `mise run lint` les lance tous.

## Dans csplab

- [ESLint](https://eslint.org/docs/latest/) : front de l'ATS, Sass des pages Django et JavaScript de l'espace candidat, avec une seule configuration, `src/web/eslint.config.mjs`.
- [Ruff](https://docs.astral.sh/ruff/) et [mypy](https://mypy.readthedocs.io/en/stable/) : code Python.
- [djLint](https://djlint.com/) : gabarits Django.

De la commande la plus large à la plus ciblée :

- `mise run lint` vérifie tout le dépôt, et `mise run lint:fix` applique les corrections automatiques.
- `mise run web:lint` vérifie le code Python, les gabarits, le Sass et le JavaScript de l'espace candidat, ainsi que les migrations, le schéma de l'API, ses types et son changelog.
- `mise run front:lint` lance ESLint sur tout `src/web`, et vérifie le [registre des icônes](frontend_icons.md).

Les réglages de VS Code partagés dans `.vscode/` lancent ces mêmes outils dans l'éditeur.
