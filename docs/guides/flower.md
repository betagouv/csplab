# Flower

[Flower](https://flower.readthedocs.io/) affiche les tâches Celery de l'ingestion, qui traitent les [webhooks Talentsoft](talentsoft_webhooks.md) : en cours, réussies ou en échec, avec leurs arguments et leurs erreurs. Il montre les tâches reçues depuis son lancement.

## Dans csplab

- En local, la [tâche mise](mise.md) `mise run ingestion:dev` lance Flower avec l'API, sur `http://127.0.0.1:<FLOWER_PORT>/flower`. Les variables `FLOWER_BASIC_AUTH_USER` et `FLOWER_BASIC_AUTH_PASSWORD` donnent l'identifiant et le mot de passe.
- Les applications déployées n'exposent pas Flower. Pour la démo, `mise run ingestion:flower:remote -- demo` lance Flower sur le poste, sur http://127.0.0.1:5556, relié à l'application par un tunnel SSH. Ctrl+C ferme Flower et le tunnel.
- Pour la production, remplacer `demo` par `prod`. Flower peut révoquer des tâches et arrêter les workers : en production, on s'en sert pour observer.

La connexion à distance demande la [commande Scalingo](https://doc.scalingo.com/tools/cli/start) (`mise x scalingo-cli@1 -- scalingo login`), une [clé SSH enregistrée sur Scalingo](https://doc.scalingo.com/platform/getting-started/first-steps) et un accès à l'application.

## En cas de blocage

- Port 5556 déjà pris : `FLOWER_REMOTE_PORT` en choisit un autre.
