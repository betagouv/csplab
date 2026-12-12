import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{M as t,P as n,a as r,j as i,o as a,s as o}from"./blocks-BXzliQz_.js";var s;function c(){return(c=e((()=>{s=`---
status: accepté
date: 2026-12-04
decision-makers:
  - Lucas Poulain
  - Sofian Thibaut
---

# DDR-006 : États d'exception des zones de données

## Contexte

Une zone qui charge des données peut échouer ou n'avoir rien à afficher. Ces
situations étaient traitées au cas par cas : un texte brut ici, rien du tout
là.

## Décision

Une zone de données se conçoit avec ses quatre états : chargement, erreur,
vide, nominal.

- L'erreur s'affiche à l'endroit où le contenu était attendu, avec un
  encombrement comparable, et est annoncée aux technologies d'assistance.
- L'état vide dit ce qui est absent et, quand une action permet d'y remédier,
  la propose.
- La forme de ces états est la même dans toute l'application ; seuls les
  libellés changent, et ils parlent métier.

## Conséquences

- Une maquette ou un écran qui ne prévoit que l'état nominal est incomplet.
`})))()}function l(e){return(0,d.jsxs)(d.Fragment,{children:[(0,d.jsx)(a,{title:`Système de design/DDR/DDR-006 : États d'exception des zones de données`}),`
`,(0,d.jsx)(r,{children:s})]})}function u(e={}){let{wrapper:n}={...t(),...e.components};return n?(0,d.jsx)(n,{...e,children:(0,d.jsx)(l,{...e})}):l(e)}var d;function f(){return(f=e((()=>{d=n(),i(),o(),c()})))()}f();export{u as default};