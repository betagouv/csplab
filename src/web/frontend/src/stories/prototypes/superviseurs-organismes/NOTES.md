# Proto « Superviseurs des organismes »

D'après les règles d'Alice (01/12/2026) : faire évoluer la colonne **Superviseurs** du tableau « Gestion des
organismes » pour distinguer les comptes créés des invitations en attente. Le reste du tableau ne change pas.

## Ce qui est prototypé

- Page reprise à l'identique de l'application (`GestionOrganismesView`, `OrganismesSection`,
  `ORGANISMES_LIST_COLUMNS`) : en-tête, recherche, « Ajouter un organisme », colonnes et largeurs. Le nom et le menu
  « … » sont des copies simples (`shared/OrganismeCells.ts`) : le proto ne peut pas importer les cellules des features.
- **Cellule Superviseurs** (`shared/SuperviseursCell.vue`, affichage commun dans `shared/ListePersonnes.vue`) :
  - compte créé : icône utilisateur (`ri:user-line`) + prénom et nom ;
  - invitation : icône enveloppe (`ri:mail-line`) + courriel, puis « Invitation en attente » en gris, 12 px, sans
    badge ni fond ;
  - une ligne par superviseur, icône et texte sur une même grille (la mention s'aligne sous le courriel) ;
  - deux au plus, puis `+X` sur une ligne dédiée, en `CspTag` statique taille `sm` (fond gris clair, texte gris foncé :
    le tag secondaire du design system) ; texte pour les lecteurs d'écran « X autres superviseurs » ;
  - aucun superviseur : bouton secondaire « Ajouter un superviseur » (Alice, 01/12/2026 ; clic non prototypé).
- Huit organismes fictifs, un par état demandé, dans l'ordre de la liste (`data/organismes.ts`).

## Pour l'intégration

- L'API renvoie aujourd'hui `superviseurs` sous forme d'un **texte** (`OrganismesList.superviseurs: string`). Il faudra
  une **liste** : pour chacun, compte créé ou invitation, prénom et nom ou courriel, dans un ordre défini (lequel ?
  comptes d'abord, ou ordre d'ajout ?).
- Colonne élargie de 11 à 15rem (Alice, 01/12/2026) pour que les courriels tiennent sur une ligne. Les très longs
  courriels (ex. `prenom.nom@developpement-durable.gouv.fr`) passent encore à la ligne sur un écran étroit.

## Mêmes règles pour la colonne « Responsable » (01/12/2026)

Alice étend les règles à la colonne **Responsable** (et non « Recruteur », corrigé par elle).
- Appliqué dans « Mes offres d'emploi » du proto `offre-sans-autorisation` (`cellules/ResponsablesCell.vue`, colonne
  élargie à 15rem). La liste complète reste au survol du `+X` (règle L7 de la PO). Dans les données du proto, un
  responsable écrit comme un courriel est une invitation en attente ; deux offres en ligne en montrent
  (OFF-2026-0139, OFF-2026-0136). Les données déjà gardées dans un onglet ouvert ne changent pas : il faut un nouvel
  onglet pour les voir.
- **Pas appliqué** à la liste « Recrutements » : c'est le vrai écran de l'application (`features/recrutements/
  columns.ts`), que le proto affiche sans le modifier. À faire à l'intégration, avec le même composant.
- Le composant `ListePersonnes.vue` est un candidat pour le design system (cellule « personnes » réutilisable).
