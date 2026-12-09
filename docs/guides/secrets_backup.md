# Copie des secrets dans Vaultwarden

Les [secrets](env_variables.md) de la démo et de la production sont dans Scaleway. Une copie dans le Vaultwarden de l'incubateur permet à l'équipe de les retrouver si le projet Scaleway est perdu.

## Précautions

La commande d'export affiche les valeurs en clair :

- utiliser une machine de confiance, puis effacer tout l'affichage du terminal, défilement compris ;
- ne jamais ajouter `--detached` : les valeurs iraient dans les journaux de l'application ;
- les personnes qui ont accès à l'application peuvent relire la sortie dans l'onglet Activity de Scalingo ([documentation](https://doc.scalingo.com/platform/app/tasks)).

## Dans csplab

La commande lit les secrets du web, de l'ingestion et, en production, de l'OCR, avec les identifiants `SCW_*` de l'application web. Ces identifiants doivent pouvoir lire chacun de ces chemins.

La copie est faite à la main, après chaque changement de secret. Chaque note sécurisée de Vaultwarden correspond à un service et à un environnement, par exemple `/web/prod`.

1. Lancer la commande, sur `csplab-web` pour la production ou `csplab-web-demo` pour la démo :

   ```bash
   scalingo --app csplab-web run python manage.py export_secrets_vaultwarden
   ```

2. Pour chaque note à mettre à jour, remplacer son contenu par celui que la commande affiche.
3. Répondre `o` quand toutes les notes sont recopiées. Avec une autre réponse, la commande affichera les mêmes changements la fois suivante.

Entre deux lancements, la commande garde dans Redis la date et une empreinte de chaque secret, sans sa valeur. Si Redis perd cet état, la commande affiche de nouveau toutes les notes. L'empreinte dépend du `SECRET_KEY` du web : après son changement, la commande présente tous les secrets comme modifiés. `--force` affiche toutes les notes, même celles à jour.

## En cas de blocage

- « Aucun secret lu » : les identifiants `SCW_*` de l'application n'ont pas accès à ce chemin, ou visent un autre projet Scaleway.
