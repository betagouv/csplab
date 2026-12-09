# mise

[mise](https://mise.jdx.dev/) installe les outils du dépôt, charge l'environnement de chaque service et lance les tâches. Les développeurs, la CI et les agents de code utilisent ainsi les mêmes commandes, avec les mêmes versions.

## Comment les outils s'articulent

1. mise installe Node, [uv](uv.md), [hk](hk.md) et [commitizen](commitizen.md), aux versions de [`mise.lock`](https://mise.jdx.dev/dev-tools/mise-lock.html).
2. Les tâches `install` appellent uv pour les dépendances Python et [pnpm](pnpm.md) pour celles du front.
3. Les tâches `dev` démarrent les services Docker nécessaires, puis les serveurs.
4. Au commit, hk contrôle les fichiers et commitizen le message.
5. La CI lance les mêmes tâches `lint` et `test`.

## Au quotidien

```bash
mise run onboard                  # première installation
mise run dev                      # ATS, sur http://localhost:8000/ats/
mise run check                    # lint et tests de tout le dépôt
mise run front:check              # lint, types et tests du front
mise run lint:fix                 # corrections automatiques
mise run web:test -- -k organisme # ce qui suit -- est passé à la commande
mise run web:manage -- shell      # une commande manage.py
```

`mise run` affiche les commandes usuelles, et `mise tasks --all` la liste complète.

Les tâches qui effacent une base ou les fichiers `env.d/` demandent une confirmation. La variable `MISE_YES`, que certains boutons d'éditeur définissent, y répond « oui » d'office : mieux vaut lancer ces tâches dans un terminal.

D'autres guides décrivent les tâches des [services locaux et de leurs données](local_services.md), des [review apps](review_apps.md) et du [HTTPS local](local_https_named_host.md).

## Organisation

Chaque sous-projet a son `mise.toml`, avec les mêmes noms de [tâches](https://mise.jdx.dev/tasks/), selon ses besoins : `install`, `dev`, `test`, `lint`, `lint:fix`. Le nom d'une tâche commence par celui du projet, par exemple `web:test`, `front:lint` ou `ingestion:dev`. Depuis un autre sous-projet, le chemin complet fonctionne toujours : `mise run '//src/ocr:test'`.

Les tâches du `mise.toml` racine concernent tout le dépôt. `lint`, `test` et `install` lancent la même tâche dans tous les sous-projets, en parallèle.

Les dépendances sont réinstallées au lancement d'une tâche quand un lockfile a changé, par exemple après un `git pull`.

[`mise.local.toml`](https://mise.jdx.dev/configuration.html), ignoré par git, contient les tâches et les réglages propres à un poste.

## Environnement

Le `mise.toml` d'un service charge son fichier `env.d/`, son `.venv` et ses [secrets](env_variables.md). Une tâche a donc le bon environnement, quel que soit le dossier d'où elle est lancée. `mise en src/web` ouvre un shell avec cet [environnement](https://mise.jdx.dev/environments/).

## En cas de blocage

- Outil absent ou mauvaise version : `mise install`, puis `mise doctor` si le problème persiste.
- `pnpm` introuvable : `mise x -- corepack enable`.
- Environnement local à refaire : `mise run bootstrap:reset`, depuis le clone principal, efface les bases locales et réinstalle tout. `mise run onboard:reset` remplace aussi les fichiers `env.d/` par les exemples : les identifiants de `env.d/notebook` sont à sauvegarder avant.
- Machine saturée : `mise run check --jobs 1` lance les tâches une par une.

## Mettre à jour un outil

`mise outdated` liste les nouvelles versions. `mise up <outil>` installe la plus récente permise par `mise.toml` et met à jour `mise.lock`, à commiter.
