import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{n as t,t as n}from"./AtsApp-DpI-m55t.js";function r(e,t){return r=>({components:{AtsApp:n},setup:()=>({args:r,depart:e,connecte:t}),template:`<AtsApp :depart="depart" :connecte="connecte" :authorization-mark="args.authorizationMark" :approval-placement="args.approvalPlacement" />`})}var i,a,o,s,c,l,u,d,f,p,m,h,g,_;function v(){return(v=e((()=>{t(),i={title:`Prototypes/Offres avec autorisation`,id:`prototypes-offre-autorisation`,parameters:{layout:`fullscreen`,docs:{description:{component:`Organisme avec un circuit d'autorisation : Bureau recrutement et Bureau budget, en parallèle. Stories 1 à 9 : Camille Moreau, qui rédige les offres et valide aussi pour le Bureau recrutement. Stories « Valideur » : Paul Martin (Bureau budget), qui valide les demandes. Hypothèses et décisions : NOTES.md.`}}},argTypes:{authorizationMark:{name:`Marque des champs d'autorisation`,control:{type:`inline-radio`,labels:{mention:`Icône et mention grise`,icon:`Icône seule et légende`,badge:`Pastille bleue initiale`}},options:[`mention`,`icon`,`badge`]},approvalPlacement:{name:`Suivi d'autorisation (page offre)`,control:{type:`inline-radio`,labels:{sidebar:`Colonne latérale et onglet dédié`,top:`Onglet dédié seul`}},options:[`sidebar`,`top`]}},args:{authorizationMark:`mention`,approvalPlacement:`sidebar`}},a=`Paul Martin`,o={name:`1. Mes offres d'emploi`,render:r({nom:`offres`})},s={name:`2. Créer une offre`,render:r({nom:`creation`})},c={name:`3. Brouillon à compléter`,render:r({nom:`rediger`,id:`OFF-2026-0151`})},l={name:`4. Prête pour la demande d'autorisation`,render:r({nom:`offre`,id:`OFF-2026-0145`,section:`autorisation`})},u={name:`5. En attente d'autorisation`,render:r({nom:`offre`,id:`OFF-2026-0148`})},d={name:`6. Correction demandée`,render:r({nom:`offre`,id:`OFF-2026-0153`})},f={name:`7. Autorisée, à compléter avant de publier`,render:r({nom:`offre`,id:`OFF-2026-0159`})},p={name:`8. Autorisée, prête à publier`,render:r({nom:`offre`,id:`OFF-2026-0158`})},m={name:`9. Refusée`,render:r({nom:`offre`,id:`OFF-2026-0140`})},h={name:`Valideur 1. Mes demandes à autoriser`,render:r({nom:`offres`},a)},g={name:`Valideur 2. Vérifier une demande`,render:r({nom:`offre`,id:`OFF-2026-0160`},a)},_=[`MesOffres`,`Creer`,`Brouillon`,`DemandePossible`,`EnAttente`,`Correction`,`AutoriseeACompleter`,`Autorisee`,`Refusee`,`ValideurListe`,`Valideur`],o.parameters={...o.parameters,docs:{...o.parameters?.docs,source:{originalSource:`{
  name: '1. Mes offres d\\'emploi',
  render: story({
    nom: 'offres'
  })
}`,...o.parameters?.docs?.source}}},s.parameters={...s.parameters,docs:{...s.parameters?.docs,source:{originalSource:`{
  name: '2. Créer une offre',
  render: story({
    nom: 'creation'
  })
}`,...s.parameters?.docs?.source}}},c.parameters={...c.parameters,docs:{...c.parameters?.docs,source:{originalSource:`{
  name: '3. Brouillon à compléter',
  render: story({
    nom: 'rediger',
    id: 'OFF-2026-0151'
  })
}`,...c.parameters?.docs?.source}}},l.parameters={...l.parameters,docs:{...l.parameters?.docs,source:{originalSource:`{
  name: '4. Prête pour la demande d\\'autorisation',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0145',
    section: 'autorisation'
  })
}`,...l.parameters?.docs?.source}}},u.parameters={...u.parameters,docs:{...u.parameters?.docs,source:{originalSource:`{
  name: '5. En attente d\\'autorisation',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0148'
  })
}`,...u.parameters?.docs?.source}}},d.parameters={...d.parameters,docs:{...d.parameters?.docs,source:{originalSource:`{
  name: '6. Correction demandée',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0153'
  })
}`,...d.parameters?.docs?.source}}},f.parameters={...f.parameters,docs:{...f.parameters?.docs,source:{originalSource:`{
  name: '7. Autorisée, à compléter avant de publier',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0159'
  })
}`,...f.parameters?.docs?.source}}},p.parameters={...p.parameters,docs:{...p.parameters?.docs,source:{originalSource:`{
  name: '8. Autorisée, prête à publier',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0158'
  })
}`,...p.parameters?.docs?.source}}},m.parameters={...m.parameters,docs:{...m.parameters?.docs,source:{originalSource:`{
  name: '9. Refusée',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0140'
  })
}`,...m.parameters?.docs?.source}}},h.parameters={...h.parameters,docs:{...h.parameters?.docs,source:{originalSource:`{
  name: 'Valideur 1. Mes demandes à autoriser',
  render: story({
    nom: 'offres'
  }, VALIDEUR)
}`,...h.parameters?.docs?.source}}},g.parameters={...g.parameters,docs:{...g.parameters?.docs,source:{originalSource:`{
  name: 'Valideur 2. Vérifier une demande',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0160'
  }, VALIDEUR)
}`,...g.parameters?.docs?.source}}}})))()}v();export{p as Autorisee,f as AutoriseeACompleter,c as Brouillon,d as Correction,s as Creer,l as DemandePossible,u as EnAttente,o as MesOffres,m as Refusee,g as Valideur,h as ValideurListe,_ as __namedExportsOrder,i as default};