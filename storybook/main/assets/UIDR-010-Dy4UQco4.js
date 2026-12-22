import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{M as t,P as n,a as r,j as i,o as a,s as o}from"./blocks-BXzliQz_.js";var s;function c(){return(c=e((()=>{s=`---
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
`})))()}function l(e){return(0,d.jsxs)(d.Fragment,{children:[(0,d.jsx)(a,{title:`Système de design/UIDR/UIDR-010 : Une largeur pour les tableaux très larges`}),`
`,(0,d.jsx)(r,{children:s})]})}function u(e={}){let{wrapper:n}={...t(),...e.components};return n?(0,d.jsx)(n,{...e,children:(0,d.jsx)(l,{...e})}):l(e)}var d;function f(){return(f=e((()=>{d=n(),i(),o(),c()})))()}f();export{u as default};