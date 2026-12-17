import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{d as t,n,t as r,u as i}from"./AtsApp-pU8SCXOj.js";function a(e,t=!0,n={}){return()=>({components:{AtsApp:r},setup:()=>({depart:e,publier:t,options:n}),template:`<AtsApp :depart="depart" :publier="publier" v-bind="options" />`})}async function o(e,t=1e4){let n=Date.now();for(;Date.now()-n<t;){let t=e();if(t)return t;await new Promise(e=>setTimeout(e,100))}throw Error(`Élément introuvable`)}function s(){E=localStorage.getItem(T),localStorage.setItem(T,`false`)}function c(){E===null?localStorage.removeItem(T):localStorage.setItem(T,E)}function l(e){return{beforeEach:s,play:async()=>{let t=await o(()=>document.querySelector(`[aria-label="Actions pour ${e}"]`));c(),t.focus(),t.dispatchEvent(new KeyboardEvent(`keydown`,{key:`Enter`,bubbles:!0})),(await o(()=>[...document.querySelectorAll(`[role="menuitem"]`)].find(e=>e.textContent?.includes(`Modifier les droits`)||e.textContent?.includes(`Modifier le rôle`)))).click()}}}var u,d,f,p,m,h,g,_,v,y,b,x,S,C,w,T,E,D,O,k,A,j,M,N,P,F,I,L;function R(){return(R=e((()=>{n(),t(),u={title:`Prototypes/Offres sans autorisation (MVP)`,id:`prototypes-offre-mvp`,parameters:{layout:`fullscreen`,docs:{description:{component:`Organisme sans circuit d'autorisation. « Créer une offre » ouvre le formulaire vide, « Dupliquer » (menu « … ») le formulaire pré-rempli. Formulaire en 9 étapes, en trois parties : annonce visible du candidat (le poste, le cadre du recrutement, le métier, le profil recherché, l'environnement de travail) paramétrage des candidatures (formulaire, documents) et diffusion de l'offre (publication, multidiffusion). Publier met l'offre en ligne et ouvre sa page sur l'onglet « Recrutement », avec un bandeau pour paramétrer le recrutement. Page de l'offre en blocs modifiables un par un. Hypothèses : NOTES.md.`}}}},d={name:`1. Mes offres d'emploi`,render:a({nom:`offres`})},f={name:`2. Créer une offre — formulaire vide en étapes`,render:a({nom:`creation`})},p={name:`2 ter. Test — suivi des étapes allégé`,render:a({nom:`rediger`,id:`OFF-2026-0151`},!0,{navAllegee:!0})},m={name:`3. Formulaire en étapes — brouillon à compléter`,render:a({nom:`rediger`,id:`OFF-2026-0151`})},h={name:`3 bis. Le métier — compétences en deux colonnes`,render:a({nom:`rediger`,id:`OFF-2026-0145`,etape:1})},g={name:`4. Offre en préparation complète — page de l'offre en blocs`,render:a({nom:`offre`,id:`OFF-2026-0145`})},_={name:`5. Publier — date de fin, puis onglet Recrutement`,render:a({nom:`rediger`,id:`OFF-2026-0145`,etape:8})},v={name:`6. Offre publiée — modifiable, prolonger ou retirer`,render:a({nom:`offre`,id:`OFF-2026-0131`})},y={name:`6 bis. Offre publiée qui se termine dans 4 jours`,render:a({nom:`offre`,id:`OFF-2026-0118`})},b={name:`7. Publication terminée — remettre en ligne avec une nouvelle date`,render:a({nom:`offre`,id:`OFF-2026-0122`})},x={name:`8. Offre en préparation issue d'une duplication`,render:a({nom:`offre`,id:`OFF-2026-0156`})},S={name:`9. Agent sans le droit « Publier »`,render:a({nom:`offre`,id:`OFF-2026-0145`},!1)},C={name:`10. Mes recrutements`,render:a({nom:`recrutements`})},w={name:`11. Paramètres de l'organisme (vrais écrans)`,render:a({nom:`parametres`})},T=`csp_sidebar_state`,E=null,D={name:`11 bis. Paramètres — modifier le rôle d'un agent`,render:a({nom:`parametres`}),...l(`Julien Lefèvre`)},O={name:`12. Offre téléversée — candidatures gérées hors ATS`,render:a({nom:`offre`,id:`OFF-2026-0112`})},k={name:`13. Multidiffusion — LinkedIn désactivé par l'organisme`,render:a({nom:`rediger`,id:`OFF-2026-0145`,etape:9},!0,{sansLinkedin:!0})},A={name:`14. Offre en ligne — onglet Recrutement`,render:a({nom:`offre`,id:`OFF-2026-0131`,section:`recrutement`})},j={name:`14 bis. Équipe d'un recrutement — modifier le rôle et l'étiquette`,render:a({nom:`recrutement`,id:`OFF-2026-0131`,vue:`equipe`}),...l(`Jeanne Dupont`)},M=l(`Jeanne Dupont`),N={name:`14 quater. Équipe d'un recrutement — modifier le rôle et l'étiquette, panneau existant (ticket 1888)`,render:a({nom:`recrutement`,id:`OFF-2026-0131`,vue:`equipe`}),play:M.play,beforeEach:()=>(s(),i.value=`boutons`,()=>{i.value=`tableau`})},P={name:`14 ter. Recrutement — kanban des candidatures`,render:a({nom:`recrutement`,id:`OFF-2026-0131`}),beforeEach:s,play:async()=>{await o(()=>document.querySelector(`[role="tablist"]`)),c()}},F={name:`15. Clore un recrutement — un candidat retenu`,render:a({nom:`recrutement`,id:`OFF-2026-0131`})},I={name:`15 bis. Clore un recrutement — publication terminée, personne de retenu`,render:a({nom:`recrutement`,id:`OFF-2026-0122`})},L=[`MesOffres`,`Creer`,`NavAllegee`,`Rediger`,`MetierColonnes`,`Brouillon`,`Publier`,`Publiee`,`FinProche`,`Depubliee`,`Duplication`,`SansDroitPublier`,`Recrutements`,`Parametres`,`ParametresDroits`,`Televersee`,`SansLinkedin`,`OngletRecrutement`,`EquipeRoles`,`EquipeDroits`,`RecrutementKanban`,`ClotureAvecRetenu`,`ClotureSansRetenu`],d.parameters={...d.parameters,docs:{...d.parameters?.docs,source:{originalSource:`{
  name: '1. Mes offres d\\'emploi',
  render: story({
    nom: 'offres'
  })
}`,...d.parameters?.docs?.source}}},f.parameters={...f.parameters,docs:{...f.parameters?.docs,source:{originalSource:`{
  name: '2. Créer une offre — formulaire vide en étapes',
  render: story({
    nom: 'creation'
  })
}`,...f.parameters?.docs?.source}}},p.parameters={...p.parameters,docs:{...p.parameters?.docs,source:{originalSource:`{
  name: '2 ter. Test — suivi des étapes allégé',
  render: story({
    nom: 'rediger',
    id: 'OFF-2026-0151'
  }, true, {
    navAllegee: true
  })
}`,...p.parameters?.docs?.source}}},m.parameters={...m.parameters,docs:{...m.parameters?.docs,source:{originalSource:`{
  name: '3. Formulaire en étapes — brouillon à compléter',
  render: story({
    nom: 'rediger',
    id: 'OFF-2026-0151'
  })
}`,...m.parameters?.docs?.source}}},h.parameters={...h.parameters,docs:{...h.parameters?.docs,source:{originalSource:`{
  name: '3 bis. Le métier — compétences en deux colonnes',
  render: story({
    nom: 'rediger',
    id: 'OFF-2026-0145',
    etape: 1
  })
}`,...h.parameters?.docs?.source}}},g.parameters={...g.parameters,docs:{...g.parameters?.docs,source:{originalSource:`{
  name: '4. Offre en préparation complète — page de l\\'offre en blocs',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0145'
  })
}`,...g.parameters?.docs?.source}}},_.parameters={..._.parameters,docs:{..._.parameters?.docs,source:{originalSource:`{
  name: '5. Publier — date de fin, puis onglet Recrutement',
  render: story({
    nom: 'rediger',
    id: 'OFF-2026-0145',
    etape: 8
  })
}`,..._.parameters?.docs?.source}}},v.parameters={...v.parameters,docs:{...v.parameters?.docs,source:{originalSource:`{
  name: '6. Offre publiée — modifiable, prolonger ou retirer',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0131'
  })
}`,...v.parameters?.docs?.source}}},y.parameters={...y.parameters,docs:{...y.parameters?.docs,source:{originalSource:`{
  name: '6 bis. Offre publiée qui se termine dans 4 jours',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0118'
  })
}`,...y.parameters?.docs?.source}}},b.parameters={...b.parameters,docs:{...b.parameters?.docs,source:{originalSource:`{
  name: '7. Publication terminée — remettre en ligne avec une nouvelle date',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0122'
  })
}`,...b.parameters?.docs?.source}}},x.parameters={...x.parameters,docs:{...x.parameters?.docs,source:{originalSource:`{
  name: '8. Offre en préparation issue d\\'une duplication',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0156'
  })
}`,...x.parameters?.docs?.source}}},S.parameters={...S.parameters,docs:{...S.parameters?.docs,source:{originalSource:`{
  name: '9. Agent sans le droit « Publier »',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0145'
  }, false)
}`,...S.parameters?.docs?.source}}},C.parameters={...C.parameters,docs:{...C.parameters?.docs,source:{originalSource:`{
  name: '10. Mes recrutements',
  render: story({
    nom: 'recrutements'
  })
}`,...C.parameters?.docs?.source}}},w.parameters={...w.parameters,docs:{...w.parameters?.docs,source:{originalSource:`{
  name: '11. Paramètres de l\\'organisme (vrais écrans)',
  render: story({
    nom: 'parametres'
  })
}`,...w.parameters?.docs?.source}}},D.parameters={...D.parameters,docs:{...D.parameters?.docs,source:{originalSource:`{
  name: '11 bis. Paramètres — modifier le rôle d\\'un agent',
  render: story({
    nom: 'parametres'
  }),
  ...ouvrirDroits('Julien Lefèvre')
}`,...D.parameters?.docs?.source}}},O.parameters={...O.parameters,docs:{...O.parameters?.docs,source:{originalSource:`{
  name: '12. Offre téléversée — candidatures gérées hors ATS',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0112'
  })
}`,...O.parameters?.docs?.source}}},k.parameters={...k.parameters,docs:{...k.parameters?.docs,source:{originalSource:`{
  name: '13. Multidiffusion — LinkedIn désactivé par l\\'organisme',
  render: story({
    nom: 'rediger',
    id: 'OFF-2026-0145',
    etape: 9
  }, true, {
    sansLinkedin: true
  })
}`,...k.parameters?.docs?.source}}},A.parameters={...A.parameters,docs:{...A.parameters?.docs,source:{originalSource:`{
  name: '14. Offre en ligne — onglet Recrutement',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0131',
    section: 'recrutement'
  })
}`,...A.parameters?.docs?.source}}},j.parameters={...j.parameters,docs:{...j.parameters?.docs,source:{originalSource:`{
  name: '14 bis. Équipe d\\'un recrutement — modifier le rôle et l\\'étiquette',
  render: story({
    nom: 'recrutement',
    id: 'OFF-2026-0131',
    vue: 'equipe'
  }),
  ...ouvrirDroits('Jeanne Dupont')
}`,...j.parameters?.docs?.source}}},N.parameters={...N.parameters,docs:{...N.parameters?.docs,source:{originalSource:`{
  name: '14 quater. Équipe d\\'un recrutement — modifier le rôle et l\\'étiquette, panneau existant (ticket 1888)',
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
}`,...N.parameters?.docs?.source}}},P.parameters={...P.parameters,docs:{...P.parameters?.docs,source:{originalSource:`{
  name: '14 ter. Recrutement — kanban des candidatures',
  render: story({
    nom: 'recrutement',
    id: 'OFF-2026-0131'
  }),
  beforeEach: replierMenu,
  play: async () => {
    await attendre(() => document.querySelector('[role="tablist"]'));
    remettreMenu();
  }
}`,...P.parameters?.docs?.source}}},F.parameters={...F.parameters,docs:{...F.parameters?.docs,source:{originalSource:`{
  name: '15. Clore un recrutement — un candidat retenu',
  render: story({
    nom: 'recrutement',
    id: 'OFF-2026-0131'
  })
}`,...F.parameters?.docs?.source}}},I.parameters={...I.parameters,docs:{...I.parameters?.docs,source:{originalSource:`{
  name: '15 bis. Clore un recrutement — publication terminée, personne de retenu',
  render: story({
    nom: 'recrutement',
    id: 'OFF-2026-0122'
  })
}`,...I.parameters?.docs?.source}}}})))()}R();export{g as Brouillon,F as ClotureAvecRetenu,I as ClotureSansRetenu,f as Creer,b as Depubliee,x as Duplication,N as EquipeDroits,j as EquipeRoles,y as FinProche,d as MesOffres,h as MetierColonnes,p as NavAllegee,A as OngletRecrutement,w as Parametres,D as ParametresDroits,v as Publiee,_ as Publier,P as RecrutementKanban,C as Recrutements,m as Rediger,S as SansDroitPublier,k as SansLinkedin,O as Televersee,L as __namedExportsOrder,u as default};