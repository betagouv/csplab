<script setup lang="ts">
import type { Opportunite, StatutSuivi } from '../../data/suiviMock'
import type { CspMetaItem } from '@/components/base/CspMeta/types'
import type { CspTabItem } from '@/components/base/CspTabs/CspTabs.vue'
import { computed, ref } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspBreadcrumb from '@/components/base/CspBreadcrumb/CspBreadcrumb.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspMetaList from '@/components/base/CspMeta/CspMetaList.vue'
import CspTabs from '@/components/base/CspTabs/CspTabs.vue'
import { useMediaQuery } from '@/composables/ui/useMediaQuery'
import { formaterDateLongue } from '../../data/format'
import { badgeCandidature, nbNonLues } from '../../data/suiviMock'
import ApercuConversation from '../../shared/suivi/ApercuConversation.vue'
import DocumentsCandidature from '../../shared/suivi/DocumentsCandidature.vue'
import IndicateurEtapesDsfr from '../../shared/suivi/IndicateurEtapesDsfr.vue'
import MessagerieCandidature from '../../shared/suivi/MessagerieCandidature.vue'
import OffreCandidature from '../../shared/suivi/OffreCandidature.vue'

// Projection « comme les pages de l'ATS » (demande d'Alice, 19/12/2026) : titre, badge de statut et
// métadonnées, puis trois onglets Offre, Documents et Messages. Sur ordinateur, l'onglet Messages
// reprend la messagerie en deux colonnes du panneau de candidature de l'ATS ; sur téléphone, il liste
// les conversations, qui s'ouvrent en pleine page.
export type OngletCandidature = 'offre' | 'documents' | 'messages'

const props = defineProps<{
  opportunite: Opportunite & { statut: Exclude<StatutSuivi, 'sauvegardee'> }
  conversation?: string
  // Dans le panneau ouvert sur la liste, l'en-tête est porté par le panneau.
  enPanneau?: boolean
}>()
const emit = defineEmits<{
  retour: []
  ouvrirConversation: [id: string]
  nouvelleConversation: []
}>()

const ordinateur = useMediaQuery('(width >= 48em)')

const onglet = defineModel<OngletCandidature>('onglet', { default: 'offre' })
const selection = ref(props.conversation ?? '')

const statut = computed(() => badgeCandidature(props.opportunite))
// Téléphone (Alice, 30/12/2026) : badge d'état sous le titre, puis date de candidature.
// L'employeur est dans l'onglet Offre, juste en dessous (Alice, 30/12/2026).
const resume = computed(() => props.opportunite.deposeeLe ? `Candidature déposée le ${formaterDateLongue(props.opportunite.deposeeLe)}` : '')
const meta = computed<CspMetaItem[]>(() => [
  { label: props.opportunite.organisme, icon: 'ri:government-line', srLabel: 'Employeur' },
  {
    label: props.opportunite.deposeeLe ? `Candidature déposée le ${formaterDateLongue(props.opportunite.deposeeLe)}` : '',
    icon: 'ri:calendar-line',
    srLabel: 'Date de candidature',
  },
])

// Candidature par mail ou sur un site externe (retour de Marion, 30/12/2026) : seule l'offre reste
// consultable, avec un encart qui dit où se fait le suivi.
const externe = computed(() => {
  const o = props.opportunite
  if (o.canal === 'mail') {
    return `Vous avez postulé par mail à ${o.contactExterne}. Le recruteur vous répondra directement par mail : le suivi de cette candidature ne se fait pas dans votre espace candidat.`
  }
  if (o.canal === 'site') {
    return `Vous avez postulé sur ${o.contactExterne}. Le suivi de cette candidature se fait sur ce site, pas dans votre espace candidat.`
  }
  return ''
})

const tousOnglets = computed<CspTabItem<OngletCandidature>[]>(() => [
  { value: 'offre', label: 'Offre', icon: 'ri:file-text-line' },
  { value: 'documents', label: 'Documents', icon: 'ri:folder-line' },
  {
    value: 'messages',
    label: 'Messages',
    icon: 'ri:mail-line',
    indicator: nbNonLues(props.opportunite) ? 'Conversations non lues' : undefined,
  },
])
const onglets = computed(() => externe.value ? tousOnglets.value.filter(o => o.value === 'offre') : tousOnglets.value)
</script>

<template>
  <div
    class="onglets"
    :class="{ 'onglets--panneau': enPanneau }"
  >
    <template v-if="!enPanneau">
      <CspBreadcrumb
        class="onglets__fil"
        :items="[{ label: 'Suivi des opportunités', to: '/' }, { label: opportunite.intitule }]"
      />
      <button
        type="button"
        class="onglets__retour"
        @click="emit('retour')"
      >
        <CspIcon
          name="ri:arrow-left-line"
          :size="16"
        />
        {{ ordinateur ? 'Retour à mes candidatures' : 'Retour' }}
      </button>

      <header class="onglets__entete">
        <h1 class="onglets__titre">
          {{ opportunite.intitule }}
        </h1>
        <template v-if="!ordinateur">
          <CspBadge
            class="onglets__badge"
            :label="statut.label"
            :type="statut.ton"
          />
          <p
            v-if="resume"
            class="onglets__resume"
          >
            {{ resume }}
          </p>
        </template>
        <div
          v-else
          class="onglets__sous-titre"
        >
          <CspBadge
            :label="statut.label"
            :type="statut.ton"
          />
          <CspMetaList :items="meta" />
        </div>
      </header>
    </template>

    <!-- Encart externe ou état de la candidature, au-dessus des onglets (Alice, 30/12/2026). -->
    <CspCallout
      v-if="externe"
      class="onglets__externe"
      variant="info"
      :description="externe"
    />

    <!-- Téléphone (Alice, 30/12/2026) : l'indicateur d'étapes n'a pas de format mobile dans le DSFR,
         le badge d'état sous le titre le remplace. -->
    <section
      v-else-if="ordinateur"
      class="onglets__etat"
      aria-label="État de la candidature"
    >
      <IndicateurEtapesDsfr :statut="opportunite.statut" />
    </section>

    <CspTabs
      v-model="onglet"
      :tabs="onglets"
      class="onglets__onglets"
    >
      <template #offre>
        <OffreCandidature :opportunite="opportunite" />
      </template>
      <template #documents>
        <DocumentsCandidature :opportunite="opportunite" />
      </template>
      <template #messages>
        <MessagerieCandidature
          v-if="ordinateur"
          v-model:selection="selection"
          class="onglets__messagerie"
          :opportunite="opportunite"
        />
        <div
          v-else
          class="onglets__conversations"
        >
          <CspButton
            v-if="opportunite.entretien"
            class="onglets__nouveau"
            variant="secondary"
            size="sm"
            icon="ri:mail-add-line"
            is-icon-left
            label="Nouveau message"
            @click="emit('nouvelleConversation')"
          />
          <ApercuConversation
            v-for="c in opportunite.conversations"
            :key="c.id"
            :conversation="c"
            @ouvrir="emit('ouvrirConversation', c.id)"
          />
          <template v-if="!opportunite.conversations.length">
            <p class="onglets__texte">
              Aucune conversation pour le moment.
            </p>
            <p class="onglets__texte">
              Vous retrouverez ici les messages échangés avec le recruteur concernant votre candidature.
            </p>
          </template>
        </div>
      </template>
    </CspTabs>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.onglets {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
}

.onglets .onglets__fil {
  display: none;
}

.onglets__retour {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  align-self: flex-start;
  padding: var(--csp-space-1) 0;
  border: none;
  background: none;
  font: inherit;
  font-size: var(--csp-font-size-sm);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-action-high-blue-france);
  cursor: pointer;

  &:focus-visible {
    outline: var(--focus-ring);
    outline-offset: var(--csp-focus-ring-offset);
  }
}

.onglets__entete {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
}

.onglets__titre {
  margin: 0;
  font-size: var(--csp-font-size-2xl);
  font-weight: var(--csp-font-weight-bold);
  line-height: 2.25rem;
  color: var(--text-title-grey);
}

.onglets__badge {
  align-self: flex-start;
}

.onglets__resume {
  margin: 0;
  font-size: var(--csp-font-size-base);
  line-height: 1.5rem;
  color: var(--text-mention-grey);
}

.onglets__sous-titre {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-2) var(--csp-space-4);
}

.onglets__onglets :deep(.csp-tabs__panels) {
  padding-top: var(--csp-space-6);
}

.onglets__externe {
  margin-bottom: var(--csp-space-4);
}

.onglets__etat {
  margin-bottom: var(--csp-space-6);
}

.onglets__messagerie {
  height: min(40rem, calc(100vh - 14rem));
}

.onglets--panneau .onglets__messagerie {
  height: calc(100vh - 15rem);
}

.onglets__conversations {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
}

.onglets__nouveau {
  align-self: flex-start;
}

.onglets__texte {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  line-height: 1.5rem;
}

@include bp.from(bp.$md) {
  .onglets .onglets__fil {
    display: block;
    margin: 0;
  }
}
</style>
