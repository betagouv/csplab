import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{At as t,Mt as n,O as r,m as i,nt as a}from"./iframe-B4wufbNE.js";import{n as o,t as s}from"./CspBadge-BvEs5-ZA.js";import{n as c,t as l}from"./CspSelect-Cy7XGGd6.js";import{n as u,t as d}from"./CspCombobox-Bw0ExDuW.js";import{n as f,t as p}from"./CspCheckbox-_NAFE2mB.js";import{n as m,t as h}from"./CspButton-CywcYKL9.js";import{n as g,t as _}from"./CspInput-Cncy3vIz.js";import{C as v,Pt as y,S as b,X as x,Y as S,b as C,fn as w,g as T,h as E,i as D,it as O,m as k,mn as A,n as j,p as M,r as N,t as P,w as F,x as I,y as L,zt as R}from"./NavEtapes-20n3Nu2H.js";function z(e){y.organisme.validationActive=!1;let t=y.offres.find(t=>t.id===e);if(!t)throw Error(`Missing demo offer ${e}`);return t}var B,V,H,U,W,G,K,q;function J(){return(J=e((()=>{i(),o(),m(),f(),u(),g(),c(),b(),D(),C(),F(),A(),T(),O(),j(),k(),R(),B={title:`Prototypes/Offre (sans autorisation)/Compositions`,id:`prototypes-offre-compositions`,parameters:{layout:`padded`,docs:{description:{component:`Briques du formulaire d'offre et de la page de lecture exposées isolément, sans circuit d'autorisation, pour comparer chaque option séparément.`}}}},V={name:`1. Liste des étapes (navigation)`,args:{variant:`compact-numbered`,withError:!1},argTypes:{variant:{name:`Présentation des étapes`,control:{type:`inline-radio`,labels:{"compact-numbered":`Compacte type menu DSFR`,"compact-stacked":`Compacte type menu DSFR (précision sous le titre)`,"alice-2ter":`Allégée à barre par partie (2 ter Alice)`,"compact-unnumbered":`Compacte sans numéro`,detailed:`Détaillée initiale (#2940)`}},options:[`compact-numbered`,`compact-stacked`,`alice-2ter`,`compact-unnumbered`,`detailed`]},withError:{name:`Afficher une étape à corriger`,control:`boolean`}},render:e=>({components:{NavEtapes:P},setup(){let i=z(`OFF-2026-0151`),a=t({...JSON.parse(JSON.stringify(i)),languesListe:[{langue:`Anglais`,niveau:``}]}),o=r(()=>e.withError?a:i);return{args:e,currentOffer:o,activeStep:n(`poste`),previewStepNumber:r(()=>w(o.value).length+1)}},template:`
      <div style="width: 17rem; padding: 1rem; border-right: 1px solid var(--border-default-grey); background: var(--background-default-grey);">
        <NavEtapes
          :offre="currentOffer"
          :active="args.withError ? 'profil' : activeStep"
          :groupe="'annonce'"
          :apercu="{ n: previewStepNumber, actif: false }"
          :variant="args.variant"
          @choisir="(id) => { activeStep = id }"
        />
      </div>
    `})},H={name:`2. Compétences et niveaux attendus`,args:{selectorMode:`segmented`},argTypes:{selectorMode:{name:`Sélecteur de niveau`,control:{type:`inline-radio`,labels:{segmented:`CspSegmentedControl (acté en réunion)`,buttons:`Boutons 1 2 3 encadrés`}},options:[`segmented`,`buttons`]}},render:e=>({components:{CspCheckbox:p,NiveauCompetence:M},setup(){return y.organisme.validationActive=!1,{args:e,skills:[`Maîtrise des outils de paie`,`Contrôle des éléments variables`,`Rigueur et confidentialité`,`Réglementation statutaire et indemnitaire`],selected:t({"Maîtrise des outils de paie":!0,"Contrôle des éléments variables":!0,"Rigueur et confidentialité":!0,"Réglementation statutaire et indemnitaire":!0}),levels:t({"Maîtrise des outils de paie":2,"Contrôle des éléments variables":void 0,"Rigueur et confidentialité":void 0,"Réglementation statutaire et indemnitaire":3})}},template:`
      <div style="max-width: 38rem; display: flex; flex-direction: column; gap: 0.75rem; background: var(--background-default-grey); padding: 1.25rem;">
        <div style="display: flex; justify-content: space-between; font-size: var(--csp-font-size-xs); color: var(--text-mention-grey);">
          <span>Savoir-faire</span>
          <span>Niveau attendu (1 notions, 2 maîtrise, 3 expertise)</span>
        </div>
        <div
          v-for="skill in skills"
          :key="skill"
          style="display: flex; align-items: center; justify-content: space-between; gap: 1rem;"
        >
          <CspCheckbox v-model="selected[skill]" :label="skill" />
          <NiveauCompetence
            v-if="selected[skill]"
            v-model="levels[skill]"
            :competence="skill"
            :mode="args.selectorMode"
          />
        </div>
      </div>
    `})},U={name:`3. Cadre unique, largeurs et pied de champ`,args:{layout:`single-column`,showError:!1},argTypes:{layout:{name:`Disposition des champs courts`,control:{type:`inline-radio`,labels:{"single-column":`Un champ par ligne, largeurs calibrées`,paired:`Champs courts côte à côte`}},options:[`single-column`,`paired`]},showError:{name:`Erreur en marge (sans décalage)`,control:`boolean`}},render:e=>({components:{ChampDate:L,ChampSimple:v,CspCombobox:d,CspInput:_,CspSelect:l,FieldRow:I},setup(){return y.organisme.validationActive=!1,a(S,n(`none`)),{args:e,title:n(`Gestionnaire de paie`),job:n(`Gestionnaire paie`),jobSearch:n(``),category:n(`B`),experience:n(`Confirmé (2 à 5 ans)`),education:n(`Bac + 2`),vacancyDate:n(`2027-01-15`),jobOptions:[{value:`Gestionnaire paie`,label:`Gestionnaire paie`},{value:`Chargé de recrutement`,label:`Chargé de recrutement`}],categoryOptions:[{value:`A+`,label:`A+`},{value:`A`,label:`A`},{value:`B`,label:`B`},{value:`C`,label:`C`}],experienceOptions:[{value:`Débutant accepté`,label:`Débutant accepté`},{value:`Confirmé (2 à 5 ans)`,label:`Confirmé (2 à 5 ans)`}],educationOptions:[{value:`Bac + 2`,label:`Bac + 2`},{value:`Bac + 3`,label:`Bac + 3`},{value:`Bac + 5`,label:`Bac + 5`}]}},template:`
      <div style="max-width: 44rem; display: flex; flex-direction: column; gap: 1.25rem; padding: 1.5rem 2rem; background: var(--background-default-grey);">
        <ChampSimple label="Intitulé de l'offre" obligatoire hint="Compréhensible hors de l'administration, sans sigle" :compteur="{ texte: title, max: 150 }">
          <CspInput v-model="title" label="Intitulé de l'offre" />
          <template #message>
            <p style="margin: 0.5rem 0 0; font-size: 0.75rem; color: var(--text-mention-grey);">
              {{ 'Publié sous la forme : ' }}<strong>{{ title }} (F/H)</strong>
            </p>
          </template>
        </ChampSimple>
        <ChampSimple label="Métier" obligatoire control-width="wide" :erreur="args.showError ? 'Ce champ est obligatoire.' : undefined">
          <CspCombobox v-model="job" v-model:search-term="jobSearch" label="Métier" :options="jobOptions" />
        </ChampSimple>
        <FieldRow v-if="args.layout === 'paired'" :cols="2">
          <ChampSimple label="Catégorie" obligatoire>
            <CspSelect v-model="category" label="Catégorie" :options="categoryOptions" />
          </ChampSimple>
          <ChampSimple label="Date de vacance" obligatoire>
            <ChampDate v-model="vacancyDate" label="Date de vacance" />
          </ChampSimple>
        </FieldRow>
        <template v-else>
          <ChampSimple label="Catégorie" obligatoire control-width="short">
            <CspSelect v-model="category" label="Catégorie" :options="categoryOptions" />
          </ChampSimple>
          <ChampSimple label="Date de vacance" obligatoire control-width="short">
            <ChampDate v-model="vacancyDate" label="Date de vacance" />
          </ChampSimple>
        </template>
        <FieldRow v-if="args.layout === 'paired'" :cols="2">
          <ChampSimple label="Niveau d'expérience">
            <CspSelect v-model="experience" label="Niveau d'expérience" :options="experienceOptions" />
          </ChampSimple>
          <ChampSimple label="Niveau d'études">
            <CspSelect v-model="education" label="Niveau d'études" :options="educationOptions" />
          </ChampSimple>
        </FieldRow>
        <template v-else>
          <ChampSimple label="Niveau d'expérience" control-width="medium">
            <CspSelect v-model="experience" label="Niveau d'expérience" :options="experienceOptions" />
          </ChampSimple>
          <ChampSimple label="Niveau d'études" control-width="medium">
            <CspSelect v-model="education" label="Niveau d'études" :options="educationOptions" />
          </ChampSimple>
        </template>
      </div>
    `})},W={name:`4. En-tête et barre d'actions fixe (enregistrement)`,args:{labelsMode:`explicit-save`},argTypes:{labelsMode:{name:`Libellés des boutons`,control:{type:`inline-radio`,labels:{autosave:`À chaque champ (Continuer / Fermer)`,"explicit-save":`À chaque étape (Enregistrer et continuer / Enregistrer et quitter)`}},options:[`autosave`,`explicit-save`]}},render:e=>({components:{CspBadge:s,CspButton:h},setup(){return{args:e,closeLabel:r(()=>e.labelsMode===`autosave`?`Fermer`:`Enregistrer et quitter`),nextLabel:r(()=>e.labelsMode===`autosave`?`Continuer`:`Enregistrer et continuer`)}},template:`
      <div style="max-width: 48rem; display: flex; flex-direction: column; gap: 2rem; background: var(--background-default-grey); padding: 1.5rem;">
        <div style="display: flex; flex-wrap: wrap; align-items: flex-start; justify-content: space-between; gap: 1rem; padding-bottom: 1.25rem; border-bottom: 1px solid var(--border-default-grey);">
          <div>
            <h2 style="margin: 0 0 0.5rem; font-size: var(--csp-font-size-xl); color: var(--text-title-grey);">Gestionnaire de paie (F/H)</h2>
            <p style="margin: 0; display: flex; flex-wrap: wrap; align-items: center; gap: 0.75rem; font-size: var(--csp-font-size-sm); color: var(--text-mention-grey);">
              <CspBadge label="Brouillon" type="new" size="sm" />
              Enregistré à 12:45
            </p>
          </div>
          <div style="display: flex; flex-wrap: wrap; align-items: center; gap: 0.5rem;">
            <CspButton label="Aperçu" variant="tertiary-no-outline" size="sm" />
            <CspButton :label="closeLabel" variant="tertiary-no-outline" size="sm" />
            <CspButton label="Vérifier et publier" size="sm" icon="ri:arrow-right-line" />
          </div>
        </div>
        <div style="display: flex; flex-wrap: wrap; align-items: center; gap: 0.75rem; padding-top: 1rem; border-top: 1px solid var(--border-default-grey);">
          <CspButton label="Précédent" variant="secondary" icon="ri:arrow-left-line" is-icon-left />
          <span style="flex: 1;" />
          <span style="font-size: var(--csp-font-size-sm); color: var(--text-mention-grey);">1 champ à remplir</span>
          <CspButton :label="nextLabel" icon="ri:arrow-right-line" />
        </div>
      </div>
    `})},G={name:`5. Page offre : blocs de lecture et modification`,args:{framing:`cards`},argTypes:{framing:{name:`Délimitation des sections`,control:{type:`inline-radio`,labels:{cards:`Sections encadrées sans arrondi (préférence réunion)`,dividers:`Filets horizontaux simples`}},options:[`cards`,`dividers`]}},render:e=>({components:{BlocEtape:N},setup(){let t=z(`OFF-2026-0158`);return a(S,n(`none`)),a(x,{ecran:n({nom:`offres`}),aller:()=>{},notifier:()=>{},flash:n(null)}),{args:e,offer:t}},template:`
      <div
        style="max-width: 44rem; display: flex; flex-direction: column; padding: 1.5rem;"
        :style="{ gap: args.framing === 'cards' ? '1.25rem' : '2rem', background: args.framing === 'cards' ? 'var(--background-alt-grey)' : 'var(--background-default-grey)' }"
      >
        <BlocEtape :offre="offer" partie="poste" :modifiable="true" :framed="args.framing === 'cards'" />
        <BlocEtape :offre="offer" partie="profil" :modifiable="true" :framed="args.framing === 'cards'" />
      </div>
    `})},K={name:`6. Lieux d'exercice sans cartes imbriquées (étape 4)`,render:()=>({components:{LieuxPoste:E},setup(){return y.organisme.validationActive=!1,a(S,n(`none`)),{offer:t({...JSON.parse(JSON.stringify(z(`OFF-2026-0158`))),lieux:[{adresse:`1 rue de la Cité administrative, 31000 Toulouse`,ville:`Toulouse (31)`,geo:`43,6106 · 1,4436`,affectation:`Cité administrative, bâtiment B`},{adresse:`520 allée Henri II de Montmorency, 34000 Montpellier`,ville:`Montpellier (34)`,geo:`43,6119 · 3,8999`,affectation:`Site de la Pompignane`}]})}},template:`
      <div style="max-width: 44rem; padding: 1.5rem 2rem; background: var(--background-default-grey);">
        <LieuxPoste :offre="offer" />
      </div>
    `})},q=[`EtapesFormulaire`,`NiveauxCompetences`,`LargeursChamps`,`BarreActionsAutosave`,`SectionLectureOffre`,`LieuxExercice`],V.parameters={...V.parameters,docs:{...V.parameters?.docs,source:{originalSource:`{
  name: '1. Liste des étapes (navigation)',
  args: {
    variant: 'compact-numbered',
    withError: false
  },
  argTypes: {
    variant: {
      name: 'Présentation des étapes',
      control: {
        type: 'inline-radio',
        labels: {
          'compact-numbered': 'Compacte type menu DSFR',
          'compact-stacked': 'Compacte type menu DSFR (précision sous le titre)',
          'alice-2ter': 'Allégée à barre par partie (2 ter Alice)',
          'compact-unnumbered': 'Compacte sans numéro',
          'detailed': 'Détaillée initiale (#2940)'
        }
      },
      options: ['compact-numbered', 'compact-stacked', 'alice-2ter', 'compact-unnumbered', 'detailed'] satisfies StepperVariant[]
    },
    withError: {
      name: 'Afficher une étape à corriger',
      control: 'boolean'
    }
  },
  render: args => ({
    components: {
      NavEtapes
    },
    setup() {
      const draftOffer = findOffer('OFF-2026-0151');
      const correctionOffer = reactive({
        ...(JSON.parse(JSON.stringify(draftOffer)) as Offre),
        languesListe: [{
          langue: 'Anglais',
          niveau: ''
        }]
      });
      const currentOffer = computed(() => args.withError ? correctionOffer : draftOffer);
      const activeStep = ref<PartieOffre>('poste');
      const previewStepNumber = computed(() => etapesDe(currentOffer.value).length + 1);
      return {
        args,
        currentOffer,
        activeStep,
        previewStepNumber
      };
    },
    template: \`
      <div style="width: 17rem; padding: 1rem; border-right: 1px solid var(--border-default-grey); background: var(--background-default-grey);">
        <NavEtapes
          :offre="currentOffer"
          :active="args.withError ? 'profil' : activeStep"
          :groupe="'annonce'"
          :apercu="{ n: previewStepNumber, actif: false }"
          :variant="args.variant"
          @choisir="(id) => { activeStep = id }"
        />
      </div>
    \`
  })
}`,...V.parameters?.docs?.source}}},H.parameters={...H.parameters,docs:{...H.parameters?.docs,source:{originalSource:`{
  name: '2. Compétences et niveaux attendus',
  args: {
    selectorMode: 'segmented'
  },
  argTypes: {
    selectorMode: {
      name: 'Sélecteur de niveau',
      control: {
        type: 'inline-radio',
        labels: {
          segmented: 'CspSegmentedControl (acté en réunion)',
          buttons: 'Boutons 1 2 3 encadrés'
        }
      },
      options: ['segmented', 'buttons']
    }
  },
  render: args => ({
    components: {
      CspCheckbox,
      NiveauCompetence
    },
    setup() {
      db.organisme.validationActive = false;
      const skills = ['Maîtrise des outils de paie', 'Contrôle des éléments variables', 'Rigueur et confidentialité', 'Réglementation statutaire et indemnitaire'];
      const selected = reactive<Record<string, boolean>>({
        'Maîtrise des outils de paie': true,
        'Contrôle des éléments variables': true,
        'Rigueur et confidentialité': true,
        'Réglementation statutaire et indemnitaire': true
      });
      const levels = reactive<Record<string, number | undefined>>({
        'Maîtrise des outils de paie': 2,
        'Contrôle des éléments variables': undefined,
        'Rigueur et confidentialité': undefined,
        'Réglementation statutaire et indemnitaire': 3
      });
      return {
        args,
        skills,
        selected,
        levels
      };
    },
    template: \`
      <div style="max-width: 38rem; display: flex; flex-direction: column; gap: 0.75rem; background: var(--background-default-grey); padding: 1.25rem;">
        <div style="display: flex; justify-content: space-between; font-size: var(--csp-font-size-xs); color: var(--text-mention-grey);">
          <span>Savoir-faire</span>
          <span>Niveau attendu (1 notions, 2 maîtrise, 3 expertise)</span>
        </div>
        <div
          v-for="skill in skills"
          :key="skill"
          style="display: flex; align-items: center; justify-content: space-between; gap: 1rem;"
        >
          <CspCheckbox v-model="selected[skill]" :label="skill" />
          <NiveauCompetence
            v-if="selected[skill]"
            v-model="levels[skill]"
            :competence="skill"
            :mode="args.selectorMode"
          />
        </div>
      </div>
    \`
  })
}`,...H.parameters?.docs?.source}}},U.parameters={...U.parameters,docs:{...U.parameters?.docs,source:{originalSource:`{
  name: '3. Cadre unique, largeurs et pied de champ',
  args: {
    layout: 'single-column',
    showError: false
  },
  argTypes: {
    layout: {
      name: 'Disposition des champs courts',
      control: {
        type: 'inline-radio',
        labels: {
          'single-column': 'Un champ par ligne, largeurs calibrées',
          'paired': 'Champs courts côte à côte'
        }
      },
      options: ['single-column', 'paired']
    },
    showError: {
      name: 'Erreur en marge (sans décalage)',
      control: 'boolean'
    }
  },
  render: args => ({
    components: {
      ChampDate,
      ChampSimple,
      CspCombobox,
      CspInput,
      CspSelect,
      FieldRow
    },
    setup() {
      db.organisme.validationActive = false;
      provide(AUTHORIZATION_MARK, ref('none'));
      const title = ref('Gestionnaire de paie');
      const job = ref<string | null>('Gestionnaire paie');
      const jobSearch = ref('');
      const category = ref('B');
      const experience = ref('Confirmé (2 à 5 ans)');
      const education = ref('Bac + 2');
      const vacancyDate = ref('2027-01-15');
      const jobOptions = [{
        value: 'Gestionnaire paie',
        label: 'Gestionnaire paie'
      }, {
        value: 'Chargé de recrutement',
        label: 'Chargé de recrutement'
      }];
      const categoryOptions = [{
        value: 'A+',
        label: 'A+'
      }, {
        value: 'A',
        label: 'A'
      }, {
        value: 'B',
        label: 'B'
      }, {
        value: 'C',
        label: 'C'
      }];
      const experienceOptions = [{
        value: 'Débutant accepté',
        label: 'Débutant accepté'
      }, {
        value: 'Confirmé (2 à 5 ans)',
        label: 'Confirmé (2 à 5 ans)'
      }];
      const educationOptions = [{
        value: 'Bac + 2',
        label: 'Bac + 2'
      }, {
        value: 'Bac + 3',
        label: 'Bac + 3'
      }, {
        value: 'Bac + 5',
        label: 'Bac + 5'
      }];
      return {
        args,
        title,
        job,
        jobSearch,
        category,
        experience,
        education,
        vacancyDate,
        jobOptions,
        categoryOptions,
        experienceOptions,
        educationOptions
      };
    },
    template: \`
      <div style="max-width: 44rem; display: flex; flex-direction: column; gap: 1.25rem; padding: 1.5rem 2rem; background: var(--background-default-grey);">
        <ChampSimple label="Intitulé de l'offre" obligatoire hint="Compréhensible hors de l'administration, sans sigle" :compteur="{ texte: title, max: 150 }">
          <CspInput v-model="title" label="Intitulé de l'offre" />
          <template #message>
            <p style="margin: 0.5rem 0 0; font-size: 0.75rem; color: var(--text-mention-grey);">
              {{ 'Publié sous la forme : ' }}<strong>{{ title }} (F/H)</strong>
            </p>
          </template>
        </ChampSimple>
        <ChampSimple label="Métier" obligatoire control-width="wide" :erreur="args.showError ? 'Ce champ est obligatoire.' : undefined">
          <CspCombobox v-model="job" v-model:search-term="jobSearch" label="Métier" :options="jobOptions" />
        </ChampSimple>
        <FieldRow v-if="args.layout === 'paired'" :cols="2">
          <ChampSimple label="Catégorie" obligatoire>
            <CspSelect v-model="category" label="Catégorie" :options="categoryOptions" />
          </ChampSimple>
          <ChampSimple label="Date de vacance" obligatoire>
            <ChampDate v-model="vacancyDate" label="Date de vacance" />
          </ChampSimple>
        </FieldRow>
        <template v-else>
          <ChampSimple label="Catégorie" obligatoire control-width="short">
            <CspSelect v-model="category" label="Catégorie" :options="categoryOptions" />
          </ChampSimple>
          <ChampSimple label="Date de vacance" obligatoire control-width="short">
            <ChampDate v-model="vacancyDate" label="Date de vacance" />
          </ChampSimple>
        </template>
        <FieldRow v-if="args.layout === 'paired'" :cols="2">
          <ChampSimple label="Niveau d'expérience">
            <CspSelect v-model="experience" label="Niveau d'expérience" :options="experienceOptions" />
          </ChampSimple>
          <ChampSimple label="Niveau d'études">
            <CspSelect v-model="education" label="Niveau d'études" :options="educationOptions" />
          </ChampSimple>
        </FieldRow>
        <template v-else>
          <ChampSimple label="Niveau d'expérience" control-width="medium">
            <CspSelect v-model="experience" label="Niveau d'expérience" :options="experienceOptions" />
          </ChampSimple>
          <ChampSimple label="Niveau d'études" control-width="medium">
            <CspSelect v-model="education" label="Niveau d'études" :options="educationOptions" />
          </ChampSimple>
        </template>
      </div>
    \`
  })
}`,...U.parameters?.docs?.source}}},W.parameters={...W.parameters,docs:{...W.parameters?.docs,source:{originalSource:`{
  name: '4. En-tête et barre d\\'actions fixe (enregistrement)',
  args: {
    labelsMode: 'explicit-save'
  },
  argTypes: {
    labelsMode: {
      name: 'Libellés des boutons',
      control: {
        type: 'inline-radio',
        labels: {
          'autosave': 'À chaque champ (Continuer / Fermer)',
          'explicit-save': 'À chaque étape (Enregistrer et continuer / Enregistrer et quitter)'
        }
      },
      options: ['autosave', 'explicit-save']
    }
  },
  render: args => ({
    components: {
      CspBadge,
      CspButton
    },
    setup() {
      const closeLabel = computed(() => args.labelsMode === 'autosave' ? 'Fermer' : 'Enregistrer et quitter');
      const nextLabel = computed(() => args.labelsMode === 'autosave' ? 'Continuer' : 'Enregistrer et continuer');
      return {
        args,
        closeLabel,
        nextLabel
      };
    },
    template: \`
      <div style="max-width: 48rem; display: flex; flex-direction: column; gap: 2rem; background: var(--background-default-grey); padding: 1.5rem;">
        <div style="display: flex; flex-wrap: wrap; align-items: flex-start; justify-content: space-between; gap: 1rem; padding-bottom: 1.25rem; border-bottom: 1px solid var(--border-default-grey);">
          <div>
            <h2 style="margin: 0 0 0.5rem; font-size: var(--csp-font-size-xl); color: var(--text-title-grey);">Gestionnaire de paie (F/H)</h2>
            <p style="margin: 0; display: flex; flex-wrap: wrap; align-items: center; gap: 0.75rem; font-size: var(--csp-font-size-sm); color: var(--text-mention-grey);">
              <CspBadge label="Brouillon" type="new" size="sm" />
              Enregistré à 12:45
            </p>
          </div>
          <div style="display: flex; flex-wrap: wrap; align-items: center; gap: 0.5rem;">
            <CspButton label="Aperçu" variant="tertiary-no-outline" size="sm" />
            <CspButton :label="closeLabel" variant="tertiary-no-outline" size="sm" />
            <CspButton label="Vérifier et publier" size="sm" icon="ri:arrow-right-line" />
          </div>
        </div>
        <div style="display: flex; flex-wrap: wrap; align-items: center; gap: 0.75rem; padding-top: 1rem; border-top: 1px solid var(--border-default-grey);">
          <CspButton label="Précédent" variant="secondary" icon="ri:arrow-left-line" is-icon-left />
          <span style="flex: 1;" />
          <span style="font-size: var(--csp-font-size-sm); color: var(--text-mention-grey);">1 champ à remplir</span>
          <CspButton :label="nextLabel" icon="ri:arrow-right-line" />
        </div>
      </div>
    \`
  })
}`,...W.parameters?.docs?.source}}},G.parameters={...G.parameters,docs:{...G.parameters?.docs,source:{originalSource:`{
  name: '5. Page offre : blocs de lecture et modification',
  args: {
    framing: 'cards'
  },
  argTypes: {
    framing: {
      name: 'Délimitation des sections',
      control: {
        type: 'inline-radio',
        labels: {
          cards: 'Sections encadrées sans arrondi (préférence réunion)',
          dividers: 'Filets horizontaux simples'
        }
      },
      options: ['cards', 'dividers']
    }
  },
  render: args => ({
    components: {
      BlocEtape
    },
    setup() {
      const offer = findOffer('OFF-2026-0158');
      provide(AUTHORIZATION_MARK, ref('none'));
      provide(NAV, {
        ecran: ref<Ecran>({
          nom: 'offres'
        }),
        aller: () => {},
        notifier: () => {},
        flash: ref(null)
      });
      return {
        args,
        offer
      };
    },
    template: \`
      <div
        style="max-width: 44rem; display: flex; flex-direction: column; padding: 1.5rem;"
        :style="{ gap: args.framing === 'cards' ? '1.25rem' : '2rem', background: args.framing === 'cards' ? 'var(--background-alt-grey)' : 'var(--background-default-grey)' }"
      >
        <BlocEtape :offre="offer" partie="poste" :modifiable="true" :framed="args.framing === 'cards'" />
        <BlocEtape :offre="offer" partie="profil" :modifiable="true" :framed="args.framing === 'cards'" />
      </div>
    \`
  })
}`,...G.parameters?.docs?.source}}},K.parameters={...K.parameters,docs:{...K.parameters?.docs,source:{originalSource:`{
  name: '6. Lieux d\\'exercice sans cartes imbriquées (étape 4)',
  render: () => ({
    components: {
      LieuxPoste
    },
    setup() {
      db.organisme.validationActive = false;
      provide(AUTHORIZATION_MARK, ref('none'));
      const offer = reactive({
        ...(JSON.parse(JSON.stringify(findOffer('OFF-2026-0158'))) as Offre),
        lieux: [{
          adresse: '1 rue de la Cité administrative, 31000 Toulouse',
          ville: 'Toulouse (31)',
          geo: '43,6106 · 1,4436',
          affectation: 'Cité administrative, bâtiment B'
        }, {
          adresse: '520 allée Henri II de Montmorency, 34000 Montpellier',
          ville: 'Montpellier (34)',
          geo: '43,6119 · 3,8999',
          affectation: 'Site de la Pompignane'
        }]
      });
      return {
        offer
      };
    },
    template: \`
      <div style="max-width: 44rem; padding: 1.5rem 2rem; background: var(--background-default-grey);">
        <LieuxPoste :offre="offer" />
      </div>
    \`
  })
}`,...K.parameters?.docs?.source}}}})))()}J();export{W as BarreActionsAutosave,V as EtapesFormulaire,U as LargeursChamps,K as LieuxExercice,H as NiveauxCompetences,G as SectionLectureOffre,q as __namedExportsOrder,B as default};