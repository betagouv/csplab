<script setup lang="ts">
import { computed, ref } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { useMediaQuery } from '@/composables/ui/useMediaQuery'
import { offrePrincipale } from '../../data/candidatMock'
import FormulaireCandidature from '../../shared/suivi/FormulaireCandidature.vue'

// Format de la candidature, en question (Alice, 19/12/2026) : pleine page, panneau ou modale
// sur l'offre. Sur téléphone, toujours en pleine page. Le panneau a la largeur du panneau de
// candidature du suivi (classe globale de PanneauCandidature.vue, demande d'Alice 19/12/2026).
export type FormatCandidature = 'page' | 'panneau' | 'modale'

const props = defineProps<{ format: FormatCandidature, connecte?: boolean }>()
const emit = defineEmits<{
  connecter: []
  envoyee: [pieces: { nom: string, taille: string }[]]
  fermer: []
}>()

const ordinateur = useMediaQuery('(width >= 48em)')
const formatEffectif = computed(() => ordinateur.value ? props.format : 'page')
const offre = offrePrincipale

const envoyee = ref(false)
const ouvert = computed({
  get: () => !envoyee.value,
  set: (valeur) => {
    if (!valeur) {
      emit('fermer')
    }
  },
})

function surEnvoi(pieces: { nom: string, taille: string }[]) {
  emit('envoyee', pieces)
  envoyee.value = true
}
</script>

<template>
  <div
    v-if="formatEffectif === 'page' && !envoyee"
    class="candidature-page"
  >
    <div class="candidature-page__cadre">
      <button
        type="button"
        class="candidature-page__retour"
        @click="emit('fermer')"
      >
        <CspIcon
          name="ri:arrow-left-line"
          :size="16"
        />
        Retour à l’offre
      </button>
      <h1 class="candidature-page__titre">
        Postuler
      </h1>
      <p class="candidature-page__offre">
        {{ offre.intitule }} — {{ offre.organisme }}
      </p>
      <div class="candidature-page__carte">
        <FormulaireCandidature
          :connecte="connecte"
          @connecter="emit('connecter')"
          @envoyee="surEnvoi"
        />
      </div>
    </div>
  </div>

  <CspDrawer
    v-else-if="formatEffectif === 'panneau'"
    v-model:open="ouvert"
    class="panneau-candidature"
    size="xl"
    title="Postuler"
    :description="`${offre.intitule} — ${offre.organisme}`"
    close-label="Fermer la candidature"
  >
    <FormulaireCandidature
      :connecte="connecte"
      @connecter="emit('connecter')"
      @envoyee="surEnvoi"
    />
  </CspDrawer>

  <CspDialog
    v-else-if="formatEffectif === 'modale'"
    v-model:open="ouvert"
    size="lg"
    title="Postuler"
    :description="`${offre.intitule} — ${offre.organisme}`"
    close-label="Fermer la candidature"
  >
    <FormulaireCandidature
      :connecte="connecte"
      @connecter="emit('connecter')"
      @envoyee="surEnvoi"
    />
  </CspDialog>

  <CspDialog
    :open="envoyee"
    size="sm"
    title="Candidature envoyée"
    close-label="Fermer"
    @update:open="emit('fermer')"
  >
    <p class="candidature-succes">
      Votre candidature pour <strong>{{ offre.intitule }}</strong> a bien été envoyée.
      Vous pouvez la suivre dans votre espace candidat.
    </p>
    <template #footer>
      <CspButton
        variant="primary"
        label="Fermer"
        @click="emit('fermer')"
      />
    </template>
  </CspDialog>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.candidature-page {
  min-height: 100vh;
  padding: var(--csp-space-6) var(--csp-space-4);
  background-color: var(--background-alt-grey);
}

.candidature-page__cadre {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  max-width: 40rem;
  margin: 0 auto;
}

.candidature-page__retour {
  display: inline-flex;
  align-self: flex-start;
  align-items: center;
  gap: var(--csp-space-1);
  padding: 0;
  border: none;
  background: none;
  font: inherit;
  font-size: var(--csp-font-size-sm);
  color: var(--text-action-high-blue-france);
  cursor: pointer;

  &:focus-visible {
    outline: var(--focus-ring);
    outline-offset: var(--csp-focus-ring-offset);
  }
}

.candidature-page__titre {
  margin: var(--csp-space-2) 0 0;
  font-size: var(--csp-font-size-2xl);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-title-grey);
}

.candidature-page__offre {
  margin: 0 0 var(--csp-space-4);
  color: var(--text-mention-grey);
}

.candidature-page__carte {
  padding: var(--csp-space-6) var(--csp-space-4);
  background-color: var(--background-default-grey);
  border: 1px solid var(--border-default-grey);
}

.candidature-succes {
  margin: 0;
}

@include bp.from(bp.$md) {
  .candidature-page {
    padding: var(--csp-space-8) var(--csp-space-6);
  }

  .candidature-page__carte {
    padding: var(--csp-space-6);
  }
}
</style>
