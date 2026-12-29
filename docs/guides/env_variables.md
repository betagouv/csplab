# Variables et secrets

Chaque service lit sa configuration à deux endroits : `env.d/` contient les réglages du poste, et [Scaleway Secret Manager](https://www.scaleway.com/en/docs/secret-manager/) les secrets, partagés par l'équipe. Les secrets d'un service sont rangés par environnement, par exemple sous `/web/dev`.

## Dans csplab

- En local, [mise](mise.md) charge `env.d/`, puis les secrets de l'environnement que donne `SCALEWAY_ENV`. Sans cette variable, le service tourne avec ses seuls fichiers `env.d/`.
- Sur [Scalingo](scalingo.md), `.profile` charge les secrets au démarrage de chaque conteneur, avec les variables `SCALEWAY_ENV` et `SCW_*` de l'application.
- Pour les tests du web, de l'OCR et de l'outil éditorial, `env.test` remplace quelques variables par des valeurs factices. En local, les tests du web et de l'OCR reçoivent aussi les secrets de développement ; l'outil éditorial n'en a pas encore. La CI fonctionne sans accès à Scaleway.
- Les identifiants du notebook sont dans `env.d/notebook`, sur chaque poste.

Une variable déjà renseignée, dans `env.d/` ou dans l'application Scalingo, a priorité sur le secret du même nom. Hors de Scalingo, les secrets de `prod` ne sont pas chargés. Dans la sortie des tâches lancées par `mise run` et dans ses journaux, mise remplace par `[redacted]` la valeur des variables dont le nom contient `SECRET`, `PASSWORD`, `TOKEN` ou `CREDENTIALS`, finit par `_KEY` ou `_DATABASE_URL`, ou vaut `DATABASE_URL`.

## Première connexion

[`scw init`](https://www.scaleway.com/en/docs/scaleway-cli/quickstart/) enregistre la clé d'API et le projet CSPLab. `mise run secrets:check` vérifie ensuite l'accès, et affiche le nom des secrets sans leur valeur.

## Ajouter ou changer un secret

1. Créer ou modifier le secret dans Scaleway, sous `/<service>/<environnement>`, avec le nom de la variable. La casse du nom est ignorée.
2. En local, la tâche suivante l'utilise. Un shell ouvert par `mise en` est à rouvrir.
3. Sur Scalingo, redémarrer l'application. Un déploiement le fait aussi.
4. Pour la démo et la production, mettre à jour la [copie dans Vaultwarden](secrets_backup.md).

## En cas de blocage

- Variable absente, sans message : les erreurs de Scaleway sont masquées, sauf en production. En local, `mise run secrets:check` les affiche. Une liste vide indique que `SCALEWAY_ENV` manque dans `env.d/`, ou que `scw` vise un autre projet.
- Secret modifié sans effet : une variable du même nom est définie dans `env.d/` ou dans l'application Scalingo. La supprimer.
