# uv

[uv](https://docs.astral.sh/uv/) installe Python et les dépendances des projets Python. `pyproject.toml` déclare ce dont un projet a besoin, et `uv.lock` fixe les versions : chaque poste et la CI installent la même chose.

## Dans csplab

- Chaque service de `src/` et chaque bibliothèque de `libs/` a son `pyproject.toml`, son `uv.lock` et son `.venv`.
- Les [tâches mise](mise.md) d'installation appellent `uv sync` : `mise run install` pour tous les projets, `mise run web:install:py` pour le service web.
- `uv add <paquet>`, lancé dans le dossier du projet, ajoute une [dépendance](https://docs.astral.sh/uv/concepts/projects/dependencies/). `pyproject.toml` et `uv.lock` sont commités ensemble.
- `bin/upgrade-deps` met à jour tous les lockfiles, celui de pnpm compris, sur une branche `chore/upgrade-deps` qu'il pousse.

## En cas de blocage

- `uv sync --locked` échoue : `uv lock`, dans le dossier du projet, remet à jour le [lockfile](https://docs.astral.sh/uv/concepts/projects/sync/), à commiter.
- La CI échoue sur `check-version-bump` : la version de la bibliothèque modifiée est à incrémenter, dans son `pyproject.toml`.
