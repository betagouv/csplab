import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{n as t,t as n}from"./AtsApp-C8rjvod-.js";function r(e,t=!0,r={}){return()=>({components:{AtsApp:n},setup:()=>({depart:e,publier:t,options:r}),template:`<AtsApp :depart="depart" :publier="publier" v-bind="options" />`})}async function i(e,t=1e4){let n=Date.now();for(;Date.now()-n<t;){let t=e();if(t)return t;await new Promise(e=>setTimeout(e,100))}throw Error(`Élément introuvable`)}function a(){w=localStorage.getItem(C),localStorage.setItem(C,`false`)}function o(){w===null?localStorage.removeItem(C):localStorage.setItem(C,w)}function s(e){return{beforeEach:a,play:async()=>{let t=await i(()=>document.querySelector(`[aria-label="Actions pour ${e}"]`));o(),t.focus(),t.dispatchEvent(new KeyboardEvent(`keydown`,{key:`Enter`,bubbles:!0})),(await i(()=>[...document.querySelectorAll(`[role="menuitem"]`)].find(e=>e.textContent?.includes(`Modifier les droits`)||e.textContent?.includes(`Modifier le rôle`)))).click()}}}var c,l,u,d,f,p,m,h,g,_,v,y,b,x,S,C,w,T,E,D,O,k,A,j,M,N;function P(){return(P=e((()=>{t(),c={title:`Prototypes/Offres sans autorisation (MVP)`,id:`prototypes-offre-mvp`,parameters:{layout:`fullscreen`,docs:{description:{component:`Organisme sans circuit d'autorisation. « Créer une offre » ouvre le formulaire vide, « Dupliquer » (menu « … ») le formulaire pré-rempli. Formulaire en 9 étapes, en trois parties : annonce visible du candidat (le poste, le cadre du recrutement, le métier, le profil recherché, l'environnement de travail) paramétrage des candidatures (formulaire, documents) et diffusion de l'offre (publication, multidiffusion). Publier met l'offre en ligne et ouvre sa page sur l'onglet « Recrutement », avec un bandeau pour paramétrer le recrutement. Page de l'offre en blocs modifiables un par un. Hypothèses : NOTES.md.`}}}},l={name:`1. Mes offres d'emploi`,render:r({nom:`offres`})},u={name:`2. Créer une offre — formulaire vide en étapes`,render:r({nom:`creation`})},d={name:`3. Formulaire en étapes — brouillon à compléter`,render:r({nom:`rediger`,id:`OFF-2026-0151`})},f={name:`3 bis. Le métier — compétences en deux colonnes`,render:r({nom:`rediger`,id:`OFF-2026-0145`,etape:3})},p={name:`3 ter. Le métier — compétences avec une étiquette de couleur`,render:r({nom:`rediger`,id:`OFF-2026-0145`,etape:3},!0,{competences:`tags`})},m={name:`4. Offre en préparation complète — page de l'offre en blocs`,render:r({nom:`offre`,id:`OFF-2026-0145`})},h={name:`5. Publier — date de fin, puis onglet Recrutement`,render:r({nom:`rediger`,id:`OFF-2026-0145`,etape:8})},g={name:`6. Offre publiée — modifiable, prolonger ou retirer`,render:r({nom:`offre`,id:`OFF-2026-0131`})},_={name:`6 bis. Offre publiée qui se termine dans 4 jours`,render:r({nom:`offre`,id:`OFF-2026-0118`})},v={name:`7. Publication terminée — remettre en ligne avec une nouvelle date`,render:r({nom:`offre`,id:`OFF-2026-0122`})},y={name:`8. Offre en préparation issue d'une duplication`,render:r({nom:`offre`,id:`OFF-2026-0156`})},b={name:`9. Agent sans le droit « Publier »`,render:r({nom:`offre`,id:`OFF-2026-0145`},!1)},x={name:`10. Mes recrutements`,render:r({nom:`recrutements`})},S={name:`11. Paramètres de l'organisme (vrais écrans)`,render:r({nom:`parametres`})},C=`csp_sidebar_state`,w=null,T={name:`11 bis. Paramètres — modifier le rôle d'un agent`,render:r({nom:`parametres`}),...s(`Julien Lefèvre`)},E={name:`12. Offre téléversée — candidatures gérées hors ATS`,render:r({nom:`offre`,id:`OFF-2026-0112`})},D={name:`13. Multidiffusion — LinkedIn désactivé par l'organisme`,render:r({nom:`rediger`,id:`OFF-2026-0145`,etape:9},!0,{sansLinkedin:!0})},O={name:`14. Offre en ligne — onglet Recrutement`,render:r({nom:`offre`,id:`OFF-2026-0131`,section:`recrutement`})},k={name:`14 bis. Équipe d'un recrutement — modifier le rôle d'un membre`,render:r({nom:`recrutement`,id:`OFF-2026-0131`,vue:`equipe`}),...s(`Jeanne Dupont`)},A={name:`14 ter. Recrutement — kanban des candidatures`,render:r({nom:`recrutement`,id:`OFF-2026-0131`}),beforeEach:a,play:async()=>{await i(()=>document.querySelector(`[role="tablist"]`)),o()}},j={name:`15. Clore un recrutement — un candidat retenu`,render:r({nom:`recrutement`,id:`OFF-2026-0131`})},M={name:`15 bis. Clore un recrutement — publication terminée, personne de retenu`,render:r({nom:`recrutement`,id:`OFF-2026-0122`})},N=[`MesOffres`,`Creer`,`Rediger`,`MetierColonnes`,`MetierTags`,`Brouillon`,`Publier`,`Publiee`,`FinProche`,`Depubliee`,`Duplication`,`SansDroitPublier`,`Recrutements`,`Parametres`,`ParametresDroits`,`Televersee`,`SansLinkedin`,`OngletRecrutement`,`EquipeRoles`,`RecrutementKanban`,`ClotureAvecRetenu`,`ClotureSansRetenu`],l.parameters={...l.parameters,docs:{...l.parameters?.docs,source:{originalSource:`{
  name: '1. Mes offres d\\'emploi',
  render: story({
    nom: 'offres'
  })
}`,...l.parameters?.docs?.source}}},u.parameters={...u.parameters,docs:{...u.parameters?.docs,source:{originalSource:`{
  name: '2. Créer une offre — formulaire vide en étapes',
  render: story({
    nom: 'creation'
  })
}`,...u.parameters?.docs?.source}}},d.parameters={...d.parameters,docs:{...d.parameters?.docs,source:{originalSource:`{
  name: '3. Formulaire en étapes — brouillon à compléter',
  render: story({
    nom: 'rediger',
    id: 'OFF-2026-0151'
  })
}`,...d.parameters?.docs?.source}}},f.parameters={...f.parameters,docs:{...f.parameters?.docs,source:{originalSource:`{
  name: '3 bis. Le métier — compétences en deux colonnes',
  render: story({
    nom: 'rediger',
    id: 'OFF-2026-0145',
    etape: 3
  })
}`,...f.parameters?.docs?.source}}},p.parameters={...p.parameters,docs:{...p.parameters?.docs,source:{originalSource:`{
  name: '3 ter. Le métier — compétences avec une étiquette de couleur',
  render: story({
    nom: 'rediger',
    id: 'OFF-2026-0145',
    etape: 3
  }, true, {
    competences: 'tags'
  })
}`,...p.parameters?.docs?.source}}},m.parameters={...m.parameters,docs:{...m.parameters?.docs,source:{originalSource:`{
  name: '4. Offre en préparation complète — page de l\\'offre en blocs',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0145'
  })
}`,...m.parameters?.docs?.source}}},h.parameters={...h.parameters,docs:{...h.parameters?.docs,source:{originalSource:`{
  name: '5. Publier — date de fin, puis onglet Recrutement',
  render: story({
    nom: 'rediger',
    id: 'OFF-2026-0145',
    etape: 8
  })
}`,...h.parameters?.docs?.source}}},g.parameters={...g.parameters,docs:{...g.parameters?.docs,source:{originalSource:`{
  name: '6. Offre publiée — modifiable, prolonger ou retirer',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0131'
  })
}`,...g.parameters?.docs?.source}}},_.parameters={..._.parameters,docs:{..._.parameters?.docs,source:{originalSource:`{
  name: '6 bis. Offre publiée qui se termine dans 4 jours',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0118'
  })
}`,..._.parameters?.docs?.source}}},v.parameters={...v.parameters,docs:{...v.parameters?.docs,source:{originalSource:`{
  name: '7. Publication terminée — remettre en ligne avec une nouvelle date',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0122'
  })
}`,...v.parameters?.docs?.source}}},y.parameters={...y.parameters,docs:{...y.parameters?.docs,source:{originalSource:`{
  name: '8. Offre en préparation issue d\\'une duplication',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0156'
  })
}`,...y.parameters?.docs?.source}}},b.parameters={...b.parameters,docs:{...b.parameters?.docs,source:{originalSource:`{
  name: '9. Agent sans le droit « Publier »',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0145'
  }, false)
}`,...b.parameters?.docs?.source}}},x.parameters={...x.parameters,docs:{...x.parameters?.docs,source:{originalSource:`{
  name: '10. Mes recrutements',
  render: story({
    nom: 'recrutements'
  })
}`,...x.parameters?.docs?.source}}},S.parameters={...S.parameters,docs:{...S.parameters?.docs,source:{originalSource:`{
  name: '11. Paramètres de l\\'organisme (vrais écrans)',
  render: story({
    nom: 'parametres'
  })
}`,...S.parameters?.docs?.source}}},T.parameters={...T.parameters,docs:{...T.parameters?.docs,source:{originalSource:`{
  name: '11 bis. Paramètres — modifier le rôle d\\'un agent',
  render: story({
    nom: 'parametres'
  }),
  ...ouvrirDroits('Julien Lefèvre')
}`,...T.parameters?.docs?.source}}},E.parameters={...E.parameters,docs:{...E.parameters?.docs,source:{originalSource:`{
  name: '12. Offre téléversée — candidatures gérées hors ATS',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0112'
  })
}`,...E.parameters?.docs?.source}}},D.parameters={...D.parameters,docs:{...D.parameters?.docs,source:{originalSource:`{
  name: '13. Multidiffusion — LinkedIn désactivé par l\\'organisme',
  render: story({
    nom: 'rediger',
    id: 'OFF-2026-0145',
    etape: 9
  }, true, {
    sansLinkedin: true
  })
}`,...D.parameters?.docs?.source}}},O.parameters={...O.parameters,docs:{...O.parameters?.docs,source:{originalSource:`{
  name: '14. Offre en ligne — onglet Recrutement',
  render: story({
    nom: 'offre',
    id: 'OFF-2026-0131',
    section: 'recrutement'
  })
}`,...O.parameters?.docs?.source}}},k.parameters={...k.parameters,docs:{...k.parameters?.docs,source:{originalSource:`{
  name: '14 bis. Équipe d\\'un recrutement — modifier le rôle d\\'un membre',
  render: story({
    nom: 'recrutement',
    id: 'OFF-2026-0131',
    vue: 'equipe'
  }),
  ...ouvrirDroits('Jeanne Dupont')
}`,...k.parameters?.docs?.source}}},A.parameters={...A.parameters,docs:{...A.parameters?.docs,source:{originalSource:`{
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
}`,...A.parameters?.docs?.source}}},j.parameters={...j.parameters,docs:{...j.parameters?.docs,source:{originalSource:`{
  name: '15. Clore un recrutement — un candidat retenu',
  render: story({
    nom: 'recrutement',
    id: 'OFF-2026-0131'
  })
}`,...j.parameters?.docs?.source}}},M.parameters={...M.parameters,docs:{...M.parameters?.docs,source:{originalSource:`{
  name: '15 bis. Clore un recrutement — publication terminée, personne de retenu',
  render: story({
    nom: 'recrutement',
    id: 'OFF-2026-0122'
  })
}`,...M.parameters?.docs?.source}}}})))()}P();export{m as Brouillon,j as ClotureAvecRetenu,M as ClotureSansRetenu,u as Creer,v as Depubliee,y as Duplication,k as EquipeRoles,_ as FinProche,l as MesOffres,f as MetierColonnes,p as MetierTags,O as OngletRecrutement,S as Parametres,T as ParametresDroits,g as Publiee,h as Publier,A as RecrutementKanban,x as Recrutements,d as Rediger,b as SansDroitPublier,D as SansLinkedin,E as Televersee,N as __namedExportsOrder,c as default};