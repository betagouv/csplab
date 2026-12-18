import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{n as t,t as n}from"./AtsApp-BvHXal5t.js";function r(e,t){return r=>({components:{AtsApp:n},setup:()=>({args:r,depart:e,connecte:t}),template:`<AtsApp :depart="depart" :connecte="connecte" :validator-entry="args.validatorEntry" :validator-workspace="args.validatorWorkspace" :placement="args.placement" :authorization-mark="args.authorizationMark" :approval-placement="args.approvalPlacement" />`})}var i,a,o,s,c,l,u,d,f,p,m,h,g,_,v,y,b,x;function S(){return(S=e((()=>{t(),i={title:`Prototypes/Offres avec autorisation`,id:`prototypes-offre-autorisation`,parameters:{layout:`fullscreen`,docs:{description:{component:`Organisme avec un circuit d'autorisation : Bureau recrutement et Bureau budget, en parallèle. Stories 1 à 9 : Camille Moreau, qui rédige les offres et valide aussi pour le Bureau recrutement. Stories « Valideur » : Paul Martin (Bureau budget), qui valide les demandes. Hypothèses et décisions : NOTES.md.`}}},argTypes:{validatorEntry:{name:`Entrée côté valideur`,control:{type:`inline-radio`,labels:{sidebar:`Vue dédiée « Autorisations »`,tab:`Onglet « À autoriser »`,filter:`Filtre dans « En préparation »`}},options:[`sidebar`,`tab`,`filter`]},validatorWorkspace:{name:`Poste de décision (valideur)`,control:{type:`inline-radio`,labels:{integrated:`Références du poste sur place`,linked:`Lien vers l'onglet Annonce`}},options:[`integrated`,`linked`]},authorizationMark:{name:`Marque des champs d'autorisation`,control:{type:`inline-radio`,labels:{"lock-only":`Sobre (cadenas seul si verrouillé)`,mention:`Icône et mention grise`,icon:`Icône seule et légende`,badge:`Pastille bleue initiale`}},options:[`lock-only`,`mention`,`icon`,`badge`]},placement:{name:`Placement des champs d'autorisation dans le formulaire`,control:{type:`inline-radio`,labels:{sur_place:`Dans les étapes de l'annonce`,en_tete:`Étape dédiée « Le recrutement à autoriser »`}},options:[`sur_place`,`en_tete`]},approvalPlacement:{name:`Suivi d'autorisation (page offre)`,control:{type:`inline-radio`,labels:{sidebar:`Colonne latérale et onglet dédié`,top:`Onglet dédié seul`}},options:[`sidebar`,`top`]}},args:{validatorEntry:`tab`,validatorWorkspace:`linked`,authorizationMark:`mention`,placement:`sur_place`,approvalPlacement:`sidebar`}},a=`Paul Martin`,o={name:`1. Mes offres d'emploi`,render:r({nom:`offres`})},s={name:`2. Créer une offre`,render:r({nom:`creation`})},c={name:`3. Brouillon à compléter`,render:r({nom:`rediger`,id:`OFF-2026-0151`})},l={name:`4. Prête pour la demande d'autorisation`,render:r({nom:`offre`,id:`OFF-2026-0145`,section:`autorisation`})},u={name:`5. En attente d'autorisation`,render:r({nom:`offre`,id:`OFF-2026-0148`})},d={name:`6. Correction demandée`,render:r({nom:`offre`,id:`OFF-2026-0153`})},f={name:`7. Autorisée, à compléter avant de publier`,render:r({nom:`offre`,id:`OFF-2026-0159`})},p={name:`8. Autorisée, prête à publier`,render:r({nom:`offre`,id:`OFF-2026-0158`})},m={name:`9. Refusée`,render:r({nom:`offre`,id:`OFF-2026-0140`})},h={name:`Valideur 1. Mes demandes à autoriser (onglet)`,render:r({nom:`offres`},a)},g={name:`Valideur 1 bis. File dédiée « Autorisations » (barre latérale)`,args:{validatorEntry:`sidebar`,validatorWorkspace:`integrated`,authorizationMark:`lock-only`},render:r({nom:`autorisations`},a)},_={name:`Valideur 1 ter. Filtre dans « En préparation »`,args:{validatorEntry:`filter`,validatorWorkspace:`integrated`,authorizationMark:`lock-only`},render:r({nom:`offres`},a)},v={name:`Valideur 2. Vérifier une demande (renvoi Annonce)`,render:r({nom:`offre`,id:`OFF-2026-0160`},a)},y={name:`Valideur 2 bis. Vérifier et renseigner les références sur place`,args:{validatorEntry:`sidebar`,validatorWorkspace:`integrated`,authorizationMark:`lock-only`},render:r({nom:`offre`,id:`OFF-2026-0160`,section:`autorisation`},a)},b={name:`7 bis. Autorisée (champs verrouillés sans badges répétés)`,args:{authorizationMark:`lock-only`,placement:`sur_place`},render:r({nom:`rediger`,id:`OFF-2026-0159`})},x=[`MesOffres`,`Creer`,`Brouillon`,`DemandePossible`,`EnAttente`,`Correction`,`AutoriseeACompleter`,`Autorisee`,`Refusee`,`ValideurListe`,`ValideurVueDediee`,`ValideurFiltrePreparation`,`Valideur`,`ValideurPosteIntegre`,`SocleVerrouilleSobre`],o.parameters={...o.parameters,docs:{...o.parameters?.docs,source:{originalSource:`{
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
  name: 'Valideur 1. Mes demandes à autoriser (onglet)',
  render: story({
    nom: 'offres'
  }, VALIDEUR)
}`,...h.parameters?.docs?.source}}},g.parameters={...g.parameters,docs:{...g.parameters?.docs,source:{originalSource:`{
  name: 'Valideur 1 bis. File dédiée « Autorisations » (barre latérale)',
  args: {
    validatorEntry: 'sidebar',
    validatorWorkspace: 'integrated',
    authorizationMark: 'lock-only'
  },
  render: story({
    nom: 'autorisations'
  }, VALIDEUR)
}`,...g.parameters?.docs?.source}}},_.parameters={..._.parameters,docs:{..._.parameters?.docs,source:{originalSource:`{
  name: 'Valideur 1 ter. Filtre dans « En préparation »',
  args: {
    validatorEntry: 'filter',
    validatorWorkspace: 'integrated',
    authorizationMark: 'lock-only'
  },
  render: story({
    nom: 'offres'
  }, VALIDEUR)
}`,..._.parameters?.docs?.source}}},v.parameters={...v.parameters,docs:{...v.parameters?.docs,source:{originalSource:`{
  name: 'Valideur 2. Vérifier une demande (renvoi Annonce)',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0160'
  }, VALIDEUR)
}`,...v.parameters?.docs?.source}}},y.parameters={...y.parameters,docs:{...y.parameters?.docs,source:{originalSource:`{
  name: 'Valideur 2 bis. Vérifier et renseigner les références sur place',
  args: {
    validatorEntry: 'sidebar',
    validatorWorkspace: 'integrated',
    authorizationMark: 'lock-only'
  },
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0160',
    section: 'autorisation'
  }, VALIDEUR)
}`,...y.parameters?.docs?.source}}},b.parameters={...b.parameters,docs:{...b.parameters?.docs,source:{originalSource:`{
  name: '7 bis. Autorisée (champs verrouillés sans badges répétés)',
  args: {
    authorizationMark: 'lock-only',
    placement: 'sur_place'
  },
  render: story({
    nom: 'rediger',
    id: 'OFF-2026-0159'
  })
}`,...b.parameters?.docs?.source}}}})))()}S();export{p as Autorisee,f as AutoriseeACompleter,c as Brouillon,d as Correction,s as Creer,l as DemandePossible,u as EnAttente,o as MesOffres,m as Refusee,b as SocleVerrouilleSobre,v as Valideur,_ as ValideurFiltrePreparation,h as ValideurListe,y as ValideurPosteIntegre,g as ValideurVueDediee,x as __namedExportsOrder,i as default};