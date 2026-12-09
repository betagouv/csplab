# Scalingo

[Scalingo](https://doc.scalingo.com/) héberge le web, l'OCR et l'ingestion. Chaque service a une application de production et, pour le web et l'ingestion, une de démo. Les fichiers de son dossier dans `src/` les configurent.

## Dans csplab

- Après une fusion dans `main`, la CI teste les services, puis pousse le commit sur la branche de déploiement de ceux qui ont changé, par exemple `main-web`. Scalingo déploie cette branche.
- [`.buildpacks`](https://doc.scalingo.com/platform/deployment/buildpacks/multi) liste les étapes de construction. Pour le web, le buildpack Node construit le front, puis le buildpack Python installe Django. La version des buildpacks n'est pas fixée, pour recevoir les correctifs de sécurité de Scalingo.
- Pour l'OCR, [`Aptfile`](https://doc.scalingo.com/platform/deployment/buildpacks/apt) installe poppler et tesseract, et `bin/start_web.sh` télécharge les données de langue française de Tesseract au démarrage.
- [`Procfile`](https://doc.scalingo.com/platform/app/procfile) déclare les processus à lancer et, pour le web et l'ingestion, les migrations à appliquer après la construction. [`cron.json`](https://doc.scalingo.com/platform/app/task-scheduling/scalingo-scheduler) déclare les tâches planifiées.
- `.profile` charge les [secrets](env_variables.md) depuis Scaleway, au démarrage de chaque conteneur.
- Une [review app](review_apps.md) permet d'essayer une PR.

## Changer une version

- [Node](https://doc.scalingo.com/languages/nodejs/start) : `engines.node` dans `src/web/package.json`, et `node` dans `mise.toml`. Les deux sont à changer ensemble.
- [Python](https://doc.scalingo.com/languages/python/start) : `.python-version`, dans le dossier du service, et dans son `pyproject.toml`, `requires-python` et les versions que lisent Ruff et mypy. `uv lock` met ensuite le lockfile à jour. [uv](uv.md) utilise aussi cette version en local.
- [pnpm](pnpm.md) : `packageManager` dans `src/web/package.json`.
