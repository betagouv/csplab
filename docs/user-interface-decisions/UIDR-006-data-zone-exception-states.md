---
status: accepté
date: 2026-12-17
decision-makers:
  - Lucas Poulain
  - Sofian Thibaut
superseded-by: UIDR-008
---

# UIDR-006 : États d'exception des zones de données

## Contexte et problème

Que montre une zone de données quand son chargement échoue ou qu'elle n'a rien à afficher ?

Une zone qui charge des données peut échouer ou n'avoir aucun élément à présenter. Sans règle commune, ces situations sont traitées au cas par cas d'un écran à l'autre.

## Décision

Toute zone de données comporte quatre états : chargement, erreur, vide et nominal.

- L'état d'erreur remplace le contenu attendu, avec un encombrement comparable, et reste annoncé aux technologies d'assistance.
- L'état vide dit ce qui est absent et, quand une action permet d'y remédier, la propose.
- La forme de ces états est la même dans toute l'application ; seuls les libellés changent, et ils parlent métier.

## Conséquences

- Une maquette ou un écran limité à l'état nominal est incomplet.

## Confirmation

Le relecteur d'une PR vérifie à la main la présence et l'annonce accessible des états d'erreur et vide.
