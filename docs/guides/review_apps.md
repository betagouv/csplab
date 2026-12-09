# Review apps

Une [review app](https://doc.scalingo.com/platform/app/review-apps) est une application Scalingo créée pour une PR, avec sa propre base. Elle permet d'essayer la PR depuis un navigateur, sans rien installer.

## Dans csplab

`mise run review-app`, depuis la branche de la PR, crée l'application, la déploie et charge le jeu de démonstration. La tâche affiche l'adresse.

- `mise run review-app:deploy` déploie de nouveau la branche, après un push.
- `PR_NUMBER=2866 mise run review-app` vise une autre PR.
- `mise run review-app:create -- NOM=valeur` définit une variable sur l'application.

Ces tâches demandent un accès à `csplab-web-demo` sur Scalingo. [mise](mise.md) installe les outils, et la connexion est à faire une fois par machine :

```bash
mise x gh@2 -- gh auth login
mise x scalingo-cli@1 -- scalingo login
```

Pour la connexion par ProConnect, `review-app:create` affiche deux adresses à ajouter à l'application « CSPLab Demo » dans l'[espace partenaires](https://partenaires.proconnect.gouv.fr/apps).

`src/web/scalingo.json` déclare la configuration des review apps. Leurs [secrets](env_variables.md) sont ceux de la démo.

## En cas de blocage

- `review-app:deploy` échoue alors que Scalingo annonce un déploiement réussi : un conteneur a planté au démarrage. La tâche affiche la commande qui donne les journaux.
