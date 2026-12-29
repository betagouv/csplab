# Flower

[Flower](https://flower.readthedocs.io/) affiche les tâches Celery de l'ingestion (en cours, réussies, en échec) reçues depuis son lancement.

## Dans csplab

- En local, `mise run ingestion:dev` le lance sur `http://127.0.0.1:<FLOWER_PORT>/flower`, avec les identifiants `FLOWER_BASIC_AUTH_USER` et `FLOWER_BASIC_AUTH_PASSWORD`. Ces trois variables sont des secrets de Scaleway, sous `/ingestion/dev` (voir les [variables d'environnement](env_variables.md)).
- Les applications déployées ne l'exposent pas : `mise run ingestion:flower:remote -- demo` (ou `prod`) le lance sur http://127.0.0.1:5556, par un tunnel SSH. Ctrl+C ferme les deux. En production, seulement observer : Flower peut révoquer des tâches et arrêter les workers.
- La connexion à distance demande `mise x scalingo-cli@1 -- scalingo login`, une [clé SSH sur Scalingo](https://doc.scalingo.com/platform/getting-started/first-steps) et un accès à l'application.

## En cas de blocage

- Port 5556 déjà pris : `FLOWER_REMOTE_PORT` en choisit un autre.
