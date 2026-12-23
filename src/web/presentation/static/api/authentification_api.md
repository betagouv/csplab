# Authentification

Chaque appel s'authentifie dans l'en-tête `Authorization`. Les routes de documentation
et l'obtention d'un jeton ne demandent pas d'authentification. Chaque route indique les
modes qu'elle accepte dans sa ligne « Authentification ».

| Mode | Valeur de l'en-tête `Authorization` | Comment l'obtenir |
|---|---|---|
| Jeton JWT (`jwtAuth`) | `Bearer <jeton>` | Avec l'email et le mot de passe du compte, via [`POST /api/token`](#tag/token/operation/token_create) |
| Clé d'API (`ApiKeyAuth`) | `Api-Key <clé>` | Fournie par l'équipe CSPLab |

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
sont refusés avec `401`. Le [guide de l'API](/pages/guide_api) détaille cette
restriction et la révocation des jetons.

## Limites d'appels

Le nombre d'appels est plafonné pour préserver le service. Les limites s'appliquent par
fenêtre de temps (minute, heure ou jour) et dépendent du mode d'authentification. La
section « Limites d'appels » de chaque route donne ses plafonds et ce qui est décompté :
par compte, par clé d'API ou par adresse IP.

- Chaque réponse porte les en-têtes `X-RateLimit-Limit`, `X-RateLimit-Remaining` et
  `X-RateLimit-Reset` de la limite la plus proche d'être atteinte, sauf quand l'en-tête
  `Authorization` porte un jeton ou une clé d'API invalides : ce `401` n'a pas ces
  en-têtes.
- Au-delà d'une limite, l'API renvoie `429` avec l'en-tête `Retry-After` : le nombre de
  secondes à attendre avant de réessayer. Respectez ce délai plutôt que de réessayer en
  boucle.
- Les authentifications refusées sont aussi limitées, par adresse IP : au-delà, l'API
  renvoie `429`, même avec des identifiants corrects.
- Pour rester sous les limites, réutilisez le jeton d'accès, surveillez
  `X-RateLimit-Remaining` et regroupez les envois : `POST /api/v1/offres/creer_modifier`
  accepte jusqu'à 100 offres par appel.
