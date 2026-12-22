import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{M as t,P as n,a as r,j as i,o as a,s as o}from"./blocks-BXzliQz_.js";var s;function c(){return(c=e((()=>{s=`---
status: proposé
date: 2026-12-17
decision-makers:
  - Lucas Poulain
  - Sofian Thibaut
supersedes: UIDR-001
---

# UIDR-009 : Limiter la grille du Storybook au kit d'interface

## Contexte et problème

Selon quelle grille classer les composants dans le Storybook de \`main\` ?

Le kit d'interface, dans \`components/\`, emploie un vocabulaire générique afin de pouvoir servir à d'autres interfaces que l'ATS. Les vues montées par le routeur sont testées avec le serveur simulé ([ADR-012](../architecture-decisions/ADR-012-frontend-testing-strategy.md)), tandis qu'une maquette de vue ou de parcours évolue à chaque itération de design.

## Décision

Le Storybook de \`main\` classe les fondations et les composants du kit en trois niveaux : Fondations, Éléments et Compositions. Les vues et les parcours restent hors du Storybook de \`main\`.

Les composants du kit étant génériques, le classement repose sur le seul niveau de composition, sans axe de portée. Un composant qui emploie le vocabulaire de l'ATS reste dans sa feature, hors du Storybook de \`main\`.

Les titres des stories suivent la forme \`Niveau/Composant\`, par exemple \`Éléments/CspButton\`.

Les maquettes de vues et de parcours sont publiées depuis des branches de prototype via l'aperçu de branche du Storybook ([guide](../guides/storybook_pages.md)).

## Options considérées

1. Garder la grille de l'[UIDR-001](UIDR-001-composition-levels.md) entière : le Storybook de \`main\` inclurait les composants de feature et les écrans, qu'il faudrait maintenir à chaque évolution de l'ATS.
2. Montrer aussi les vues et les parcours dans le Storybook de \`main\` : chaque maquette de parcours demanderait des données simulées et une mise à jour à chaque changement de l'API.
3. Maintenir deux Storybook dans le dépôt (un pour le kit, un pour les maquettes de vues et de parcours, réunis par composition) : cela double la configuration et la publication.
4. Limiter le Storybook de \`main\` au kit et placer les maquettes dans des branches de prototype. C'est l'option retenue.

## Conséquences

- Le Storybook de \`main\` présente un kit réutilisable hors de l'ATS, sans composant métier.
- Un composant du kit est classé directement par niveau, sans choix de portée.
- Une maquette de vue ou de parcours suit le kit de sa branche et est mise à jour par rebase sur \`main\`.

## Confirmation

Le relecteur d'une PR vérifie à la main le titre de chaque story et l'absence de story de feature dans le Storybook de \`main\`.
`})))()}function l(e){return(0,d.jsxs)(d.Fragment,{children:[(0,d.jsx)(a,{title:`Système de design/UIDR/UIDR-009 : Limiter la grille du Storybook au kit d'interface`}),`
`,(0,d.jsx)(r,{children:s})]})}function u(e={}){let{wrapper:n}={...t(),...e.components};return n?(0,d.jsx)(n,{...e,children:(0,d.jsx)(l,{...e})}):l(e)}var d;function f(){return(f=e((()=>{d=n(),i(),o(),c()})))()}f();export{u as default};