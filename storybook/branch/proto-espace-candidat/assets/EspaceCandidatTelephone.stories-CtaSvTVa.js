import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{n as t,t as n}from"./EspaceSuivi-CIkDCrJ7.js";var r,i,a,o,s,c,l,u,d,f,p;function m(){return(m=e((()=>{t(),r={title:`Prototypes/Espace candidat/Téléphone`,component:n,parameters:{layout:`fullscreen`,viewport:{options:{telephone:{name:`Téléphone (maquettes)`,styles:{width:`390px`,height:`844px`},type:`mobile`}}},docs:{description:{component:`Espace candidat sur téléphone (390 × 844, taille des maquettes) : mêmes parcours que sur ordinateur, candidature en pleine page. Données fictives, remises à zéro à chaque ouverture. Voir NOTES.md.`}}},globals:{viewport:{value:`telephone`,isRotated:!1}},argTypes:{candidature:{control:!1},conversation:{control:!1},onglet:{control:!1},connecte:{control:!1},depart:{control:!1},modeCandidature:{control:`inline-radio`,options:[`plateforme`,`site`,`mail`]}}},i={name:`Proto complet`,args:{connecte:!1}},a={name:`Offre — postuler sur la plateforme`,args:{connecte:!1,depart:`offre`,modeCandidature:`plateforme`}},o={name:`Offre — postuler sur un site tiers`,args:{connecte:!1,depart:`offre`,modeCandidature:`site`}},s={name:`Offre — postuler par mail`,args:{connecte:!1,depart:`offre`,modeCandidature:`mail`}},c={name:`Suivi des opportunités`},l={name:`Candidature — Offre`,args:{candidature:`instructeur-gironde`,onglet:`offre`}},u={name:`Candidature — Documents`,args:{candidature:`instructeur-gironde`,onglet:`documents`}},d={name:`Candidature — Messages`,args:{candidature:`instructeur-gironde`,onglet:`messages`}},f={name:`Conversation non lue`,args:{candidature:`instructeur-gironde`,conversation:`entretien`}},p=[`ProtoComplet`,`OffrePlateforme`,`OffreSiteTiers`,`OffreMail`,`Suivi`,`CandidatureOffre`,`CandidatureDocuments`,`CandidatureMessages`,`Conversation`],i.parameters={...i.parameters,docs:{...i.parameters?.docs,source:{originalSource:`{
  name: 'Proto complet',
  args: {
    connecte: false
  }
}`,...i.parameters?.docs?.source}}},a.parameters={...a.parameters,docs:{...a.parameters?.docs,source:{originalSource:`{
  name: 'Offre — postuler sur la plateforme',
  args: {
    connecte: false,
    depart: 'offre',
    modeCandidature: 'plateforme'
  }
}`,...a.parameters?.docs?.source}}},o.parameters={...o.parameters,docs:{...o.parameters?.docs,source:{originalSource:`{
  name: 'Offre — postuler sur un site tiers',
  args: {
    connecte: false,
    depart: 'offre',
    modeCandidature: 'site'
  }
}`,...o.parameters?.docs?.source}}},s.parameters={...s.parameters,docs:{...s.parameters?.docs,source:{originalSource:`{
  name: 'Offre — postuler par mail',
  args: {
    connecte: false,
    depart: 'offre',
    modeCandidature: 'mail'
  }
}`,...s.parameters?.docs?.source}}},c.parameters={...c.parameters,docs:{...c.parameters?.docs,source:{originalSource:`{
  name: 'Suivi des opportunités'
}`,...c.parameters?.docs?.source}}},l.parameters={...l.parameters,docs:{...l.parameters?.docs,source:{originalSource:`{
  name: 'Candidature — Offre',
  args: {
    candidature: 'instructeur-gironde',
    onglet: 'offre'
  }
}`,...l.parameters?.docs?.source}}},u.parameters={...u.parameters,docs:{...u.parameters?.docs,source:{originalSource:`{
  name: 'Candidature — Documents',
  args: {
    candidature: 'instructeur-gironde',
    onglet: 'documents'
  }
}`,...u.parameters?.docs?.source}}},d.parameters={...d.parameters,docs:{...d.parameters?.docs,source:{originalSource:`{
  name: 'Candidature — Messages',
  args: {
    candidature: 'instructeur-gironde',
    onglet: 'messages'
  }
}`,...d.parameters?.docs?.source}}},f.parameters={...f.parameters,docs:{...f.parameters?.docs,source:{originalSource:`{
  name: 'Conversation non lue',
  args: {
    candidature: 'instructeur-gironde',
    conversation: 'entretien'
  }
}`,...f.parameters?.docs?.source}}}})))()}m();export{u as CandidatureDocuments,d as CandidatureMessages,l as CandidatureOffre,f as Conversation,s as OffreMail,a as OffrePlateforme,o as OffreSiteTiers,i as ProtoComplet,c as Suivi,p as __namedExportsOrder,r as default};