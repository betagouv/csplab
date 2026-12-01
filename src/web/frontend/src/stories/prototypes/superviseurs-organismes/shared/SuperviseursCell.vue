<script setup lang="ts">
import type { Organisme } from '../data/organismes'
import { computed } from 'vue'
import { EMPTY_CELL_TEXT } from '@/components/base/CspDataTable/table'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspTag from '@/components/base/CspTag/CspTag.vue'

// Colonne « Superviseurs » (règles d'Alice, 01/12/2026) : une ligne par superviseur, icône + nom pour un compte créé,
// enveloppe + courriel et « Invitation en attente » pour une invitation. Deux au plus, puis un tag gris « +X ».
defineOptions({ inheritAttrs: false })

const props = defineProps<{ row: Organisme }>()

const MAX = 2
const visibles = computed(() => props.row.superviseurs.slice(0, MAX))
const masques = computed(() => props.row.superviseurs.length - visibles.value.length)
</script>

<template>
  <span
    v-if="!row.superviseurs.length"
    class="vide"
  >
    {{ EMPTY_CELL_TEXT }}<span class="sr-only">Aucun superviseur</span>
  </span>
  <ul
    v-else
    class="superviseurs"
  >
    <li
      v-for="(s, i) in visibles"
      :key="i"
      class="superviseur"
    >
      <CspIcon
        :name="s.compte ? 'ri:user-line' : 'ri:mail-line'"
        :size="16"
        class="superviseur__icone"
      />
      <span
        v-if="s.compte"
        class="superviseur__nom"
      >{{ s.prenom }} {{ s.nom }}</span>
      <span
        v-else
        class="superviseur__invitation"
      >
        <span class="superviseur__email">{{ s.email }}</span>
        <span class="superviseur__statut">Invitation en attente</span>
      </span>
    </li>
    <li
      v-if="masques > 0"
      class="superviseurs__plus"
    >
      <CspTag
        :label="`+${masques}`"
        size="sm"
      />
      <span class="sr-only">{{ masques > 1 ? `${masques} autres superviseurs` : '1 autre superviseur' }}</span>
    </li>
  </ul>
</template>

<style scoped lang="scss">
.superviseurs {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  margin: 0;
  padding: 0;
  list-style: none;
}

// Icône et texte sur une même grille : la mention d'invitation s'aligne sous le courriel.
.superviseur {
  display: grid;
  grid-template-columns: 1rem minmax(0, 1fr);
  column-gap: var(--csp-space-2);
  align-items: start;
}

.superviseur__icone {
  margin-top: 0.125rem;
  color: var(--text-mention-grey);
}

.superviseur__invitation {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.superviseur__email {
  overflow-wrap: anywhere;
}

.superviseur__statut {
  color: var(--text-mention-grey);
  font-size: 0.75rem;
}

.superviseurs__plus {
  display: flex;
}
</style>
