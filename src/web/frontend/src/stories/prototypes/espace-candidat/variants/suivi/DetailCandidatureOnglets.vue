<script setup lang="ts">
import type { Opportunite, StatutSuivi } from '../../data/suiviMock'
import type { CspMetaItem } from '@/components/base/CspMeta/types'
import type { CspTabItem } from '@/components/base/CspTabs/CspTabs.vue'
import { computed, ref } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspBreadcrumb from '@/components/base/CspBreadcrumb/CspBreadcrumb.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspMetaList from '@/components/base/CspMeta/CspMetaList.vue'
import CspTabs from '@/components/base/CspTabs/CspTabs.vue'
import { useMediaQuery } from '@/composables/ui/useMediaQuery'
import { formaterDateLongue } from '../../data/format'
import { nbNonLues, statutSuiviMeta } from '../../data/suiviMock'
import ApercuConversation from '../../shared/suivi/ApercuConversation.vue'
import DocumentsCandidature from '../../shared/suivi/DocumentsCandidature.vue'
import EtatCandidature from '../../shared/suivi/EtatCandidature.vue'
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
  // Indicateur d'étape de l'onglet Offre : carte du prototype ou « Indicateur d'étapes » du DSFR.
  indicateur?: 'carte' | 'dsfr'
}>()
const emit = defineEmits<{
  retour: []
  ouvrirConversation: [id: string]
  nouvelleConversation: []
}>()

const ordinateur = useMediaQuery('(width >= 48em)')

const onglet = defineModel<OngletCandidature>('onglet', { default: 'offre' })
const selection = ref(props.conversation ?? '')

const statut = computed(() => statutSuiviMeta[props.opportunite.statut])
const meta = computed<CspMetaItem[]>(() => [
  { label: props.opportunite.organisme, icon: 'ri:government-line', srLabel: 'Employeur' },
  {
    label: props.opportunite.deposeeLe ? `Candidature déposée le ${formaterDateLongue(props.opportunite.deposeeLe)}` : '',
    icon: 'ri:calendar-line',
    srLabel: 'Date de candidature',
  },
])

const onglets = computed<CspTabItem<OngletCandidature>[]>(() => [
  { value: 'offre', label: 'Offre', icon: 'ri:file-text-line' },
  { value: 'documents', label: 'Documents', icon: 'ri:folder-line' },
  {
    value: 'messages',
    label: 'Messages',
    icon: 'ri:mail-line',
    indicator: nbNonLues(props.opportunite) ? 'Conversations non lues' : undefined,
  },
])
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
        Retour à mes candidatures
      </button>

      <header class="onglets__entete">
        <h1 class="onglets__titre">
          {{ opportunite.intitule }}
        </h1>
        <div class="onglets__sous-titre">
          <CspBadge
            :label="statut.label"
            :type="statut.ton"
          />
          <CspMetaList :items="meta" />
        </div>
      </header>
    </template>

    <CspTabs
      v-model="onglet"
      :tabs="onglets"
      class="onglets__onglets"
    >
      <template #offre>
        <section
          class="onglets__etat"
          aria-label="État de la candidature"
        >
          <IndicateurEtapesDsfr
            v-if="indicateur === 'dsfr'"
            :statut="opportunite.statut"
          />
          <EtatCandidature
            v-else
            :statut="opportunite.statut"
            :deposee-le="opportunite.deposeeLe"
          />
        </section>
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

.onglets__sous-titre {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-2) var(--csp-space-4);
}

.onglets__onglets :deep(.csp-tabs__panels) {
  padding-top: var(--csp-space-6);
}

.onglets__etat {
  margin-bottom: var(--csp-space-6);

  // L'indicateur d'étape prend toute la largeur de l'onglet (demande d'Alice, 19/12/2026).
  :deep(.etat) {
    max-width: none;
  }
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
