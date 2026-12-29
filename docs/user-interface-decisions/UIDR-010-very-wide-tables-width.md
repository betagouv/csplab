---
status: proposé
date: 2026-12-17
decision-makers:
  - Lucas Poulain
  - Sofian Thibaut
amends: UIDR-005
---

# UIDR-010 : Une largeur pour les tableaux très larges

## Contexte et problème

Quelle largeur choisir pour une page dont le tableau dépasse la largeur des tableaux denses de l'[UIDR-005](UIDR-005-page-content-width.md) ?

Un tableau qui défile dans sa zone cache une partie de ses colonnes à la personne qui le parcourt.

## Décision

L'UIDR-005 compte un quatrième type de contenu : les tableaux très larges, dont la largeur maximale est comprise entre celle des tableaux denses et toute la largeur.

## Conséquences

- Une personne parcourt un tableau très large sans défilement horizontal sur un grand écran.
- Une page dont le tableau dépasse la largeur des tableaux denses emploie cette largeur intermédiaire.

## Confirmation

Le relecteur d'une PR vérifie à la main la largeur choisie pour une page qui affiche un tableau.
