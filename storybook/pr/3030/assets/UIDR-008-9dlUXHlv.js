import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{M as t,P as n,a as r,j as i,o as a,s as o}from"./blocks-B_LWLEc6.js";var s;function c(){return(c=e((()=>{s=`---
status: proposé
date: 2026-12-17
decision-makers:
  - Lucas Poulain
  - Sofian Thibaut
supersedes:
  - UIDR-003
  - UIDR-006
---

# UIDR-008 : États d'une zone de données

## Contexte et problème

Que montre une zone de l'interface pendant qu'elle charge ses données, quand le chargement échoue, et quand elle n'a rien à afficher ?

Les données d'une zone, comme un titre, un tableau, une liste ou un panneau, arrivent du serveur après l'affichage de la page. Une requête peut échouer ou ne renvoyer aucun élément. Selon l'[ADR-013](../architecture-decisions/ADR-013-frontend-screen-granularity.md), chaque vue gère ces états pour ses propres requêtes.

## Décision

Toute zone de données comporte quatre états : chargement, erreur, vide et nominal. Ces états ont la même forme dans toute l'application, et leurs libellés emploient le vocabulaire de l'ATS. Le chargement et l'erreur sont annoncés aux technologies d'assistance.

### Chargement

- La zone garde sa place pendant le chargement : le contenu arrive sans déplacer le reste de la page.
- L'indicateur de chargement reproduit la forme et la taille du contenu attendu.
- L'indicateur reste affiché un temps minimum, pour qu'il ne clignote pas quand les données arrivent vite.

### Erreur

- L'erreur remplace uniquement la zone dont le chargement a échoué. La recherche, les filtres et les onglets qui l'entourent restent utilisables.
- L'erreur propose un moyen d'en sortir, choisi selon le contexte : relancer le chargement, revenir en arrière ou changer sa recherche. Ce recours est prévu dès la conception de la zone, en commençant par les cas d'échec les plus courants, comme une coupure réseau.

### État vide

- L'état vide dit ce qui manque et propose l'action qui y remédie, quand elle existe.

## Conséquences

- La page garde sa mise en page à l'arrivée des données, et l'indicateur de chargement reste stable.
- Une personne qui rencontre une erreur garde l'usage du reste de la page et peut en sortir sans recharger le navigateur.
- Les quatre états d'une zone sont conçus et maquettés en même temps que l'état nominal.

## Confirmation

Le relecteur d'une PR vérifie à la main, à l'écran, les quatre états de chaque zone ajoutée ou modifiée, leur annonce aux technologies d'assistance et le moyen de sortir de l'erreur.
`})))()}function l(e){return(0,d.jsxs)(d.Fragment,{children:[(0,d.jsx)(a,{title:`Système de design/UIDR/UIDR-008 : États d'une zone de données`}),`
`,(0,d.jsx)(r,{children:s})]})}function u(e={}){let{wrapper:n}={...t(),...e.components};return n?(0,d.jsx)(n,{...e,children:(0,d.jsx)(l,{...e})}):l(e)}var d;function f(){return(f=e((()=>{d=n(),i(),o(),c()})))()}f();export{u as default};