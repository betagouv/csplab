import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{i as t,n,r,t as i}from"./EspaceSuivi-BLX8EhfV.js";var a,o,s,c,l,u,d,f,p,m,h;function g(){return(g=e((()=>{t(),n(),a={title:`Prototypes/Espace candidat/Téléphone`,component:i,decorators:[(e,t)=>({components:{story:e,BasculeBarre:r},setup:()=>({storyId:t.id}),template:`<BasculeBarre :story-id="storyId" /><story />`})],parameters:{layout:`fullscreen`,viewport:{options:{telephone:{name:`Téléphone (maquettes)`,styles:{width:`390px`,height:`844px`},type:`mobile`}}},docs:{description:{component:`Espace candidat sur téléphone (390 × 844, taille des maquettes) : mêmes parcours que sur ordinateur, candidature en pleine page. Données fictives, remises à zéro à chaque ouverture. Voir NOTES.md.`}}},globals:{viewport:{value:`telephone`,isRotated:!1}},argTypes:{candidature:{control:!1},conversation:{control:!1},onglet:{control:!1},connecte:{control:!1},depart:{control:!1},modeCandidature:{control:`inline-radio`,options:[`plateforme`,`site`,`mail`]}}},o={name:`Proto complet`,args:{connecte:!1}},s={name:`Offre — postuler sur la plateforme`,args:{connecte:!1,depart:`offre`,modeCandidature:`plateforme`}},c={name:`Offre — postuler sur un site tiers`,args:{connecte:!1,depart:`offre`,modeCandidature:`site`}},l={name:`Offre — postuler par mail`,args:{connecte:!1,depart:`offre`,modeCandidature:`mail`}},u={name:`Suivi des opportunités`},d={name:`Candidature — Offre`,args:{candidature:`instructeur-gironde`,onglet:`offre`}},f={name:`Candidature — Documents`,args:{candidature:`instructeur-gironde`,onglet:`documents`}},p={name:`Candidature — Messages`,args:{candidature:`instructeur-gironde`,onglet:`messages`}},m={name:`Conversation non lue`,args:{candidature:`instructeur-gironde`,conversation:`entretien`}},h=[`ProtoComplet`,`OffrePlateforme`,`OffreSiteTiers`,`OffreMail`,`Suivi`,`CandidatureOffre`,`CandidatureDocuments`,`CandidatureMessages`,`Conversation`],o.parameters={...o.parameters,docs:{...o.parameters?.docs,source:{originalSource:`{
  name: 'Proto complet',
  args: {
    connecte: false
  }
}`,...o.parameters?.docs?.source}}},s.parameters={...s.parameters,docs:{...s.parameters?.docs,source:{originalSource:`{
  name: 'Offre — postuler sur la plateforme',
  args: {
    connecte: false,
    depart: 'offre',
    modeCandidature: 'plateforme'
  }
}`,...s.parameters?.docs?.source}}},c.parameters={...c.parameters,docs:{...c.parameters?.docs,source:{originalSource:`{
  name: 'Offre — postuler sur un site tiers',
  args: {
    connecte: false,
    depart: 'offre',
    modeCandidature: 'site'
  }
}`,...c.parameters?.docs?.source}}},l.parameters={...l.parameters,docs:{...l.parameters?.docs,source:{originalSource:`{
  name: 'Offre — postuler par mail',
  args: {
    connecte: false,
    depart: 'offre',
    modeCandidature: 'mail'
  }
}`,...l.parameters?.docs?.source}}},u.parameters={...u.parameters,docs:{...u.parameters?.docs,source:{originalSource:`{
  name: 'Suivi des opportunités'
}`,...u.parameters?.docs?.source}}},d.parameters={...d.parameters,docs:{...d.parameters?.docs,source:{originalSource:`{
  name: 'Candidature — Offre',
  args: {
    candidature: 'instructeur-gironde',
    onglet: 'offre'
  }
}`,...d.parameters?.docs?.source}}},f.parameters={...f.parameters,docs:{...f.parameters?.docs,source:{originalSource:`{
  name: 'Candidature — Documents',
  args: {
    candidature: 'instructeur-gironde',
    onglet: 'documents'
  }
}`,...f.parameters?.docs?.source}}},p.parameters={...p.parameters,docs:{...p.parameters?.docs,source:{originalSource:`{
  name: 'Candidature — Messages',
  args: {
    candidature: 'instructeur-gironde',
    onglet: 'messages'
  }
}`,...p.parameters?.docs?.source}}},m.parameters={...m.parameters,docs:{...m.parameters?.docs,source:{originalSource:`{
  name: 'Conversation non lue',
  args: {
    candidature: 'instructeur-gironde',
    conversation: 'entretien'
  }
}`,...m.parameters?.docs?.source}}}})))()}g();export{f as CandidatureDocuments,p as CandidatureMessages,d as CandidatureOffre,m as Conversation,l as OffreMail,s as OffrePlateforme,c as OffreSiteTiers,o as ProtoComplet,u as Suivi,h as __namedExportsOrder,a as default};