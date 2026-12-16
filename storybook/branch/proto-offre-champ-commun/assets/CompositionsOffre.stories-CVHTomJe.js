import{n as e}from"./rolldown-runtime-Dxh6kD9_.js";import{A as t,Mt as n,Pt as r,it as i,m as a}from"./iframe-3kbDXK2W.js";import{n as o,t as s}from"./CspBadge-5dliAr59.js";import{n as c,t as l}from"./CspSelect-CWMnLamT.js";import{n as u,t as d}from"./CspCombobox-BTndq6Sv.js";import{n as f,t as p}from"./CspCheckbox-BELqVCBU.js";import{n as m,t as h}from"./CspButton-B-yi042p.js";import{n as g,t as _}from"./CspInput-Dk8lr08V.js";import{n as v,t as y}from"./CspSegmentedControl-8zNlm5T7.js";import{Nt as b,Pt as x,S,Z as C,_ as w,d as T,f as E,g as D,h as O,i as k,n as A,nt as j,r as M,t as N,v as P,w as F,x as I}from"./NavEtapes-DMiwUMw2.js";function L(e){let t=C.offres.find(t=>t.id===e);if(!t)throw Error(`Missing demo offer ${e}`);return t}var R,z,B,V,H,U,W;function G(){return(G=e((()=>{a(),o(),m(),f(),u(),g(),v(),c(),x(),k(),D(),P(),F(),A(),E(),j(),R={title:`Prototypes/Offre (sans autorisation)/Compositions`,id:`prototypes-offre-compositions`,parameters:{layout:`padded`,docs:{description:{component:`Briques du formulaire d'offre et de la page de lecture exposées isolément selon DDR-001, sans circuit d'autorisation, pour comparer chaque option séparément.`}}}},z={name:`1. Liste des étapes (navigation)`,args:{variant:`compact-numbered`,withError:!1},argTypes:{variant:{name:`Présentation des étapes`,control:{type:`inline-radio`,labels:{"compact-numbered":`Compacte numérotée`,"compact-unnumbered":`Compacte sans numéro`,detailed:`Détaillée initiale`}},options:[`compact-numbered`,`compact-unnumbered`,`detailed`]},withError:{name:`Afficher une étape à corriger`,control:`boolean`}},render:e=>({components:{NavEtapes:N},setup(){let n=L(`OFF-2026-0151`),i=L(`OFF-2026-0153`);return{args:e,currentOffer:t(()=>e.withError?i:n),activeStep:r(e.withError?`cadre`:`poste`),isCompact:t(()=>e.variant!==`detailed`),showNumbers:t(()=>e.variant===`compact-numbered`)}},template:`
      <div style="width: 16rem; padding: 1rem; border-right: 1px solid var(--border-default-grey); background: var(--background-default-grey);">
        <NavEtapes
          :offre="currentOffer"
          :active="args.withError ? 'cadre' : activeStep"
          :groupe="'annonce'"
          :apercu="{ n: 9, actif: false }"
          :compact="isCompact"
          :show-numbers="showNumbers"
          @choisir="(id) => { activeStep = id }"
        />
      </div>
    `})},B={name:`2. Compétences et niveaux attendus`,args:{selectorMode:`segmented`},argTypes:{selectorMode:{name:`Sélecteur de niveau`,control:{type:`inline-radio`,labels:{segmented:`CspSegmentedControl (acté en réunion)`,buttons:`Boutons 1 2 3 encadrés`}},options:[`segmented`,`buttons`]}},render:e=>({components:{CspCheckbox:p,CspSegmentedControl:y,NiveauCompetence:T},setup(){return{args:e,skills:[`Maîtrise des outils de paie`,`Contrôle des éléments variables`,`Rigueur et confidentialité`,`Réglementation statutaire et indemnitaire`],selected:n({"Maîtrise des outils de paie":!0,"Contrôle des éléments variables":!0,"Rigueur et confidentialité":!0,"Réglementation statutaire et indemnitaire":!0}),segmentedLevels:n({"Maîtrise des outils de paie":`2`,"Contrôle des éléments variables":`none`,"Rigueur et confidentialité":`none`,"Réglementation statutaire et indemnitaire":`3`}),buttonLevels:n({"Maîtrise des outils de paie":2,"Contrôle des éléments variables":void 0,"Rigueur et confidentialité":void 0,"Réglementation statutaire et indemnitaire":3}),segmentedOptions:[{value:`none`,label:`Aucun`},{value:`1`,label:`1`},{value:`2`,label:`2`},{value:`3`,label:`3`}]}},template:`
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
          <CspSegmentedControl
            v-if="selected[skill] && args.selectorMode === 'segmented'"
            v-model="segmentedLevels[skill]"
            :options="segmentedOptions"
            :legend="'Niveau attendu pour ' + skill"
            hide-legend
            size="sm"
          />
          <NiveauCompetence
            v-else-if="selected[skill]"
            v-model="buttonLevels[skill]"
            :competence="skill"
          />
        </div>
      </div>
    `})},V={name:`3. Disposition et largeurs des champs`,args:{layout:`single-column`,showError:!1},argTypes:{layout:{name:`Disposition des champs courts`,control:{type:`inline-radio`,labels:{"single-column":`Un champ par ligne, largeurs calibrées`,paired:`Champs courts côte à côte`}},options:[`single-column`,`paired`]},showError:{name:`Erreur en marge (sans décalage)`,control:`boolean`}},render:e=>({components:{ChampDate:O,ChampSimple:w,CspCombobox:d,CspInput:_,CspSelect:l,FieldRow:b},setup(){return i(I,r(`none`)),{args:e,title:r(`Gestionnaire de paie`),job:r(`Gestionnaire paie`),jobSearch:r(``),category:r(`B`),experience:r(`Confirmé (2 à 5 ans)`),education:r(`Bac + 2`),vacancyDate:r(`2027-01-15`),jobOptions:[{value:`Gestionnaire paie`,label:`Gestionnaire paie`},{value:`Chargé de recrutement`,label:`Chargé de recrutement`}],categoryOptions:[{value:`A+`,label:`A+`},{value:`A`,label:`A`},{value:`B`,label:`B`},{value:`C`,label:`C`}],experienceOptions:[{value:`Débutant accepté`,label:`Débutant accepté`},{value:`Confirmé (2 à 5 ans)`,label:`Confirmé (2 à 5 ans)`}],educationOptions:[{value:`Bac + 2`,label:`Bac + 2`},{value:`Bac + 3`,label:`Bac + 3`},{value:`Bac + 5`,label:`Bac + 5`}]}},template:`
      <div style="max-width: 44rem; display: flex; flex-direction: column; gap: 1.25rem; padding: 1.5rem 2rem; background: var(--background-default-grey);">
        <ChampSimple label="Intitulé de l'offre" obligatoire hint="Compréhensible hors de l'administration, sans sigle">
          <CspInput v-model="title" label="Intitulé de l'offre" />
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
    `})},H={name:`4. En-tête et barre d'actions (autosave)`,args:{labelsMode:`autosave`},argTypes:{labelsMode:{name:`Libellés des boutons`,control:{type:`inline-radio`,labels:{autosave:`Continuer / Fermer (autosave)`,"explicit-save":`Enregistrer et continuer / Enregistrer et quitter`}},options:[`autosave`,`explicit-save`]}},render:e=>({components:{CspBadge:s,CspButton:h},setup(){return{args:e,closeLabel:t(()=>e.labelsMode===`autosave`?`Fermer`:`Enregistrer et quitter`),nextLabel:t(()=>e.labelsMode===`autosave`?`Continuer`:`Enregistrer et continuer`)}},template:`
      <div style="max-width: 48rem; display: flex; flex-direction: column; gap: 2rem; background: var(--background-default-grey); padding: 1.5rem;">
        <div style="display: flex; align-items: flex-start; justify-content: space-between; gap: 1rem; padding-bottom: 1.25rem; border-bottom: 1px solid var(--border-default-grey);">
          <div>
            <h2 style="margin: 0 0 0.5rem; font-size: var(--csp-font-size-xl); color: var(--text-title-grey);">Gestionnaire de paie (F/H)</h2>
            <p style="margin: 0; display: flex; align-items: center; gap: 0.75rem; font-size: var(--csp-font-size-sm); color: var(--text-mention-grey);">
              <CspBadge label="Brouillon" type="new" size="sm" />
              Enregistré à 12:45
            </p>
          </div>
          <div style="display: flex; align-items: center; gap: 0.5rem;">
            <CspButton label="Aperçu" variant="tertiary-no-outline" size="sm" />
            <CspButton :label="closeLabel" variant="tertiary-no-outline" size="sm" />
          </div>
        </div>
        <div style="display: flex; align-items: center; gap: 0.75rem; padding-top: 1rem; border-top: 1px solid var(--border-default-grey);">
          <CspButton label="Précédent" variant="secondary" icon="ri:arrow-left-line" is-icon-left />
          <span style="flex: 1;" />
          <span style="font-size: var(--csp-font-size-sm); color: var(--text-mention-grey);">1 champ à remplir</span>
          <CspButton :label="nextLabel" icon="ri:arrow-right-line" />
        </div>
      </div>
    `})},U={name:`5. Page offre : section de lecture`,args:{framing:`cards`},argTypes:{framing:{name:`Délimitation des sections`,control:{type:`inline-radio`,labels:{cards:`Sections encadrées sans arrondi (préférence réunion)`,dividers:`Filets horizontaux simples`}},options:[`cards`,`dividers`]}},render:e=>({components:{BlocEtape:M},setup(){let t=L(`OFF-2026-0158`);return i(I,r(`none`)),i(S,{ecran:r({nom:`offres`}),aller:()=>{},notifier:()=>{},flash:r(null)}),{args:e,offer:t}},template:`
      <div
        style="max-width: 44rem; display: flex; flex-direction: column; padding: 1.5rem;"
        :style="{ gap: args.framing === 'cards' ? '1.25rem' : '2rem', background: args.framing === 'cards' ? 'var(--background-alt-grey)' : 'var(--background-default-grey)' }"
      >
        <BlocEtape :offre="offer" partie="poste" :modifiable="true" :framed="args.framing === 'cards'" />
        <BlocEtape :offre="offer" partie="profil" :modifiable="true" :framed="args.framing === 'cards'" />
      </div>
    `})},W=[`EtapesFormulaire`,`NiveauxCompetences`,`LargeursChamps`,`BarreActionsAutosave`,`SectionLectureOffre`],z.parameters={...z.parameters,docs:{...z.parameters?.docs,source:{originalSource:`{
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
          'compact-numbered': 'Compacte numérotée',
          'compact-unnumbered': 'Compacte sans numéro',
          'detailed': 'Détaillée initiale'
        }
      },
      options: ['compact-numbered', 'compact-unnumbered', 'detailed']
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
      const correctionOffer = findOffer('OFF-2026-0153');
      const currentOffer = computed(() => args.withError ? correctionOffer : draftOffer);
      const activeStep = ref<'poste' | 'cadre'>(args.withError ? 'cadre' : 'poste');
      const isCompact = computed(() => args.variant !== 'detailed');
      const showNumbers = computed(() => args.variant === 'compact-numbered');
      return {
        args,
        currentOffer,
        activeStep,
        isCompact,
        showNumbers
      };
    },
    template: \`
      <div style="width: 16rem; padding: 1rem; border-right: 1px solid var(--border-default-grey); background: var(--background-default-grey);">
        <NavEtapes
          :offre="currentOffer"
          :active="args.withError ? 'cadre' : activeStep"
          :groupe="'annonce'"
          :apercu="{ n: 9, actif: false }"
          :compact="isCompact"
          :show-numbers="showNumbers"
          @choisir="(id) => { activeStep = id }"
        />
      </div>
    \`
  })
}`,...z.parameters?.docs?.source}}},B.parameters={...B.parameters,docs:{...B.parameters?.docs,source:{originalSource:`{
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
      CspSegmentedControl,
      NiveauCompetence
    },
    setup() {
      const skills = ['Maîtrise des outils de paie', 'Contrôle des éléments variables', 'Rigueur et confidentialité', 'Réglementation statutaire et indemnitaire'];
      const selected = reactive<Record<string, boolean>>({
        'Maîtrise des outils de paie': true,
        'Contrôle des éléments variables': true,
        'Rigueur et confidentialité': true,
        'Réglementation statutaire et indemnitaire': true
      });
      const segmentedLevels = reactive<Record<string, string>>({
        'Maîtrise des outils de paie': '2',
        'Contrôle des éléments variables': 'none',
        'Rigueur et confidentialité': 'none',
        'Réglementation statutaire et indemnitaire': '3'
      });
      const buttonLevels = reactive<Record<string, number | undefined>>({
        'Maîtrise des outils de paie': 2,
        'Contrôle des éléments variables': undefined,
        'Rigueur et confidentialité': undefined,
        'Réglementation statutaire et indemnitaire': 3
      });
      const segmentedOptions = [{
        value: 'none',
        label: 'Aucun'
      }, {
        value: '1',
        label: '1'
      }, {
        value: '2',
        label: '2'
      }, {
        value: '3',
        label: '3'
      }];
      return {
        args,
        skills,
        selected,
        segmentedLevels,
        buttonLevels,
        segmentedOptions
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
          <CspSegmentedControl
            v-if="selected[skill] && args.selectorMode === 'segmented'"
            v-model="segmentedLevels[skill]"
            :options="segmentedOptions"
            :legend="'Niveau attendu pour ' + skill"
            hide-legend
            size="sm"
          />
          <NiveauCompetence
            v-else-if="selected[skill]"
            v-model="buttonLevels[skill]"
            :competence="skill"
          />
        </div>
      </div>
    \`
  })
}`,...B.parameters?.docs?.source}}},V.parameters={...V.parameters,docs:{...V.parameters?.docs,source:{originalSource:`{
  name: '3. Disposition et largeurs des champs',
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
        <ChampSimple label="Intitulé de l'offre" obligatoire hint="Compréhensible hors de l'administration, sans sigle">
          <CspInput v-model="title" label="Intitulé de l'offre" />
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
}`,...V.parameters?.docs?.source}}},H.parameters={...H.parameters,docs:{...H.parameters?.docs,source:{originalSource:`{
  name: '4. En-tête et barre d\\'actions (autosave)',
  args: {
    labelsMode: 'autosave'
  },
  argTypes: {
    labelsMode: {
      name: 'Libellés des boutons',
      control: {
        type: 'inline-radio',
        labels: {
          'autosave': 'Continuer / Fermer (autosave)',
          'explicit-save': 'Enregistrer et continuer / Enregistrer et quitter'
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
        <div style="display: flex; align-items: flex-start; justify-content: space-between; gap: 1rem; padding-bottom: 1.25rem; border-bottom: 1px solid var(--border-default-grey);">
          <div>
            <h2 style="margin: 0 0 0.5rem; font-size: var(--csp-font-size-xl); color: var(--text-title-grey);">Gestionnaire de paie (F/H)</h2>
            <p style="margin: 0; display: flex; align-items: center; gap: 0.75rem; font-size: var(--csp-font-size-sm); color: var(--text-mention-grey);">
              <CspBadge label="Brouillon" type="new" size="sm" />
              Enregistré à 12:45
            </p>
          </div>
          <div style="display: flex; align-items: center; gap: 0.5rem;">
            <CspButton label="Aperçu" variant="tertiary-no-outline" size="sm" />
            <CspButton :label="closeLabel" variant="tertiary-no-outline" size="sm" />
          </div>
        </div>
        <div style="display: flex; align-items: center; gap: 0.75rem; padding-top: 1rem; border-top: 1px solid var(--border-default-grey);">
          <CspButton label="Précédent" variant="secondary" icon="ri:arrow-left-line" is-icon-left />
          <span style="flex: 1;" />
          <span style="font-size: var(--csp-font-size-sm); color: var(--text-mention-grey);">1 champ à remplir</span>
          <CspButton :label="nextLabel" icon="ri:arrow-right-line" />
        </div>
      </div>
    \`
  })
}`,...H.parameters?.docs?.source}}},U.parameters={...U.parameters,docs:{...U.parameters?.docs,source:{originalSource:`{
  name: '5. Page offre : section de lecture',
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
}`,...U.parameters?.docs?.source}}}})))()}G();export{H as BarreActionsAutosave,z as EtapesFormulaire,V as LargeursChamps,B as NiveauxCompetences,U as SectionLectureOffre,W as __namedExportsOrder,R as default};