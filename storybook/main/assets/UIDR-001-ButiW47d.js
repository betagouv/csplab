import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{M as t,P as n,a as r,j as i,o as a,s as o}from"./blocks-BXzliQz_.js";var s;function c(){return(c=e((()=>{s=`---
status: accepté
date: 2026-12-17
decision-makers:
  - Lucas Poulain
  - Sofian Thibaut
superseded-by: UIDR-009
---

# UIDR-001 : Niveaux de composition et portée des composants

## Contexte et problème

Selon quelle grille classe-t-on les composants du système de design dans le Storybook ?

Les designers et les développeurs de l'équipe nomment un composant, le cherchent et décident de sa place avec la même grille. Le Storybook décrit une échelle de composition, alors que le code est rangé par feature selon [l'organisation du front](../conventions/frontend_organisation.md).

## Décision

On classe les composants selon deux axes.

Le premier axe est le niveau de composition :

- 01 Fondations : les tokens, les palettes, les échelles et les grilles ;
- 02 Éléments : une unité visuelle ou interactive autonome ;
- 03 Compositions : plusieurs éléments assemblés pour un rôle fonctionnel identifiable ;
- 04 Écrans : l'assemblage final d'une vue complète.

Le second axe est la portée, pour les Éléments et les Compositions :

- Générique : réutilisable hors de l'ATS, sans type, vocabulaire ni comportement métier ;
- ATS : propre au recrutement par son nom, ses props, ses types ou son comportement.

Les titres des stories suivent la forme \`NN - Niveau/Portée/Composant\`, par exemple \`02 - Éléments/Générique/Button\`.

## Options considérées

- L'atomic design strict : il compte trop de niveaux et entraîne des arbitrages constants entre atome et molécule.
- Une portée intermédiaire « Domaine recrutement » entre Générique et ATS : les composants partagés servent tous l'ATS, et le classement susciterait des débats sans cas réel.
- Un découpage par feature seul : il suit la propriété du code, mais ne décrit pas l'échelle de composition.
- Une grille calquée sur les dossiers du code : le même mot désignerait une notion technique et une notion du système de design.

## Conséquences

- Le Storybook, le système de design et le code emploient le même vocabulaire.
- La distinction générique / ATS répond au besoin actuel sans figer des frontières métier encore mouvantes.

## Confirmation

La règle ESLint \`no-restricted-imports\` (\`src/web/eslint.config.mjs\`) interdit au kit (\`components/\`) d'importer une feature, \`api/\`, \`stores/\` ou \`app/\`, en erreur. Le relecteur d'une PR vérifie à la main le classement des stories et l'absence de vocabulaire métier dans le kit.
`})))()}function l(e){return(0,d.jsxs)(d.Fragment,{children:[(0,d.jsx)(a,{title:`Système de design/UIDR/UIDR-001 : Niveaux de composition`}),`
`,(0,d.jsx)(r,{children:s})]})}function u(e={}){let{wrapper:n}={...t(),...e.components};return n?(0,d.jsx)(n,{...e,children:(0,d.jsx)(l,{...e})}):l(e)}var d;function f(){return(f=e((()=>{d=n(),i(),o(),c()})))()}f();export{u as default};