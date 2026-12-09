---
status: proposé
date: 2026-12-09
decision-makers:
  - Lucas Poulain
  - Sofian Thibaut
---

# ADR-018 : Ranger le code du front par feature

## Contexte et problème

Comment range-t-on le code du front pour trouver au même endroit tout ce qui sert une partie de l'ATS, et voir en revue ce qu'une modification de cette partie touche ailleurs ?

## Décision

On range le code du front par feature : une partie de l'ATS, comme les recrutements, les candidatures ou les messages. On déclare, pour chaque feature, les features qu'elle importe. Le code commun, qui ne sert aucune feature en particulier, comme le kit d'interface, n'importe aucune feature. Seuls le cadre de l'application et le routeur, qui montent les features, les importent toutes.

## Conséquences

- On trouve le code d'une feature dans un seul dossier.
- Une dépendance entre deux features apparaît dans la PR qui l'ajoute, dans la configuration d'ESLint.

## Confirmation

ESLint refuse en erreur un import entre features qui n'est pas déclaré, un cycle entre features, et un import d'une feature depuis le code commun. Le relecteur d'une PR vérifie à la main le dossier d'un nouveau fichier, d'après l'[organisation du front](../conventions/frontend_organisation.md).
