<script setup lang="ts">
import type { Offre } from './store'
import { computed } from 'vue'
import { champsSocle } from './aide'
import { corrections, peutCreer } from './store'

// Corrections demandées par un valideur (Alice, 16/12/2026) : le champ précis et le commentaire, un par ligne.
const props = defineProps<{ offre: Offre }>()
const emit = defineEmits<{ aller: [partie: ReturnType<typeof champsSocle>[number]['partie'], label: string] }>()
const liste = computed(() => corrections(props.offre).map(c => ({ ...c, partie: champsSocle(props.offre).find(x => x.label === c.label)?.partie })))
</script>

<template>
  <div class="corrections">
    <p v-if="offre.correction?.commentaire">
      « {{ offre.correction.commentaire }} »
    </p>
    <ul v-if="liste.length">
      <li
        v-for="c in liste"
        :key="c.cle"
      >
        <strong>{{ c.label }}</strong>
        <span
          v-if="c.fait"
          class="fait"
        > · corrigé</span>
        <template v-if="c.commentaire">
          : « {{ c.commentaire }} »
        </template>
        <button
          v-if="!c.fait && c.partie && peutCreer()"
          type="button"
          class="lien"
          :aria-label="`Corriger : ${c.label}`"
          @click="emit('aller', c.partie, c.label)"
        >
          Corriger
        </button>
      </li>
    </ul>
  </div>
</template>

<style scoped lang="scss">
.corrections {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  font-size: var(--csp-font-size-sm);

  p {
    margin: 0;
  }

  ul {
    margin: 0;
    padding-left: 1.25em;
    list-style: disc;
  }
}

.fait {
  color: var(--text-default-success);
}

.lien {
  margin-left: var(--csp-space-1);
  padding: 0;
  border: 0;
  background: none;
  font: inherit;
  color: var(--text-action-high-blue-france);
  text-decoration: underline;
  cursor: pointer;

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 2px;
  }
}
</style>
