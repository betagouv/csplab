# Services locaux

[PostgreSQL](https://www.postgresql.org/docs/), [Redis](https://redis.io/docs/latest/), [Qdrant](https://qdrant.tech/documentation/), [RustFS](https://docs.rustfs.com/en), le stockage de fichiers compatible S3, et [Mailpit](https://mailpit.axllent.org/docs/), qui intercepte les courriels envoyés, tournent dans Docker. `docker-compose.yml` les déclare pour [Docker Compose](https://docs.docker.com/compose/).

## Dans csplab

- Les [tâches mise](mise.md) démarrent les services dont elles ont besoin, et recréent un conteneur quand sa configuration a changé. `mise run services` les démarre tous.
- `docker compose ps` affiche leur état, `docker compose logs -f postgresql` les journaux, et `docker compose stop` les arrête.
- Le web, l'ingestion et l'[outil éditorial](../../src/cms/README.md) ont chacun leur base, `web`, `ingestion` et `cms`, dans le même PostgreSQL.
- En local, le web et Huey envoient les courriels à Mailpit au lieu de Scaleway. Ils sont lisibles sur http://localhost:8025.

## Remplir ou remplacer une base

- `mise run web:seed` charge un jeu de démonstration de l'espace recruteur, s'il est absent. `mise run web:seed -- --force` le supprime et le recrée, et `mise run web:db:reset` recrée toute la base avec ce jeu.
- `mise run web:seed:volume` y ajoute plusieurs centaines de candidatures, pour essayer la pagination, les filtres et le défilement du kanban.
- `mise run web:news:examples` dépose dans RustFS les actualités d'exemple du [contrat d'échange](../../libs/referentiel/README.md#contrat-des-actualités), puis les lit dans la base du web. En local, la lecture toutes les 5 minutes ne tourne pas : relancer cette tâche pour lire à nouveau.
- `mise run web:db:restore -- --from demo` remplace la base par la dernière sauvegarde de la démo. Avec `--from prod`, elle contient des données personnelles de candidats.
- Sans `--from`, la même tâche reprend la sauvegarde la plus récente de `dumps/web/`, ou le fichier donné après `--`.

`mise run ingestion:db:restore` fait de même pour l'ingestion. Le téléchargement demande un accès à l'application et une connexion avec la [commande Scalingo](https://doc.scalingo.com/tools/cli/start) : `mise x scalingo-cli@1 -- scalingo login`. mise installe cette commande pour les deux tâches.

## Dans un worktree

Les worktrees utilisent les services et les bases du clone principal, démarrés par `mise run services`. Une migration, une restauration ou une remise à zéro lancée dans un worktree touche donc toutes les branches. Les tests du web, de l'ingestion et de l'outil éditorial sont à lancer dans un seul worktree à la fois.

Les tests du web partagent aussi le bucket de test de RustFS. `web:test`, `web:test:cov`, `web:test:e2e` et `web:test:a11y` lancent d'abord `web:s3:purge`, qui en supprime les objets de plus d'une heure.

1. Copier dans le worktree les fichiers `env.d/` du clone principal. `mise run setup` y crée ceux d'un nouveau service, sans toucher aux autres.
2. Créer dans le worktree un [`mise.local.toml`](https://mise.jdx.dev/configuration.html), qui y désactive le démarrage des services :

   ```toml
   [tasks]
   "services:postgres" = "true"
   "services:redis" = "true"
   "services:qdrant" = "true"
   "services:rustfs" = "true"
   "services:mailpit" = "true"
   ```

## Changer un port

- PostgreSQL : `POSTGRES_PORT` dans `env.d/postgresql`, et le même port dans `WEB_DATABASE_URL`, dans `env.d/web`. L'ingestion et l'outil éditorial le reprennent seuls.
- Outil éditorial : `PORT=8010 mise run cms:dev`, au lieu de 8003.
- Vite : `WEB_VITE_DEV_ORIGIN=http://localhost:5200` dans `env.d/web`, lue par Vite et par Django.
- Redis : `REDIS_PORT` dans `env.d/redis`, et le même port dans `WEB_REDIS_URL`, dans `env.d/web`, et dans `REDIS_URL`, dans `env.d/ingestion`.

`docker-compose.override.yml`, ignoré par git, adapte le reste de la configuration à un poste. Docker Compose y [ajoute les ports](https://docs.docker.com/reference/compose-file/merge/) à ceux du dépôt ; `ports: !override` les remplace.

## En cas de blocage

- Migrations en échec après une restauration : la sauvegarde est plus récente que la branche. Faire un rebase sur `main`, puis `mise run web:migrate` ou `mise run ingestion:migrate`.
- « container name is already in use » : le démarrage des services est à désactiver dans le [worktree](#dans-un-worktree).
