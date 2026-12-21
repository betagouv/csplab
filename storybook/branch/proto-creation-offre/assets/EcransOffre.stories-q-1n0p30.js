import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{n as t,t as n}from"./AtsApp-BpTi1UZp.js";function r(e){return t=>({components:{AtsApp:n},setup:()=>({args:t,startScreen:e}),template:`<AtsApp :depart="startScreen" :with-authorization="false" :stepper-variant="args.stepperVariant" :section-framing="args.sectionFraming" :save-labels="args.saveLabels" />`})}var i,a,o,s,c,l,u,d;function f(){return(f=e((()=>{t(),i={title:`Prototypes/Offre (sans autorisation)/Écrans`,id:`prototypes-offre-ecrans`,parameters:{layout:`fullscreen`,docs:{description:{component:`Parcours complet de création et de gestion d'offre sans circuit d'autorisation (périmètre de janvier), assemblé à partir des compositions isolées et aligné sur les règles métier du 16 décembre.`}}},argTypes:{stepperVariant:{name:`Suivi des étapes`,control:{type:`inline-radio`,labels:{"compact-numbered":`Compact type menu DSFR`,"compact-stacked":`Compact type menu DSFR (précision sous le titre)`,"alice-2ter":`Allégé à barre par partie (2 ter Alice)`,detailed:`Détaillé initial (#2940)`}},options:[`compact-numbered`,`compact-stacked`,`alice-2ter`,`detailed`]},sectionFraming:{name:`Page offre : sections`,control:{type:`inline-radio`,labels:{cards:`Sections encadrées sans arrondi`,dividers:`Filets horizontaux simples`}},options:[`cards`,`dividers`]},saveLabels:{name:`Enregistrement du brouillon`,control:{type:`inline-radio`,labels:{autosave:`À chaque champ (Continuer / Fermer)`,"explicit-save":`À chaque étape (Enregistrer et continuer / quitter)`}},options:[`autosave`,`explicit-save`]}},args:{stepperVariant:`compact-numbered`,sectionFraming:`cards`,saveLabels:`explicit-save`}},a={name:`1. Liste des offres et bloc À faire`,render:r({nom:`offres`})},o={name:`2. Formulaire : Le poste (étape 1)`,render:r({nom:`rediger`,id:`OFF-2026-0151`,etape:1})},s={name:`3. Formulaire : Environnement de travail (étape 4)`,render:r({nom:`rediger`,id:`OFF-2026-0151`,etape:4})},c={name:`4. Formulaire : Mode de candidature (étape 5)`,render:r({nom:`rediger`,id:`OFF-2026-0151`,etape:5})},l={name:`5. Formulaire : Aperçu et publication`,render:r({nom:`rediger`,id:`OFF-2026-0158`,etape:10})},u={name:`6. Page de lecture et modification d'une offre`,render:r({nom:`offre`,id:`OFF-2026-0158`})},d=[`ListeOffres`,`FormulaireBrouillon`,`FormulaireEnvironnement`,`FormulaireMode`,`ApercuPublication`,`PageOffre`],a.parameters={...a.parameters,docs:{...a.parameters?.docs,source:{originalSource:`{
  name: '1. Liste des offres et bloc À faire',
  render: fullFlowStory({
    nom: 'offres'
  })
}`,...a.parameters?.docs?.source}}},o.parameters={...o.parameters,docs:{...o.parameters?.docs,source:{originalSource:`{
  name: '2. Formulaire : Le poste (étape 1)',
  render: fullFlowStory({
    nom: 'rediger',
    id: 'OFF-2026-0151',
    etape: 1
  })
}`,...o.parameters?.docs?.source}}},s.parameters={...s.parameters,docs:{...s.parameters?.docs,source:{originalSource:`{
  name: '3. Formulaire : Environnement de travail (étape 4)',
  render: fullFlowStory({
    nom: 'rediger',
    id: 'OFF-2026-0151',
    etape: 4
  })
}`,...s.parameters?.docs?.source}}},c.parameters={...c.parameters,docs:{...c.parameters?.docs,source:{originalSource:`{
  name: '4. Formulaire : Mode de candidature (étape 5)',
  render: fullFlowStory({
    nom: 'rediger',
    id: 'OFF-2026-0151',
    etape: 5
  })
}`,...c.parameters?.docs?.source}}},l.parameters={...l.parameters,docs:{...l.parameters?.docs,source:{originalSource:`{
  name: '5. Formulaire : Aperçu et publication',
  render: fullFlowStory({
    nom: 'rediger',
    id: 'OFF-2026-0158',
    etape: 10
  })
}`,...l.parameters?.docs?.source}}},u.parameters={...u.parameters,docs:{...u.parameters?.docs,source:{originalSource:`{
  name: '6. Page de lecture et modification d\\'une offre',
  render: fullFlowStory({
    nom: 'offre',
    id: 'OFF-2026-0158'
  })
}`,...u.parameters?.docs?.source}}}})))()}f();export{l as ApercuPublication,o as FormulaireBrouillon,s as FormulaireEnvironnement,c as FormulaireMode,a as ListeOffres,u as PageOffre,d as __namedExportsOrder,i as default};