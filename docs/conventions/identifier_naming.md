# Nommage des identifiants

On écrit les identifiants en anglais, sauf les termes du [glossaire métier](../domain/domain_glossary.md). Quand on introduit un nouveau terme français dans un identifiant, on l'ajoute au glossaire. On applique ces règles au code neuf ou modifié, y compris dans un fichier dont les noms voisins sont en français.

Dans le code, on abrège le nom du service en `csp`.

## Pourquoi deux langues

On vise l'unicité et l'harmonie dans le nommage des concepts métiers et applicatifs. Une traduction des concepts métiers en anglais risquerait de nous éloigner du langage employé par les recruteurs et la DGAFP (`candidature`, `etape`) et de déformer le sens de notions statutaires propres au vocabulaire administratif français comme `corps`, `grade` ou `versant`.

## Ajouter un terme

On ajoute un terme au glossaire quand on répond oui aux trois questions :

1. Les recruteurs, les candidats ou la DGAFP emploient-ils ce mot tel quel, dans un écran, une offre ou un texte statutaire ?
2. Le mot désigne-t-il une chose du service : une entité, un rôle, une notion statutaire ? On traduit les notions de l'application, comme utilisateur, profil, espace ou paramètres, ainsi que les verbes, les adjectifs, les éléments d'interface et les noms génériques comme liste, page, carte, titre ou erreur.
3. La traduction ferait-elle perdre le sens que le service donne au mot ?

## Écrire un terme

On écrit un terme du glossaire sans accent et on l'associe à des mots anglais : `CandidatureCard`, `onOrganismeSelect`, `RecrutementNotFound`, `useAssignResponsable`, `AgentProfile`. Côté front, on reprend les noms de champs du schéma d'API interne.

## API publique `/api/v1`

On ne renomme pas l'API publique, que des systèmes externes appellent : ces règles s'appliquent aux noms qu'on y ajoute. Les champs, les filtres et les valeurs de l'API publique sont en français, y compris les mots traduits ailleurs dans le code (`statut`, `titre`, `profil`). Les sérialiseurs exposent ces noms avec `source=` : le domaine et les cas d'usage gardent leurs noms. Les vues `recruteur` et `identite`, `/api/token`, `/api/fake-ts/` et le schéma d'API interne suivent la règle générale.

- On écrit en snake_case, sans accent : `conditions_exercice`, `mises_a_jour`.
- Un champ porte le même nom en entrée et en sortie, et d'une route à l'autre.
- Le nom vient avant son complément : `url_offre`, `nature_offre`, `type_contrat`, `titre_long`.
- Une date porte le nom de l'événement qu'elle marque : `debut_publication`, `debut_contrat`, `fin_candidature`, `date_archivage`.
- On accorde avec la ressource : `creees` et `mises_a_jour` pour des offres, valeurs `creee` et `mise_a_jour`. Un champ à une seule valeur reste au singulier : `categorie`.

On garde tels quels :

- l'enveloppe de pagination de DRF (`count`, `next`, `previous`, `results`) et les erreurs, qu'elles soient écrites par nos vues (`error`, `errors[].error`) ou générées par DRF et simplejwt (`detail`) : les franciser sur `/api/v1` seulement mélangerait deux formats ;
- les messages de validation par nom de champ ;
- les noms que les partenaires emploient déjà et qui se lisent dans les deux langues : `reference`, `source_id`, la valeur `ok` ;
- un champ d'un sérialiseur partagé avec l'entrée, comme `localisation.localisation_label`.

## Termes traduits

- équipe → `team`, membre → `member`
- assignation → `assignment`, refus → `rejection`, motif de refus → `rejection_reason`
- activité → `activity`, historique → `history`, tâche → `task`
- paramètres → `settings`, gestion → `management`, liste → `list`
- statut → `status`, intitulé → `title`, nom → `name`, prénom → `first_name`, profil → `profile`
- utilisateur → `user`, espace → `space`
- introuvable, inexistant → `NotFound`
