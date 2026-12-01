# Proto « Superviseurs des organismes »

D'après les règles d'Alice (01/12/2026) : faire évoluer la colonne **Superviseurs** du tableau « Gestion des
organismes » pour distinguer les comptes créés des invitations en attente. Le reste du tableau ne change pas.

## Ce qui est prototypé

- Page reprise à l'identique de l'application (`GestionOrganismesView`, `OrganismesSection`,
  `ORGANISMES_LIST_COLUMNS`) : en-tête, recherche, « Ajouter un organisme », colonnes et largeurs. Le nom et le menu
  « … » sont des copies simples (`shared/OrganismeCells.ts`) : le proto ne peut pas importer les cellules des features.
- **Cellule Superviseurs** (`shared/SuperviseursCell.vue`) :
  - compte créé : icône utilisateur (`ri:user-line`) + prénom et nom ;
  - invitation : icône enveloppe (`ri:mail-line`) + courriel, puis « Invitation en attente » en gris, 12 px, sans
    badge ni fond ;
  - une ligne par superviseur, icône et texte sur une même grille (la mention s'aligne sous le courriel) ;
  - deux au plus, puis `+X` sur une ligne dédiée, en `CspTag` statique taille `sm` (fond gris clair, texte gris foncé :
    le tag secondaire du design system) ; texte pour les lecteurs d'écran « X autres superviseurs » ;
  - aucun superviseur : « - », le texte de cellule vide standard du tableau (`EMPTY_CELL_TEXT`).
- Huit organismes fictifs, un par état demandé, dans l'ordre de la liste (`data/organismes.ts`).

## Pour l'intégration

- L'API renvoie aujourd'hui `superviseurs` sous forme d'un **texte** (`OrganismesList.superviseurs: string`). Il faudra
  une **liste** : pour chacun, compte créé ou invitation, prénom et nom ou courriel, dans un ordre défini (lequel ?
  comptes d'abord, ou ordre d'ajout ?).
- La largeur de colonne (11rem) est gardée : les courriels longs passent à la ligne au milieu du mot.
