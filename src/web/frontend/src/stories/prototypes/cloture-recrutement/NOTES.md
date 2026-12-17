# Proto « Clôture d'un recrutement »

Périmètre actif : parcours de clôture et de réouverture d'un recrutement (ticket betagouv/csplab#2455), isolé sur sa propre branche `proto/cloture-recrutement` depuis `proto/creation-offre` (tag `archive/proto-creation-offre-2026-12-17`).
Passe en cours : aucune.
Décisions actées : archivage systématique de l'offre à la clôture, refus des candidatures en cours lorsqu'un candidat est retenu, bandeau et fenêtre de bilan.
Options ouvertes : réouverture d'un recrutement clos (point 1 du ticket #2455).

Ticket betagouv/csplab#2455. Le cœur du sujet : `vraie-app/ClotureRecrutement.vue` (écrans) et `vraie-app/cloture.ts` (règles).

## Parcours

- **Action** : menu « … » à côté de « Paramètres », « Clore le recrutement », puis « Rouvrir le recrutement » une fois clos.
- **Bandeau du recrutement en cours** : un candidat est à l'étape de recrutement, suggestion de clore, avec le bouton ; offre
  hors ligne, information seule.
- **Fenêtre** : texte du ticket, bilan (retenus rapportés aux postes ouverts, en cours, refusées), alerte selon le cas, sort
  de l'offre.
- **Candidatures** : avec un candidat retenu, celles en cours passent en refus ; sinon elles restent à leur étape.
- **Ensuite** : plus de changement d'étape, recrutement dans « Recrutements terminés », bandeau « Recrutement terminé le… ».

## Ce que le proto ajoute au ticket

- Rouvrir un recrutement clos (point 1 « À trancher » du ticket). Les refus de la clôture restent.
- L'offre est toujours archivée, et retirée de Choisir le Service Public si elle était en ligne (point 2 ; retours PO,
  04/12/2026). À la réouverture, elle revient hors ligne.
- Le bilan dans la fenêtre et les bandeaux du recrutement en cours.

## Pas modélisé

Ce que voit le candidat, la trace dans l'historique de chaque candidature et du recrutement, la candidature retirée par le
candidat, le message de refus du serveur, l'accès réservé aux responsables et aux superviseurs.

## Technique

- Rien n'est gardé d'une visite à l'autre : chaque ouverture repart avant la clôture.
- Les appels au serveur ne sont interceptés que pendant l'affichage du proto, pour ne pas servir ses données aux autres.
