import type { StoryObj } from '@storybook/vue3-vite'
import type { PartieOffre } from './variants/mvp/etapes'
import type { Ecran, StepperVariant } from './variants/mvp/nav'
import type { Offre } from './variants/mvp/store'
import { computed, provide, reactive, ref } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCheckbox from '@/components/base/CspCheckbox/CspCheckbox.vue'
import CspCombobox from '@/components/base/CspCombobox/CspCombobox.vue'
import CspInput from '@/components/base/CspInput/CspInput.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'
import FieldRow from './shared/FieldRow.vue'
import BlocEtape from './variants/mvp/BlocEtape.vue'
import ChampDate from './variants/mvp/ChampDate.vue'
import ChampSimple from './variants/mvp/ChampSimple.vue'
import { etapesDe } from './variants/mvp/etapes'
import LieuxPoste from './variants/mvp/LieuxPoste.vue'
import { AUTHORIZATION_MARK, NAV } from './variants/mvp/nav'
import NavEtapes from './variants/mvp/NavEtapes.vue'
import NiveauCompetence from './variants/mvp/NiveauCompetence.vue'
import { db } from './variants/mvp/store'

function findOffer(id: string): Offre {
  db.organisme.validationActive = false
  const offer = db.offres.find(o => o.id === id)
  if (!offer) {
    throw new Error(`Missing demo offer ${id}`)
  }
  return offer
}

const meta = {
  title: 'Prototypes/Offre (sans autorisation)/Compositions',
  id: 'prototypes-offre-compositions',
  parameters: {
    layout: 'padded',
    docs: {
      description: {
        component: 'Briques du formulaire d\'offre et de la page de lecture exposées isolément, sans circuit d\'autorisation, pour comparer chaque option séparément.',
      },
    },
  },
}

export default meta

export const EtapesFormulaire: StoryObj<{ variant: StepperVariant, withError: boolean }> = {
  name: '1. Liste des étapes (navigation)',
  args: {
    variant: 'compact-numbered',
    withError: false,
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
          'detailed': 'Détaillée initiale (#2940)',
        },
      },
      options: ['compact-numbered', 'compact-stacked', 'alice-2ter', 'compact-unnumbered', 'detailed'] satisfies StepperVariant[],
    },
    withError: {
      name: 'Afficher une étape à corriger',
      control: 'boolean',
    },
  },
  render: args => ({
    components: { NavEtapes },
    setup() {
      const draftOffer = findOffer('OFF-2026-0151')
      const correctionOffer = reactive({
        ...JSON.parse(JSON.stringify(draftOffer)) as Offre,
        languesListe: [{ langue: 'Anglais', niveau: '' }],
      })
      const currentOffer = computed(() => (args.withError ? correctionOffer : draftOffer))
      const activeStep = ref<PartieOffre>('poste')
      const previewStepNumber = computed(() => etapesDe(currentOffer.value).length + 1)
      return { args, currentOffer, activeStep, previewStepNumber }
    },
    template: `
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
    `,
  }),
}

type LevelSelectorMode = 'segmented' | 'buttons'

export const NiveauxCompetences: StoryObj<{ selectorMode: LevelSelectorMode }> = {
  name: '2. Compétences et niveaux attendus',
  args: {
    selectorMode: 'segmented',
  },
  argTypes: {
    selectorMode: {
      name: 'Sélecteur de niveau',
      control: {
        type: 'inline-radio',
        labels: {
          segmented: 'CspSegmentedControl (acté en réunion)',
          buttons: 'Boutons 1 2 3 encadrés',
        },
      },
      options: ['segmented', 'buttons'],
    },
  },
  render: args => ({
    components: { CspCheckbox, NiveauCompetence },
    setup() {
      db.organisme.validationActive = false
      const skills = [
        'Maîtrise des outils de paie',
        'Contrôle des éléments variables',
        'Rigueur et confidentialité',
        'Réglementation statutaire et indemnitaire',
      ]
      const selected = reactive<Record<string, boolean>>({
        'Maîtrise des outils de paie': true,
        'Contrôle des éléments variables': true,
        'Rigueur et confidentialité': true,
        'Réglementation statutaire et indemnitaire': true,
      })
      const levels = reactive<Record<string, number | undefined>>({
        'Maîtrise des outils de paie': 2,
        'Contrôle des éléments variables': undefined,
        'Rigueur et confidentialité': undefined,
        'Réglementation statutaire et indemnitaire': 3,
      })
      return { args, skills, selected, levels }
    },
    template: `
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
    `,
  }),
}

type FieldLayoutMode = 'single-column' | 'paired'

export const LargeursChamps: StoryObj<{ layout: FieldLayoutMode, showError: boolean }> = {
  name: '3. Cadre unique, largeurs et pied de champ',
  args: {
    layout: 'single-column',
    showError: false,
  },
  argTypes: {
    layout: {
      name: 'Disposition des champs courts',
      control: {
        type: 'inline-radio',
        labels: {
          'single-column': 'Un champ par ligne, largeurs calibrées',
          'paired': 'Champs courts côte à côte',
        },
      },
      options: ['single-column', 'paired'],
    },
    showError: {
      name: 'Erreur en marge (sans décalage)',
      control: 'boolean',
    },
  },
  render: args => ({
    components: { ChampDate, ChampSimple, CspCombobox, CspInput, CspSelect, FieldRow },
    setup() {
      db.organisme.validationActive = false
      provide(AUTHORIZATION_MARK, ref('none'))
      const title = ref('Gestionnaire de paie')
      const job = ref<string | null>('Gestionnaire paie')
      const jobSearch = ref('')
      const category = ref('B')
      const experience = ref('Confirmé (2 à 5 ans)')
      const education = ref('Bac + 2')
      const vacancyDate = ref('2027-01-15')
      const jobOptions = [
        { value: 'Gestionnaire paie', label: 'Gestionnaire paie' },
        { value: 'Chargé de recrutement', label: 'Chargé de recrutement' },
      ]
      const categoryOptions = [
        { value: 'A+', label: 'A+' },
        { value: 'A', label: 'A' },
        { value: 'B', label: 'B' },
        { value: 'C', label: 'C' },
      ]
      const experienceOptions = [
        { value: 'Débutant accepté', label: 'Débutant accepté' },
        { value: 'Confirmé (2 à 5 ans)', label: 'Confirmé (2 à 5 ans)' },
      ]
      const educationOptions = [
        { value: 'Bac + 2', label: 'Bac + 2' },
        { value: 'Bac + 3', label: 'Bac + 3' },
        { value: 'Bac + 5', label: 'Bac + 5' },
      ]
      return { args, title, job, jobSearch, category, experience, education, vacancyDate, jobOptions, categoryOptions, experienceOptions, educationOptions }
    },
    template: `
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
    `,
  }),
}

type SaveLabelsMode = 'autosave' | 'explicit-save'

export const BarreActionsAutosave: StoryObj<{ labelsMode: SaveLabelsMode }> = {
  name: '4. En-tête et barre d\'actions fixe (enregistrement)',
  args: {
    labelsMode: 'explicit-save',
  },
  argTypes: {
    labelsMode: {
      name: 'Libellés des boutons',
      control: {
        type: 'inline-radio',
        labels: {
          'autosave': 'À chaque champ (Continuer / Fermer)',
          'explicit-save': 'À chaque étape (Enregistrer et continuer / Enregistrer et quitter)',
        },
      },
      options: ['autosave', 'explicit-save'],
    },
  },
  render: args => ({
    components: { CspBadge, CspButton },
    setup() {
      const closeLabel = computed(() => (args.labelsMode === 'autosave' ? 'Fermer' : 'Enregistrer et quitter'))
      const nextLabel = computed(() => (args.labelsMode === 'autosave' ? 'Continuer' : 'Enregistrer et continuer'))
      return { args, closeLabel, nextLabel }
    },
    template: `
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
    `,
  }),
}

type SectionFramingMode = 'cards' | 'dividers'

export const SectionLectureOffre: StoryObj<{ framing: SectionFramingMode }> = {
  name: '5. Page offre : blocs de lecture et modification',
  args: {
    framing: 'cards',
  },
  argTypes: {
    framing: {
      name: 'Délimitation des sections',
      control: {
        type: 'inline-radio',
        labels: {
          cards: 'Sections encadrées sans arrondi (préférence réunion)',
          dividers: 'Filets horizontaux simples',
        },
      },
      options: ['cards', 'dividers'],
    },
  },
  render: args => ({
    components: { BlocEtape },
    setup() {
      const offer = findOffer('OFF-2026-0158')
      provide(AUTHORIZATION_MARK, ref('none'))
      provide(NAV, { ecran: ref<Ecran>({ nom: 'offres' }), aller: () => {}, notifier: () => {}, flash: ref(null) })
      return { args, offer }
    },
    template: `
      <div
        style="max-width: 44rem; display: flex; flex-direction: column; padding: 1.5rem;"
        :style="{ gap: args.framing === 'cards' ? '1.25rem' : '2rem', background: args.framing === 'cards' ? 'var(--background-alt-grey)' : 'var(--background-default-grey)' }"
      >
        <BlocEtape :offre="offer" partie="poste" :modifiable="true" :framed="args.framing === 'cards'" />
        <BlocEtape :offre="offer" partie="profil" :modifiable="true" :framed="args.framing === 'cards'" />
      </div>
    `,
  }),
}

export const LieuxExercice: StoryObj = {
  name: '6. Lieux d\'exercice sans cartes imbriquées (étape 4)',
  render: () => ({
    components: { LieuxPoste },
    setup() {
      db.organisme.validationActive = false
      provide(AUTHORIZATION_MARK, ref('none'))
      const offer = reactive({
        ...JSON.parse(JSON.stringify(findOffer('OFF-2026-0158'))) as Offre,
        lieux: [
          { adresse: '1 rue de la Cité administrative, 31000 Toulouse', ville: 'Toulouse (31)', geo: '43,6106 · 1,4436', affectation: 'Cité administrative, bâtiment B' },
          { adresse: '520 allée Henri II de Montmorency, 34000 Montpellier', ville: 'Montpellier (34)', geo: '43,6119 · 3,8999', affectation: 'Site de la Pompignane' },
        ],
      })
      return { offer }
    },
    template: `
      <div style="max-width: 44rem; padding: 1.5rem 2rem; background: var(--background-default-grey);">
        <LieuxPoste :offre="offer" />
      </div>
    `,
  }),
}
