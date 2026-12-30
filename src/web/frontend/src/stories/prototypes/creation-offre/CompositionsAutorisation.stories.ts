import type { StoryObj } from '@storybook/vue3-vite'
import type { PlacementSocle } from './variants/mvp/etapes'
import type { AuthorizationMark, Ecran, ValidatorEntry, ValidatorWorkspace } from './variants/mvp/nav'
import type { Offre } from './variants/mvp/store'
import { computed, provide, ref, watch } from 'vue'
import { champsVerrouilles, CLE_VERROUS } from './variants/mvp/aide'
import AtsApp from './variants/mvp/AtsApp.vue'
import BandeauAutorisation from './variants/mvp/BandeauAutorisation.vue'
import { choisirPlacement } from './variants/mvp/etapes'
import FormAnnonce from './variants/mvp/FormAnnonce.vue'
import { AUTHORIZATION_MARK, NAV, VALIDATOR_WORKSPACE, WITH_AUTHORIZATION } from './variants/mvp/nav'
import OngletAutorisation from './variants/mvp/OngletAutorisation.vue'
import { compte, db, UTILISATEUR } from './variants/mvp/store'

const VALIDEUR = 'Paul Martin'

function findOffer(id: string): Offre {
  db.organisme.validationActive = true
  const offer = db.offres.find(o => o.id === id)
  if (!offer) {
    throw new Error(`Missing demo offer ${id}`)
  }
  return offer
}

const meta = {
  title: 'Prototypes/Offre (avec autorisation)/Compositions',
  id: 'prototypes-offre-autorisation-compositions',
  parameters: {
    layout: 'padded',
    docs: {
      description: {
        component: 'Pistes d\'exploration UX du circuit d\'autorisation exposées isolément pour arbitrage : entrée et file de traitement côté valideur, poste de décision avec références du poste intégrées, et lisibilité des champs verrouillés côté rédacteur.',
      },
    },
  },
}

export default meta

export const EntreeValideur: StoryObj<{ validatorEntry: ValidatorEntry }> = {
  name: '1. Entrée côté valideur (navigation et file)',
  parameters: { layout: 'fullscreen' },
  args: {
    validatorEntry: 'tab',
  },
  argTypes: {
    validatorEntry: {
      name: 'Entrée des demandes à autoriser',
      control: {
        type: 'inline-radio',
        labels: {
          sidebar: 'Vue dédiée « Autorisations » (barre latérale)',
          tab: 'Onglet « À autoriser » dans Offres d\'emploi',
          tab_suivi: 'Onglet « À autoriser » avec À traiter / Traitées',
          filter: 'Filtre « À autoriser par moi » dans En préparation',
        },
      },
      options: ['sidebar', 'tab', 'tab_suivi', 'filter'] satisfies ValidatorEntry[],
    },
  },
  render: args => ({
    components: { AtsApp },
    setup() {
      const depart = computed<Ecran>(() => (args.validatorEntry === 'sidebar' ? { nom: 'autorisations' } : { nom: 'offres' }))
      return { args, depart, VALIDEUR }
    },
    template: `
      <AtsApp
        :key="args.validatorEntry"
        :depart="depart"
        :connecte="VALIDEUR"
        :validator-entry="args.validatorEntry"
        validator-workspace="integrated"
        authorization-mark="lock-only"
      />
    `,
  }),
}

export const PosteDecisionValideur: StoryObj<{ validatorWorkspace: ValidatorWorkspace }> = {
  name: '2. Poste de décision du valideur (champs examinés, références, 3 décisions)',
  args: {
    validatorWorkspace: 'integrated',
  },
  argTypes: {
    validatorWorkspace: {
      name: 'Saisie des 3 références réservées au valideur',
      control: {
        type: 'inline-radio',
        labels: {
          integrated: 'Sur place dans l\'onglet Autorisation (sans quitter l\'écran)',
          linked: 'Lien « Les remplir » vers l\'onglet Annonce',
        },
      },
      options: ['integrated', 'linked'] satisfies ValidatorWorkspace[],
    },
  },
  render: args => ({
    components: { OngletAutorisation },
    setup() {
      compte.nom = VALIDEUR
      const offer = findOffer('OFF-2026-0160')
      const workspace = ref<ValidatorWorkspace>(args.validatorWorkspace)
      watch(() => args.validatorWorkspace, (val) => {
        workspace.value = val
      })
      provide(WITH_AUTHORIZATION, ref(true))
      provide(AUTHORIZATION_MARK, ref<AuthorizationMark>('lock-only'))
      provide(VALIDATOR_WORKSPACE, workspace)
      provide(NAV, {
        ecran: ref<Ecran>({ nom: 'offre', id: offer.id, section: 'autorisation' }),
        aller: () => {},
        notifier: () => {},
        flash: ref(null),
      })
      return { args, offer }
    },
    template: `
      <div style="max-width: 72rem; margin: 0 auto; padding: 0 1rem 2rem; background: var(--background-default-grey);">
        <OngletAutorisation :offre="offer" />
      </div>
    `,
  }),
}

type SocleVisualMode = 'lock-only' | 'grouped' | 'mention'
type OfferLockState = 'validee' | 'en_attente'

export const SocleVerrouilleRedacteur: StoryObj<{ mode: SocleVisualMode, etatOffre: OfferLockState }> = {
  name: '3. Champs verrouillés et annonce modifiable côté rédacteur',
  args: {
    mode: 'lock-only',
    etatOffre: 'validee',
  },
  argTypes: {
    mode: {
      name: 'Signalement des champs soumis à autorisation',
      control: {
        type: 'inline-radio',
        labels: {
          'lock-only': 'Sobre : bandeau unique + cadenas discret (zéro pastille répétée)',
          'grouped': 'Champs regroupés dans l\'étape « Le recrutement à autoriser »',
          'mention': 'Mention « Verrouillé » sur chaque champ',
        },
      },
      options: ['lock-only', 'grouped', 'mention'] satisfies SocleVisualMode[],
    },
    etatOffre: {
      name: 'État de l\'offre',
      control: {
        type: 'inline-radio',
        labels: {
          validee: 'Autorisée (champs autorisés verrouillés, annonce modifiable)',
          en_attente: 'En attente d\'autorisation (champs demandés verrouillés)',
        },
      },
      options: ['validee', 'en_attente'] satisfies OfferLockState[],
    },
  },
  render: args => ({
    components: { BandeauAutorisation, FormAnnonce },
    setup() {
      compte.nom = UTILISATEUR
      const offer = computed(() => findOffer(args.etatOffre === 'validee' ? 'OFF-2026-0159' : 'OFF-2026-0148'))
      const placement = computed<PlacementSocle>(() => (args.mode === 'grouped' ? 'en_tete' : 'sur_place'))
      const mark = computed<AuthorizationMark>(() => (args.mode === 'mention' ? 'mention' : 'lock-only'))
      watch(placement, p => choisirPlacement(p), { immediate: true })
      const partie = computed(() => (args.mode === 'grouped' ? 'demande' : 'poste'))
      provide(WITH_AUTHORIZATION, ref(true))
      provide(AUTHORIZATION_MARK, mark)
      provide(CLE_VERROUS, computed(() => champsVerrouilles(offer.value)))
      provide(NAV, {
        ecran: ref<Ecran>({ nom: 'rediger', id: offer.value.id }),
        aller: () => {},
        notifier: () => {},
        flash: ref(null),
      })
      return { args, offer, partie }
    },
    template: `
      <div style="max-width: 52rem; display: flex; flex-direction: column; gap: 1.5rem; padding: 1.5rem 2rem; background: var(--background-default-grey);">
        <BandeauAutorisation :offre="offer" />
        <FormAnnonce :key="partie + '-' + args.etatOffre" :offre="offer" :partie="partie" />
      </div>
    `,
  }),
}
