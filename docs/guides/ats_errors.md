# Erreurs de l'API de l'ATS

Une vue de l'ATS répond à ses erreurs avec `{ "code": ..., "message": ... }`, plus `fields` pour une erreur de formulaire (`invalid`). Le format est décidé dans l'ADR de l'issue #2598. Les vues de l'API publique (`/api`, `/api/v1`) gardent leur format et ne sont pas concernées.

## Format de `fields`

`fields` est à plat : chaque clé est le chemin du champ, séparé par des points, et chaque valeur une liste de messages (`dict[str, list[str]]`). Les enfants d'une liste portent leur index : `{"documents.0": ["Le fichier soumis est vide."]}`. Une erreur d'objet imbriqué donne `contact.email`, et une erreur sans champ `non_field_errors` (préfixée si elle vient d'un objet imbriqué : `contact.non_field_errors`). Le champ `message` n'est pas concerné.

## Adopter le format dans une vue

1. Ajouter `AtsErrorsMixin` **avant** `SessionApiMixin` et `APIView` : `class MaVue(AtsErrorsMixin, SessionApiMixin, APIView)`. Placé après `APIView`, le mixin est ignoré sans erreur : ni le gestionnaire ni le schéma ne s'appliquent.
2. Supprimer le `handle_exception` de la vue, ses `except Exception` et ses `Response(serializer.errors, status=400)`. Les exceptions remontent, et `serializer.is_valid(raise_exception=True)` produit l'erreur `invalid`.
3. Retirer `generic_response_format` et `TokenErrorSerializer` des `@extend_schema` de la vue. Le schéma déclare déjà `ApiError` pour le 401, le 403, le 429 et le 500, pour le 400 quand l'opération a un corps ou un paramètre de requête hors pagination, et pour le 404 quand le chemin a un paramètre ou que la liste est paginée (page hors limites). Une déclaration explicite de la vue (un 409, par exemple) l'emporte.
4. Ajouter à `_STATUS_BY_EXCEPTION`, dans `presentation/api/errors.py`, chaque exception de service que la vue attrapait, avec son statut et son `ErrorCode`. La recherche suit l'héritage : une entrée pour une classe de base couvre ses sous-classes.
5. Pour un nouveau code, l'ajouter à `ErrorCode` et son texte en français à `_FIXED_MESSAGES`, sans identifiant ni détail de la cause. Le renommer ou le retirer casse le front : c'est un contrat.
6. Regénérer le schéma et les types : `mise run web:schema` puis `mise run front:types`.
7. Pour un nouveau code, ajouter son texte à `ERROR_TEXTS`, dans `src/web/frontend/src/constants/errors.ts`. La vérification des types du front échoue tant qu'il manque.

## Ce que fait le gestionnaire

`ats_exception_handler`, dans `config/exception_handler.py`, traduit l'exception par la table, puis :

- il garde le statut et le code des exceptions de DRF absentes de la table ;
- il renvoie le texte de `_FIXED_MESSAGES` quand le code en a un (`permission_denied` : « Accès refusé. », `not_found` : « Ressource introuvable. », et les codes métier) ;
- il journalise au niveau info tout 403 et tout 404 (`NomDeClasse: texte`), pour que la cause reste lisible dans les logs ;
- il pose `WWW-Authenticate` et `Clear-Site-Data` sur le 401 de session, et `Retry-After` sur un 429 ;
- il répond 500 `server_error`, avec un texte fixe, à toute exception absente de la table, et la journalise avec sa trace.

Sentry reçoit le 500 par ce journal (`LoggingIntegration`, voir `config/settings/_sentry.py`) : n'ajoutez pas de `capture_exception`, l'événement partirait deux fois.

## Une ressource absente répond toujours `not_found`

Un 404 ne dit pas quelle ressource manque : le texte est fixe, sans identifiant, et le code reste `not_found`. Le rattachement d'un agent répond donc pareil pour un agent introuvable et pour un organisme introuvable, et le front n'en tire que le statut. Les prochains ensembles de vues suivent la même règle ; un code dédié (`agent_not_found`, par exemple) ne s'ajoute que le jour où un écran doit distinguer les deux cas.

Un refus de lecture répond aussi 404, avec le même corps qu'un organisme absent : l'utilisateur qui n'est pas membre de l'organisme (agent révoqué compris) et le membre dont le rôle ne permet pas de lire la ressource ne peuvent pas savoir si elle existe, dans les vues migrées. Le 403 est réservé au membre qui peut lire la ressource sans pouvoir l'écrire : `GET` répond 200, `POST` et `PUT` répondent 403 (un superviseur non-staff sur `PUT /organismes/{id}`, par exemple). Le statut dépend de l'action, pas de la méthode HTTP : `_MASQUAGE_EN_404`, dans `permission_service.py`, associe chaque écriture à la lecture de la même ressource, et une action absente de la table garde son 403. La table couvre les vues migrées : le détail d'un organisme et la mise à jour, les étapes d'un organisme et d'un recrutement, les motifs de refus, les agents d'un organisme, la recherche d'un agent par email, les listes d'offres, le détail d'une offre et son historique, les listes de recrutements, le détail d'un recrutement (vue liste comprise), le changement d'étape des candidatures, les historiques d'un recrutement et d'un organisme, les notes d'une candidature et les étiquettes (d'organisme, de candidature et de membre d'équipe). Une étiquette de membre se lit avec l'équipe de recrutement, réservée au responsable : un recruteur ou un contributeur reçoit donc 404. Sur une candidature, `CandidatureAgentService` répond 404 à tout refus, y compris à un contributeur qui lit la fiche et tente d'y poser une étiquette. La table couvre aussi la fiche candidature, son journal et ses documents ; le motif de refus se lit avec la fiche, un contributeur garde donc son 403. Envoyer un message se masque selon la lecture des conversations. Une recherche sans résultat n'est pas une erreur : elle répond 200 avec une liste vide, et le 404 ne signifie qu'« organisme absent ou refusé ». Une vue migrée plus tard ajoute ses actions à la table.

## Codes métier

| Code | Statut | Levé par |
|---|---|---|
| `siret_already_exists` | 409 | `OrganismeSiretExisteDeja` |
| `agent_already_attached` | 409 | `AgentDejaRattache` |
| `agent_revoked` | 409 | `AgentOrganismeRevoque` |
| `etape_name_already_used` | 409 | `NomEtapeDejaUtilise` |
| `invalid_etapes_configuration` | 400 | `ConfigurationEtapesInvalide`, `RecrutementEtapeIncoherents` |
| `etape_has_candidatures` | 400 | `SupressionEtapeImpossible` |
| `unknown_etape` | 400 | `RecrutementEtapeInexistante` |
| `motif_refus_required` | 400 | `MotifRefusRequis` |
| `tag_already_assigned` | 409 | `TagAlreadyOnNote`, `TagAlreadyOnCandidature` |
| `agent_already_tagged` | 409 | `TagAlreadyOnMember` |
| `tag_already_exists` | 409 | `TagAlreadyExists` |
| `candidature_not_refused` | 409 | `CandidatureNonRefusee` |
| `unsupported_media_type` | 415 | `RecrutementDocumentTypeNonAutorise` (et le 415 de DRF) |

Un SIRET invalide n'a pas de code propre : `CreateOrganismeSerializer` répond `invalid`, avec `fields.siret`.

Une exception de service qui porte sur un champ du formulaire répond elle aussi `invalid` : `_FIELD_BY_EXCEPTION`, dans `presentation/api/errors.py`, lui associe le champ et un texte fixe (`TagCategoryMismatch` donne `fields.tag_uuid`, `FichierDeposeIncomplet` donne `fields.documents`).

## Vues migrées

Les organismes : liste, création, recherche, détail, motifs de refus, étapes (lecture, modification, initialisation), agents, recherche d'un agent par email et historique. Les offres : listes, détail et historique. Les recrutements : listes (actifs, archivés), détail, vue liste, changement d'étape des candidatures, historique et étapes (lecture, modification, initialisation). Les notes d'une candidature : liste, ajout, modification, suppression, visibilité et étiquettes. Les étiquettes : réglages de l'organisme, candidature et membre d'une équipe de recrutement. La fiche candidature, son motif de refus, son journal et ses documents. Les conversations d'une candidature et leurs messages. L'utilisateur connecté (`GET /utilisateur/me`). Pas encore migrée : l'équipe de recrutement (#3191). `test_ats_schema.py` liste ces vues et échoue si une autre vue à session n'a pas le mixin.

## Ce qui vérifie le format

`tests/presentation/api/test_ats_schema.py` échoue si une vue qui a `AtsErrorsMixin` perd son schéma ou son gestionnaire, ou redéfinit `handle_exception`.
