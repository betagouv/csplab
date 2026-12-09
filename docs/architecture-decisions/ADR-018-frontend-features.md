---
status: proposé
date: 2026-12-09
decision-makers:
  - Lucas Poulain
  - Sofian Thibaut
---

# ADR-018 : Découper le front en features métier

## Contexte et problème

Comment ranger le code du front pour qu'une personne trouve vite le code d'un domaine métier, et qu'une modification d'un domaine ne casse pas un autre domaine sans qu'on le voie en revue ?

Le front réunit plusieurs domaines métier (recrutements, candidatures, messages, organismes), que des personnes différentes modifient et relisent.

## Décision

On range le code métier du front par feature : un dossier par domaine métier dans `features/`, qui contient ses vues, ses composants, ses composables, ses appels à l'API et ses types.

- Le code sans métier est dans les dossiers racine (`components/`, `composables/`, `utils/`), qui n'importent aucune feature. Seuls l'utilisateur connecté, l'organisme et les documents d'une candidature, que toutes les features lisent, sont dans `api/` et `stores/`.
- Chaque feature déclare les features qu'elle importe, et ce graphe n'a pas de cycle.
- Le kit d'interface (`components/`) ne lit ni l'API ni les données partagées : il reçoit tout par ses props et ses événements.
- Aucun dossier ne regroupe le code métier commun à plusieurs features : la feature qui possède un code l'expose aux autres.

On revoit cette décision si une feature doit importer la plupart des autres, ou si l'espace candidat doit partager des features avec l'ATS.

## Options considérées

1. Ranger le code par nature technique (`views/`, `components/`, `api/` communs à tout le front) : chaque nature a un seul dossier, mais le code d'un domaine est dispersé, et rien ne sépare deux domaines.
2. Ranger le code par feature, avec un dossier `features/shared/` pour le code commun : le code partagé a une place évidente, mais ce dossier accueille du code métier sans propriétaire.
3. Ranger le code par feature, avec des dépendances déclarées et contrôlées, sans dossier partagé. C'est l'option retenue.

## Conséquences

- Le code d'un domaine est dans un seul dossier, et la personne qui relit une PR voit les features qu'elle touche à la liste de ses dossiers.
- Une nouvelle dépendance entre deux features modifie `FEATURE_DEPENDENCIES`, dans le diff de la PR.
- Un code commun à deux features reste dans la feature qui le possède, et l'autre l'importe : la feature propriétaire est parfois difficile à choisir.
- Le kit reste utilisable hors de l'ATS, comme le prévoit la décision de design [« Niveaux de composition et frontières »](../user-interface-decisions/DDR-001-composition-levels.md).

## Confirmation

ESLint refuse, hors des tests, un import qui ne respecte pas `FEATURE_DEPENDENCIES` ou les frontières des dossiers racine et du kit, et la configuration refuse un graphe avec un cycle (`src/web/eslint.config.mjs`). La personne qui relit une PR vérifie le dossier d'un nouveau fichier, d'après l'[organisation du front](../conventions/frontend_organisation.md).
