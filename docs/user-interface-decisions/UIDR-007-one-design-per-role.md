---
status: accepté
date: 2026-12-17
decision-makers:
  - Lucas Poulain
  - Sofian Thibaut
---

# UIDR-007 : Un seul dessin par rôle

## Contexte et problème

Comment garantir qu'un même type d'élément garde le même rendu d'un composant à l'autre ?

Si chaque composant définit ses propres valeurs de style, un même type d'élément (champ de formulaire, bloc encadré, filet) finit par varier d'un écran à l'autre. Modifier ce rendu oblige ensuite à retrouver et éditer chaque composant séparément.

## Décision

L'interface repose sur des rôles : un rôle désigne un type d'élément partagé par plusieurs composants, comme un champ de formulaire, un bloc encadré ou un filet intérieur.

Tous les composants qui partagent un rôle emploient le même dessin. Le nommage des variables CSS associées est décrit dans la section « Variables CSS » des [conventions de code du front](../conventions/frontend_code.md).

Tout écart par rapport au dessin d'un rôle est un choix de design explicite, arbitré avec des captures des composants concernés.

## Conséquences

- Modifier le dessin d'un rôle à un seul endroit met à jour tous les composants qui l'utilisent.
- Un nouveau composant reprend le dessin d'un rôle existant avant d'en créer un autre.

## Confirmation

`styles/csp-variables.test.ts` vérifie dans `mise run front:test` (en erreur) que chaque variable `--csp-*` est déclarée et qu'aucun composant ne redéclare une variable de `styles/csp-variables.css`. La règle ESLint `csplab/no-raw-style-value` (`src/web/eslint/no-raw-style-value.mjs`) signale en avertissement une taille de police, une graisse ou un rayon écrits en valeur hors de `styles/`. Le relecteur d'une PR vérifie à la main que chaque rôle garde un seul dessin.
