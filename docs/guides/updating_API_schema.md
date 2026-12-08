# Schéma de l'API

[drf-spectacular](https://drf-spectacular.readthedocs.io/) génère le schéma [OpenAPI](https://spec.openapis.org/oas/latest.html) à partir des vues Django. Il produit la [documentation publique de l'API](https://csplab.beta.gouv.fr/api/schema/redoc) et les types TypeScript du front, qui suivent ainsi le code.

## Dans csplab

La [tâche mise](mise.md) `mise run web:schema` régénère trois fichiers, à commiter avec le changement :

- `schema.yaml`, pour les routes publiques, sous `/api` ;
- `internal-schema.yaml`, pour les autres routes ;
- `frontend/src/types/api.d.ts`, les types du front.

Elle est à lancer après un changement de route, de serializer, de permission, d'authentification, d'`@extend_schema` ou de limite d'appels. Une route avec `@extend_schema(exclude=True)` est absente des deux schémas.

Le tableau « Limites d'appels » de chaque route publique est généré à partir de `DEFAULT_THROTTLE_RATES` et des classes de la vue. Les descriptions n'ont donc pas à répéter ces valeurs.

Le [changelog de l'API](changelog_api.md) est ajouté au schéma quand l'application le sert : un nouveau fragment ne demande pas de le régénérer.

## En cas de blocage

- `lint:schema` ou `lint:types` échoue dans la CI : lancer `mise run web:schema` et commiter le résultat. Si aucun fichier ne change, corriger l'avertissement affiché par drf-spectacular.
