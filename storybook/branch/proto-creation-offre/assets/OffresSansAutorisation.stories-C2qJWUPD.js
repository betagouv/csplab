import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{c as t,l as n,n as r,t as i}from"./AtsApp-2IrJclZw.js";function a(e,t=!0,n={}){return()=>({components:{AtsApp:i},setup:()=>({depart:e,publier:t,options:n}),template:`<AtsApp :depart="depart" :publier="publier" :with-authorization="false" section-framing="cards" v-bind="options" />`})}async function o(e,t=1e4){let n=Date.now();for(;Date.now()-n<t;){let t=e();if(t)return t;await new Promise(e=>setTimeout(e,100))}throw Error(`Élément introuvable`)}function s(){w=localStorage.getItem(C),localStorage.setItem(C,`false`)}function c(){w===null?localStorage.removeItem(C):localStorage.setItem(C,w)}function l(e){return{beforeEach:s,play:async()=>{let t=await o(()=>document.querySelector(`[aria-label="Actions pour ${e}"]`));c(),t.focus(),t.dispatchEvent(new KeyboardEvent(`keydown`,{key:`Enter`,bubbles:!0})),(await o(()=>[...document.querySelectorAll(`[role="menuitem"]`)].find(e=>e.textContent?.includes(`Modifier les droits`)||e.textContent?.includes(`Modifier le rôle`)))).click()}}}var u,d,f,p,m,h,g,_,v,y,b,x,S,C,w,T,E,D,O,k;function A(){return(A=e((()=>{r(),n(),u={title:`Prototypes/Offre (sans autorisation)/Référence US (liens issues)`,id:`prototypes-offre-mvp`,parameters:{layout:`fullscreen`,docs:{description:{component:`Stories conservées pour la compatibilité des liens directs dans les issues GitHub ouvertes (#2455, #2929 à #3029), branchées sur le code harmonisé DSFR.`}}}},d={name:`Mes offres d'emploi`,render:a({nom:`offres`})},f={name:`Créer une offre`,render:a({nom:`creation`})},p={name:`Formulaire en étapes (brouillon)`,render:a({nom:`rediger`,id:`OFF-2026-0151`})},m={name:`Le métier (compétences en deux colonnes)`,render:a({nom:`rediger`,id:`OFF-2026-0145`,etape:1})},h={name:`Offre en préparation complète`,render:a({nom:`offre`,id:`OFF-2026-0145`})},g={name:`Publier une offre`,render:a({nom:`rediger`,id:`OFF-2026-0145`,etape:8})},_={name:`Offre publiée`,render:a({nom:`offre`,id:`OFF-2026-0131`})},v={name:`Offre publiée (fin proche)`,render:a({nom:`offre`,id:`OFF-2026-0118`})},y={name:`Publication terminée`,render:a({nom:`offre`,id:`OFF-2026-0122`})},b={name:`Offre issue d'une duplication`,render:a({nom:`offre`,id:`OFF-2026-0156`})},x={name:`Mes recrutements`,render:a({nom:`recrutements`})},S={name:`Paramètres de l'organisme`,render:a({nom:`parametres`})},C=`csp_sidebar_state`,w=null,T={name:`Paramètres : rôle d'un agent`,render:a({nom:`parametres`}),...l(`Julien Lefèvre`)},E={name:`Offre en ligne : onglet Recrutement`,render:a({nom:`offre`,id:`OFF-2026-0131`,section:`recrutement`})},D=l(`Jeanne Dupont`),O={name:`Équipe d'un recrutement : rôle et étiquette`,render:a({nom:`recrutement`,id:`OFF-2026-0131`,vue:`equipe`}),play:D.play,beforeEach:()=>(s(),t.value=`boutons`,()=>{t.value=`tableau`})},k=[`MesOffres`,`Creer`,`Rediger`,`MetierColonnes`,`Brouillon`,`Publier`,`Publiee`,`FinProche`,`Depubliee`,`Duplication`,`Recrutements`,`Parametres`,`ParametresDroits`,`OngletRecrutement`,`EquipeDroits`],d.parameters={...d.parameters,docs:{...d.parameters?.docs,source:{originalSource:`{
  name: 'Mes offres d\\'emploi',
  render: story({
    nom: 'offres'
  })
}`,...d.parameters?.docs?.source}}},f.parameters={...f.parameters,docs:{...f.parameters?.docs,source:{originalSource:`{
  name: 'Créer une offre',
  render: story({
    nom: 'creation'
  })
}`,...f.parameters?.docs?.source}}},p.parameters={...p.parameters,docs:{...p.parameters?.docs,source:{originalSource:`{
  name: 'Formulaire en étapes (brouillon)',
  render: story({
    nom: 'rediger',
    id: 'OFF-2026-0151'
  })
}`,...p.parameters?.docs?.source}}},m.parameters={...m.parameters,docs:{...m.parameters?.docs,source:{originalSource:`{
  name: 'Le métier (compétences en deux colonnes)',
  render: story({
    nom: 'rediger',
    id: 'OFF-2026-0145',
    etape: 1
  })
}`,...m.parameters?.docs?.source}}},h.parameters={...h.parameters,docs:{...h.parameters?.docs,source:{originalSource:`{
  name: 'Offre en préparation complète',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0145'
  })
}`,...h.parameters?.docs?.source}}},g.parameters={...g.parameters,docs:{...g.parameters?.docs,source:{originalSource:`{
  name: 'Publier une offre',
  render: story({
    nom: 'rediger',
    id: 'OFF-2026-0145',
    etape: 8
  })
}`,...g.parameters?.docs?.source}}},_.parameters={..._.parameters,docs:{..._.parameters?.docs,source:{originalSource:`{
  name: 'Offre publiée',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0131'
  })
}`,..._.parameters?.docs?.source}}},v.parameters={...v.parameters,docs:{...v.parameters?.docs,source:{originalSource:`{
  name: 'Offre publiée (fin proche)',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0118'
  })
}`,...v.parameters?.docs?.source}}},y.parameters={...y.parameters,docs:{...y.parameters?.docs,source:{originalSource:`{
  name: 'Publication terminée',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0122'
  })
}`,...y.parameters?.docs?.source}}},b.parameters={...b.parameters,docs:{...b.parameters?.docs,source:{originalSource:`{
  name: 'Offre issue d\\'une duplication',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0156'
  })
}`,...b.parameters?.docs?.source}}},x.parameters={...x.parameters,docs:{...x.parameters?.docs,source:{originalSource:`{
  name: 'Mes recrutements',
  render: story({
    nom: 'recrutements'
  })
}`,...x.parameters?.docs?.source}}},S.parameters={...S.parameters,docs:{...S.parameters?.docs,source:{originalSource:`{
  name: 'Paramètres de l\\'organisme',
  render: story({
    nom: 'parametres'
  })
}`,...S.parameters?.docs?.source}}},T.parameters={...T.parameters,docs:{...T.parameters?.docs,source:{originalSource:`{
  name: 'Paramètres : rôle d\\'un agent',
  render: story({
    nom: 'parametres'
  }),
  ...ouvrirDroits('Julien Lefèvre')
}`,...T.parameters?.docs?.source}}},E.parameters={...E.parameters,docs:{...E.parameters?.docs,source:{originalSource:`{
  name: 'Offre en ligne : onglet Recrutement',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0131',
    section: 'recrutement'
  })
}`,...E.parameters?.docs?.source}}},O.parameters={...O.parameters,docs:{...O.parameters?.docs,source:{originalSource:`{
  name: 'Équipe d\\'un recrutement : rôle et étiquette',
  render: story({
    nom: 'recrutement',
    id: 'OFF-2026-0131',
    vue: 'equipe'
  }),
  play: droitsJeanne.play,
  beforeEach: () => {
    replierMenu();
    choixRole.value = 'boutons';
    return () => {
      choixRole.value = 'tableau';
    };
  }
}`,...O.parameters?.docs?.source}}}})))()}A();export{h as Brouillon,f as Creer,y as Depubliee,b as Duplication,O as EquipeDroits,v as FinProche,d as MesOffres,m as MetierColonnes,E as OngletRecrutement,S as Parametres,T as ParametresDroits,_ as Publiee,g as Publier,x as Recrutements,p as Rediger,k as __namedExportsOrder,u as default};