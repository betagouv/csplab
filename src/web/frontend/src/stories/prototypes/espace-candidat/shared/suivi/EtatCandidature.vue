<script setup lang="ts">
import type { StatutSuivi } from '../../data/suiviMock'
import { computed } from 'vue'
import { formaterDateLongue } from '../../data/format'
import { etatCandidature } from '../../data/suiviMock'

const props = defineProps<{
  statut: Exclude<StatutSuivi, 'sauvegardee'>
  deposeeLe?: Date
}>()

const etat = computed(() => etatCandidature(props.statut))
</script>

<template>
  <div class="etat">
    <p class="etat__titre">
      {{ etat.titre }}
    </p>
    <p
      v-if="deposeeLe"
      class="etat__date"
    >
      Déposée le {{ formaterDateLongue(deposeeLe) }}
    </p>
    <ol
      class="etat__etapes"
      :aria-label="`Étape ${etat.etape + 1} sur ${etat.etapes.length}`"
    >
      <li
        v-for="(etape, i) in etat.etapes"
        :key="etape"
        class="etat__etape"
        :class="{ 'etat__etape--faite': i <= etat.etape, 'etat__etape--active': i === etat.etape }"
        :aria-current="i === etat.etape ? 'step' : undefined"
      >
        {{ etape }}
      </li>
    </ol>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.etat {
  padding: var(--csp-space-4) var(--csp-space-3);
  border: 1px solid var(--border-default-grey);
  border-radius: var(--csp-raised-radius);
}

.etat__titre {
  margin: 0;
  font-size: var(--csp-font-size-base);
  font-weight: var(--csp-font-weight-bold);
  line-height: 1.5rem;
  color: var(--text-title-grey);
}

.etat__date {
  margin: 0;
  font-size: var(--csp-font-size-xs);
  line-height: 1.25rem;
  color: var(--text-mention-grey);
}

.etat__etapes {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: var(--csp-space-1);
  margin: var(--csp-space-4) 0 0;
  padding: 0;
  list-style: none;
}

.etat__etape {
  padding-top: var(--csp-space-1);
  border-top: 4px solid var(--background-contrast-grey);
  font-size: var(--csp-font-size-xs);
  line-height: 1.25rem;
  color: var(--text-mention-grey);

  &:nth-child(2) {
    text-align: center;
  }

  &:last-child {
    text-align: right;
  }
}

.etat__etape--faite {
  border-top-color: var(--background-active-blue-france);
}

.etat__etape--active {
  color: var(--text-action-high-blue-france);
}

@include bp.from(bp.$md) {
  .etat {
    max-width: 27.5rem;
  }
}
</style>
