# Authentification

Chaque appel s'authentifie avec un jeton JWT (`jwtAuth`), dans l'en-tête
`Authorization: Bearer <jeton>`. Les routes de documentation et l'obtention d'un jeton ne
demandent pas d'authentification.

## Utiliser un jeton JWT

1. **Obtenir les jetons** : envoyez `email` et `password` à
   [`POST /api/token`](#tag/token/operation/token_create). La réponse contient un jeton
   d'accès (`access`), de courte durée, et un jeton de rafraîchissement (`refresh`).
2. **Appeler l'API** : envoyez le jeton d'accès dans l'en-tête
   `Authorization: Bearer <access>`. Réutilisez-le jusqu'à son expiration plutôt que
   d'en demander un nouveau à chaque appel.
3. **Renouveler le jeton d'accès** : quand une route renvoie `401` avec le code
   `token_not_valid`, envoyez le jeton de rafraîchissement à
   [`POST /api/token/refresh`](#tag/token/operation/token_refresh_create) pour obtenir
   un nouveau jeton d'accès, puis rejouez l'appel.
4. **Recommencer** : quand le jeton de rafraîchissement expire à son tour, revenez à
   l'étape 1.

```bash
# 1. Obtenir les jetons
curl -X POST https://csplab.beta.gouv.fr/api/token \
  -H "Content-Type: application/json" \
  -d '{"email": "prenom.nom@example.com", "password": "<mot de passe>"}'

# 2. Appeler l'API avec le jeton d'accès
curl https://csplab.beta.gouv.fr/api/v1/offres \
  -H "Authorization: Bearer <access>"

# 3. Renouveler le jeton d'accès
curl -X POST https://csplab.beta.gouv.fr/api/token/refresh \
  -H "Content-Type: application/json" \
  -d '{"refresh": "<refresh>"}'
```

Un compte peut être restreint à des adresses IP : depuis une autre adresse, les appels
sont refusés avec `401`. La section
[« Restreindre un compte à des adresses IP » du guide](/pages/guide_api#restreindre-un-compte-a-des-adresses-ip)
détaille cette restriction et la révocation des jetons.

## Limites d'appels

Le nombre d'appels est plafonné pour préserver le service. Les limites s'appliquent par
fenêtre de temps (minute, heure ou jour) et dépendent de la route. La section
« Limites d'appels » de chaque route donne ses plafonds et ce qui est décompté : par
compte ou par adresse IP.

- Chaque réponse porte les en-têtes `X-RateLimit-Limit`, `X-RateLimit-Remaining` et
  `X-RateLimit-Reset` de la limite la plus proche d'être atteinte, sauf quand l'en-tête
  `Authorization` porte un jeton invalide : ce `401` n'a pas ces en-têtes.
- Au-delà d'une limite, l'API renvoie `429` avec l'en-tête `Retry-After` : le nombre de
  secondes à attendre avant de réessayer. Respectez ce délai plutôt que de réessayer en
  boucle.
- Les authentifications refusées sont aussi limitées, par adresse IP : au-delà, l'API
  renvoie `429`, même avec des identifiants corrects.
- Pour rester sous les limites, réutilisez le jeton d'accès, surveillez
  `X-RateLimit-Remaining` et regroupez les envois :
  [`POST /api/v1/offres/creer_modifier`](#tag/offres/operation/v1_offres_creer_modifier_create)
  accepte jusqu'à 100 offres par appel.
