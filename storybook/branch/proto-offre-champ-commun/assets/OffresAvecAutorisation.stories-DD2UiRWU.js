import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{n as t,t as n}from"./AtsApp-PVt-tKNQ.js";function r(e,t=`sur_place`){return r=>({components:{AtsApp:n},setup:()=>({args:r,depart:e,placement:t}),template:`<AtsApp :depart="depart" :placement="placement" :authorization-mark="args.authorizationMark" :approval-placement="args.approvalPlacement" />`})}var i,a,o,s,c,l,u,d,f,p,m;function h(){return(h=e((()=>{t(),i={title:`Prototypes/Offres avec autorisation`,id:`prototypes-offre-autorisation`,parameters:{layout:`fullscreen`,docs:{description:{component:`Organisme avec un circuit d'autorisation : Bureau recrutement et Bureau budget, en parallèle. Le compte connecté, Camille Moreau, est aussi valideuse du Bureau recrutement. Les champs nécessaires à la demande restent dans leurs étapes, marqués « Pour l'autorisation ». Hypothèses : NOTES.md.`}}},argTypes:{authorizationMark:{name:`Marque des champs d'autorisation`,control:{type:`inline-radio`,labels:{mention:`Icône et mention grise`,icon:`Icône seule et légende`,badge:`Pastille bleue initiale`}},options:[`mention`,`icon`,`badge`]},approvalPlacement:{name:`Suivi d'autorisation (page offre)`,control:{type:`inline-radio`,labels:{sidebar:`Colonne latérale et alerte d'action`,top:`Encadré complet en tête de page`}},options:[`sidebar`,`top`]}},args:{authorizationMark:`mention`,approvalPlacement:`sidebar`}},a={name:`1. Mes offres d'emploi`,render:r({nom:`offres`})},o={name:`2. Créer une offre`,render:r({nom:`creation`})},s={name:`3. Brouillon à compléter`,render:r({nom:`rediger`,id:`OFF-2026-0151`})},c={name:`4. Prête pour la demande d'autorisation`,render:r({nom:`offre`,id:`OFF-2026-0145`})},l={name:`5. En attente — vue du demandeur`,render:r({nom:`offre`,id:`OFF-2026-0148`})},u={name:`6. En attente — vue du valideur`,render:r({nom:`offre`,id:`OFF-2026-0160`})},d={name:`7. Correction demandée`,render:r({nom:`rediger`,id:`OFF-2026-0153`})},f={name:`8. Autorisée — prête à publier`,render:r({nom:`offre`,id:`OFF-2026-0158`})},p={name:`9. Refusée`,render:r({nom:`offre`,id:`OFF-2026-0140`})},m=[`MesOffres`,`Creer`,`Brouillon`,`DemandePossible`,`EnAttente`,`Valideur`,`Correction`,`Autorisee`,`Refusee`],a.parameters={...a.parameters,docs:{...a.parameters?.docs,source:{originalSource:`{
  name: '1. Mes offres d\\'emploi',
  render: story({
    nom: 'offres'
  })
}`,...a.parameters?.docs?.source}}},o.parameters={...o.parameters,docs:{...o.parameters?.docs,source:{originalSource:`{
  name: '2. Créer une offre',
  render: story({
    nom: 'creation'
  })
}`,...o.parameters?.docs?.source}}},s.parameters={...s.parameters,docs:{...s.parameters?.docs,source:{originalSource:`{
  name: '3. Brouillon à compléter',
  render: story({
    nom: 'rediger',
    id: 'OFF-2026-0151'
  })
}`,...s.parameters?.docs?.source}}},c.parameters={...c.parameters,docs:{...c.parameters?.docs,source:{originalSource:`{
  name: '4. Prête pour la demande d\\'autorisation',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0145'
  })
}`,...c.parameters?.docs?.source}}},l.parameters={...l.parameters,docs:{...l.parameters?.docs,source:{originalSource:`{
  name: '5. En attente — vue du demandeur',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0148'
  })
}`,...l.parameters?.docs?.source}}},u.parameters={...u.parameters,docs:{...u.parameters?.docs,source:{originalSource:`{
  name: '6. En attente — vue du valideur',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0160'
  })
}`,...u.parameters?.docs?.source}}},d.parameters={...d.parameters,docs:{...d.parameters?.docs,source:{originalSource:`{
  name: '7. Correction demandée',
  render: story({
    nom: 'rediger',
    id: 'OFF-2026-0153'
  })
}`,...d.parameters?.docs?.source}}},f.parameters={...f.parameters,docs:{...f.parameters?.docs,source:{originalSource:`{
  name: '8. Autorisée — prête à publier',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0158'
  })
}`,...f.parameters?.docs?.source}}},p.parameters={...p.parameters,docs:{...p.parameters?.docs,source:{originalSource:`{
  name: '9. Refusée',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0140'
  })
}`,...p.parameters?.docs?.source}}}})))()}h();export{f as Autorisee,s as Brouillon,d as Correction,o as Creer,c as DemandePossible,l as EnAttente,a as MesOffres,p as Refusee,u as Valideur,m as __namedExportsOrder,i as default};