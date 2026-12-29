---
status: accepté
date: 2026-12-17
decision-makers:
  - Lucas Poulain
  - Sofian Thibaut
superseded-by: UIDR-008
---

# UIDR-003 : Stabilité visuelle au chargement

## Contexte et problème

Comment l'interface reste-t-elle stable pendant qu'une zone charge son contenu ?

Le contenu de certaines zones (titre, sous-titre, tableaux, listes) arrive de façon asynchrone. Sans précaution, l'interface saute à l'arrivée des données (décalage de mise en page) et les indicateurs de chargement clignotent d'un écran à l'autre.

## Décision

La stabilité visuelle au chargement est un objectif de premier ordre, traité par conception :

- Espace réservé : une zone asynchrone occupe son emplacement avant l'arrivée de la donnée ; le contenu s'y insère sans déplacer le reste, en fixant des hauteurs minimales à partir de la taille du contenu final.
- Squelettes fidèles : un indicateur de chargement reproduit la forme et la taille du contenu final.
- Durée d'affichage minimale : un squelette reste visible assez longtemps pour éviter le clignotement, y compris quand la donnée arrive vite.

## Conséquences

- La navigation reste sans saut ni clignotement.
- Les états de chargement sont conçus en même temps que l'état nominal.
- Les dimensions réservées doivent suivre l'évolution du contenu réel pour éviter un vide ou un débordement.

## Confirmation

Le relecteur d'une PR vérifie à la main, à l'écran, la stabilité de la zone au chargement.
