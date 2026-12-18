import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{O as t,m as n}from"./iframe-BGij-xHU.js";import{n as r,t as i}from"./AtsApp-CyC34Rsa.js";function a(e,n){return r=>({components:{AtsApp:i},setup(){return{args:r,initialScreen:t(()=>typeof e==`function`?e(r):e),connecte:n}},template:`<AtsApp :key="args.validatorEntry" :depart="initialScreen" :connecte="connecte" :validator-entry="args.validatorEntry" :validator-workspace="args.validatorWorkspace" :placement="args.placement" :authorization-mark="args.authorizationMark" :approval-placement="args.approvalPlacement" />`})}var o,s,c,l,u,d,f,p,m,h,g,_,v;function y(){return(y=e((()=>{n(),r(),o={title:`Prototypes/Offre (avec autorisation)/Écrans`,id:`prototypes-offre-autorisation`,parameters:{layout:`fullscreen`,docs:{description:{component:`Parcours assemblé avec circuit d'autorisation (Bureau recrutement et Bureau budget en parallèle). Les variantes d'exploration (entrée valideur, saisie des références sur place, signalement des champs verrouillés) se basculent depuis les Controls Storybook.`}}},argTypes:{validatorEntry:{name:`Entrée côté valideur`,control:{type:`inline-radio`,labels:{sidebar:`Vue dédiée « Autorisations »`,tab:`Onglet « À autoriser »`,filter:`Filtre dans « En préparation »`}},options:[`sidebar`,`tab`,`filter`]},validatorWorkspace:{name:`Poste de décision (valideur)`,control:{type:`inline-radio`,labels:{integrated:`Références du poste sur place`,linked:`Lien vers l'onglet Annonce`}},options:[`integrated`,`linked`]},authorizationMark:{name:`Marque des champs d'autorisation`,control:{type:`inline-radio`,labels:{"lock-only":`Sobre (cadenas seul si verrouillé)`,mention:`Icône et mention grise`,icon:`Icône seule et légende`,badge:`Pastille bleue initiale`}},options:[`lock-only`,`mention`,`icon`,`badge`]},placement:{name:`Placement des champs d'autorisation dans le formulaire`,control:{type:`inline-radio`,labels:{sur_place:`Dans les étapes de l'annonce`,en_tete:`Étape dédiée « Le recrutement à autoriser »`}},options:[`sur_place`,`en_tete`]},approvalPlacement:{name:`Suivi d'autorisation (page offre)`,control:{type:`inline-radio`,labels:{sidebar:`Colonne latérale et onglet dédié`,top:`Onglet dédié seul`}},options:[`sidebar`,`top`]}},args:{validatorEntry:`sidebar`,validatorWorkspace:`integrated`,authorizationMark:`lock-only`,placement:`sur_place`,approvalPlacement:`sidebar`}},s=`Paul Martin`,c={name:`1. Mes offres d'emploi`,render:a({nom:`offres`})},l={name:`2. Formulaire : brouillon à compléter`,render:a({nom:`rediger`,id:`OFF-2026-0151`})},u={name:`3. Demande prête à envoyer`,render:a({nom:`offre`,id:`OFF-2026-0145`,section:`autorisation`})},d={name:`4. En attente d'autorisation (demandeur)`,render:a({nom:`offre`,id:`OFF-2026-0148`})},f={name:`5. Correction demandée`,render:a({nom:`offre`,id:`OFF-2026-0153`})},p={name:`6. Autorisée, à compléter avant de publier`,render:a({nom:`rediger`,id:`OFF-2026-0159`})},m={name:`7. Autorisée, prête à publier`,render:a({nom:`offre`,id:`OFF-2026-0158`})},h={name:`8. Refusée`,render:a({nom:`offre`,id:`OFF-2026-0140`})},g={name:`9. Valideur : file des demandes à autoriser`,render:a(e=>e.validatorEntry===`sidebar`?{nom:`autorisations`}:{nom:`offres`},s)},_={name:`10. Valideur : examiner une demande et décider`,render:a({nom:`offre`,id:`OFF-2026-0160`,section:`autorisation`},s)},v=[`MesOffres`,`Brouillon`,`DemandePossible`,`EnAttente`,`Correction`,`AutoriseeACompleter`,`Autorisee`,`Refusee`,`ValideurListe`,`Valideur`],c.parameters={...c.parameters,docs:{...c.parameters?.docs,source:{originalSource:`{
  name: '1. Mes offres d\\'emploi',
  render: story({
    nom: 'offres'
  })
}`,...c.parameters?.docs?.source}}},l.parameters={...l.parameters,docs:{...l.parameters?.docs,source:{originalSource:`{
  name: '2. Formulaire : brouillon à compléter',
  render: story({
    nom: 'rediger',
    id: 'OFF-2026-0151'
  })
}`,...l.parameters?.docs?.source}}},u.parameters={...u.parameters,docs:{...u.parameters?.docs,source:{originalSource:`{
  name: '3. Demande prête à envoyer',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0145',
    section: 'autorisation'
  })
}`,...u.parameters?.docs?.source}}},d.parameters={...d.parameters,docs:{...d.parameters?.docs,source:{originalSource:`{
  name: '4. En attente d\\'autorisation (demandeur)',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0148'
  })
}`,...d.parameters?.docs?.source}}},f.parameters={...f.parameters,docs:{...f.parameters?.docs,source:{originalSource:`{
  name: '5. Correction demandée',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0153'
  })
}`,...f.parameters?.docs?.source}}},p.parameters={...p.parameters,docs:{...p.parameters?.docs,source:{originalSource:`{
  name: '6. Autorisée, à compléter avant de publier',
  render: story({
    nom: 'rediger',
    id: 'OFF-2026-0159'
  })
}`,...p.parameters?.docs?.source}}},m.parameters={...m.parameters,docs:{...m.parameters?.docs,source:{originalSource:`{
  name: '7. Autorisée, prête à publier',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0158'
  })
}`,...m.parameters?.docs?.source}}},h.parameters={...h.parameters,docs:{...h.parameters?.docs,source:{originalSource:`{
  name: '8. Refusée',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0140'
  })
}`,...h.parameters?.docs?.source}}},g.parameters={...g.parameters,docs:{...g.parameters?.docs,source:{originalSource:`{
  name: '9. Valideur : file des demandes à autoriser',
  render: story(args => args.validatorEntry === 'sidebar' ? {
    nom: 'autorisations'
  } : {
    nom: 'offres'
  }, VALIDEUR)
}`,...g.parameters?.docs?.source}}},_.parameters={..._.parameters,docs:{..._.parameters?.docs,source:{originalSource:`{
  name: '10. Valideur : examiner une demande et décider',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0160',
    section: 'autorisation'
  }, VALIDEUR)
}`,..._.parameters?.docs?.source}}}})))()}y();export{m as Autorisee,p as AutoriseeACompleter,l as Brouillon,f as Correction,u as DemandePossible,d as EnAttente,c as MesOffres,h as Refusee,_ as Valideur,g as ValideurListe,v as __namedExportsOrder,o as default};