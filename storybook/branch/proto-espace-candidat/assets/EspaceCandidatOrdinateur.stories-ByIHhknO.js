import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{n as t,t as n}from"./EspaceSuivi-CIkDCrJ7.js";var r,i,a,o,s,c,l,u,d,f;function p(){return(p=e((()=>{t(),r={title:`Prototypes/Espace candidat/Ordinateur`,component:n,parameters:{layout:`fullscreen`,viewport:{options:{telephone:{name:`Téléphone (maquettes)`,styles:{width:`390px`,height:`844px`},type:`mobile`}}},docs:{description:{component:`Espace candidat sur ordinateur : accueil du site, offre, candidature en modale, suivi des opportunités avec la candidature en panneau, profil. Données fictives, remises à zéro à chaque ouverture. Voir NOTES.md.`}}},argTypes:{candidature:{control:!1},conversation:{control:!1},onglet:{control:!1},connecte:{control:!1},depart:{control:!1},modeCandidature:{control:`inline-radio`,options:[`plateforme`,`site`,`mail`]}}},i={name:`Proto complet`,args:{connecte:!1}},a={name:`Offre — postuler sur la plateforme`,args:{connecte:!1,depart:`offre`,modeCandidature:`plateforme`}},o={name:`Offre — postuler sur un site tiers`,args:{connecte:!1,depart:`offre`,modeCandidature:`site`}},s={name:`Offre — postuler par mail`,args:{connecte:!1,depart:`offre`,modeCandidature:`mail`}},c={name:`Suivi des opportunités`},l={name:`Candidature en panneau — Offre`,args:{candidature:`instructeur-gironde`,onglet:`offre`}},u={name:`Candidature en panneau — Documents`,args:{candidature:`instructeur-gironde`,onglet:`documents`}},d={name:`Candidature en panneau — Messages`,args:{candidature:`instructeur-gironde`,onglet:`messages`}},f=[`ProtoComplet`,`OffrePlateforme`,`OffreSiteTiers`,`OffreMail`,`Suivi`,`CandidatureOffre`,`CandidatureDocuments`,`CandidatureMessages`],i.parameters={...i.parameters,docs:{...i.parameters?.docs,source:{originalSource:`{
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
  name: 'Candidature en panneau — Offre',
  args: {
    candidature: 'instructeur-gironde',
    onglet: 'offre'
  }
}`,...l.parameters?.docs?.source}}},u.parameters={...u.parameters,docs:{...u.parameters?.docs,source:{originalSource:`{
  name: 'Candidature en panneau — Documents',
  args: {
    candidature: 'instructeur-gironde',
    onglet: 'documents'
  }
}`,...u.parameters?.docs?.source}}},d.parameters={...d.parameters,docs:{...d.parameters?.docs,source:{originalSource:`{
  name: 'Candidature en panneau — Messages',
  args: {
    candidature: 'instructeur-gironde',
    onglet: 'messages'
  }
}`,...d.parameters?.docs?.source}}}})))()}p();export{u as CandidatureDocuments,d as CandidatureMessages,l as CandidatureOffre,s as OffreMail,a as OffrePlateforme,o as OffreSiteTiers,i as ProtoComplet,c as Suivi,f as __namedExportsOrder,r as default};