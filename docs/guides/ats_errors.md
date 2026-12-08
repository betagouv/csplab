# Erreurs de l'API de l'ATS

`AtsErrorsMixin` donne aux erreurs d'une vue de l'ATS un format commun, `{ "code", "message" }`, plus `fields` pour un formulaire invalide. Le front peut ainsi reconnaître une erreur par son `code`. Les routes publiques, sous `/api`, gardent leur format. L'équipe discute du format des erreurs de l'ATS dans une [issue](https://github.com/betagouv/csplab/issues/2598).

## Adopter le format dans une vue

1. Placer le mixin en premier : `class MaVue(AtsErrorsMixin, SessionApiMixin, APIView)`.
2. Laisser remonter les [exceptions](https://www.django-rest-framework.org/api-guide/exceptions/) : supprimer `handle_exception`, les `except Exception` et les `Response(serializer.errors, status=400)`. `serializer.is_valid(raise_exception=True)` produit l'erreur `invalid`.
3. Associer chaque exception de service à un statut et à un code dans `_STATUS_BY_EXCEPTION`, dans `presentation/api/errors.py`. Une classe de base couvre ses sous-classes.
4. Retirer `generic_response_format` et `TokenErrorSerializer` des [`@extend_schema`](https://drf-spectacular.readthedocs.io/en/latest/customization.html) de la vue. Le mixin déclare les erreurs courantes ; une erreur propre à la vue, comme un 409, reste à déclarer.
5. [Régénérer le schéma](updating_API_schema.md).

Les valeurs d'`ErrorCode` sont un contrat avec le front : en renommer ou en retirer une demande de vérifier ce qu'il en fait.

## En cas de blocage

- `test_ats_schema.py` échoue en citant une vue : `AtsErrorsMixin` y est placé après `APIView`, ou la vue redéfinit `handle_exception`.
- 500 `server_error` : lire la trace dans le journal. Une exception de service est à ajouter à `_STATUS_BY_EXCEPTION` ; une autre exception signale un défaut du code.
- Erreur en double dans Sentry : le journal l'envoie déjà. Supprimer le `capture_exception` de la vue.
