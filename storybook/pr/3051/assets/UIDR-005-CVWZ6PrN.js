import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{M as t,P as n,a as r,j as i,o as a,s as o}from"./blocks-x9wrXYdR.js";var s;function c(){return(c=e((()=>{s=`---
status: accepté
date: 2026-12-17
decision-makers:
  - Lucas Poulain
  - Sofian Thibaut
amended-by: UIDR-010
---

# UIDR-005 : Largeur de contenu des pages

## Contexte et problème

Quelle largeur le contenu d'une page occupe-t-il ?

Une ligne de texte trop longue nuit à la lecture, alors qu'un tableau dense a besoin de place pour ses colonnes. La place laissée au contenu d'une page change avec la taille de l'écran et avec la barre latérale de l'application.

## Décision

La largeur maximale du contenu d'une page dépend de son type de contenu :

- une largeur réduite pour la lecture (contenus de gestion, formulaires et listes) ;
- la largeur par défaut pour les tableaux denses à plusieurs colonnes ;
- toute la largeur pour les surfaces qui défilent dans leur propre zone, comme le kanban.

La mise en page réagit à la place dont dispose le contenu de la page. Quand la place manque, une colonne latérale, comme une colonne secondaire ou un encart, passe sous le contenu principal.

Les mises en page à plusieurs colonnes sont décrites par régions (contenu principal et colonne secondaire), sans grille à colonnes numérotées.

Un composant plus large que le contenu de la page, comme un tableau, défile dans sa propre zone, et la page garde sa largeur.

## Conséquences

- Le texte garde une longueur de ligne lisible sur grand écran, et un tableau dense dispose de la place de ses colonnes.
- Une page se réorganise de la même façon, que la place manque à cause de l'écran ou de la barre latérale.
- Chaque nouvelle page déclare sa largeur d'après son contenu.

## Confirmation

Le relecteur d'une PR vérifie à la main la largeur choisie pour une page, et la page à l'écran quand la place diminue.
`})))()}function l(e){return(0,d.jsxs)(d.Fragment,{children:[(0,d.jsx)(a,{title:`Système de design/UIDR/UIDR-005 : Largeur de contenu des pages`}),`
`,(0,d.jsx)(r,{children:s})]})}function u(e={}){let{wrapper:n}={...t(),...e.components};return n?(0,d.jsx)(n,{...e,children:(0,d.jsx)(l,{...e})}):l(e)}var d;function f(){return(f=e((()=>{d=n(),i(),o(),c()})))()}f();export{u as default};