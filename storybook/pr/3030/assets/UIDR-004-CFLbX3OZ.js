import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{M as t,P as n,a as r,j as i,o as a,s as o}from"./blocks-B_LWLEc6.js";var s;function c(){return(c=e((()=>{s=`---
status: accepté
date: 2026-12-17
decision-makers:
  - Lucas Poulain
  - Sofian Thibaut
---

# UIDR-004 : Mouvement réglé par rôle

## Contexte et problème

Comment régler les transitions et les animations de l'interface ?

Le DSFR, sur lequel repose le kit, emploie très peu de transitions. Une personne peut demander à son système un mouvement réduit.

## Décision

Le mouvement de l'interface signale un changement d'état ou une continuité : le survol, l'ouverture d'un menu, d'un dialogue ou d'un panneau, le dépôt d'une carte du kanban. Chaque rôle d'interface a son propre mouvement, sur le même principe que [« Un seul dessin par rôle »](UIDR-007-one-design-per-role.md).

Quand le système demande un mouvement réduit, l'interface coupe les animations et les transitions, sauf deux :

- le contour de la carte déposée, qui montre où la carte est arrivée ;
- le balayage qui ferme une notification, qui suit le geste de la personne.

## Conséquences

- Les changements d'état et les déplacements restent plus lisibles qu'avec les seules transitions du DSFR.
- Une personne qui demande un mouvement réduit garde les deux repères qui montrent un résultat ou suivent son geste.

## Confirmation

Le relecteur d'une PR vérifie à la main, à l'écran, le mouvement d'un composant animé, avec et sans mouvement réduit.
`})))()}function l(e){return(0,d.jsxs)(d.Fragment,{children:[(0,d.jsx)(a,{title:`Système de design/UIDR/UIDR-004 : Mouvement réglé par rôle`}),`
`,(0,d.jsx)(r,{children:s})]})}function u(e={}){let{wrapper:n}={...t(),...e.components};return n?(0,d.jsx)(n,{...e,children:(0,d.jsx)(l,{...e})}):l(e)}var d;function f(){return(f=e((()=>{d=n(),i(),o(),c()})))()}f();export{u as default};