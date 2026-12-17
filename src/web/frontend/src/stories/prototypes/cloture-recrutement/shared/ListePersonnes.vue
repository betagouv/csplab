<script setup lang="ts">
import type { Personne } from './personnes'
import { computed } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspTag from '@/components/base/CspTag/CspTag.vue'
import CspTooltip from '@/components/base/CspTooltip/CspTooltip.vue'

const props = defineProps<{
  personnes: Personne[]
  quoi: string
  detailAuSurvol?: boolean
}>()

const MAX = 2
const visibles = computed(() => props.personnes.slice(0, MAX))
const masques = computed(() => props.personnes.length - visibles.value.length)
const autres = computed(() => (masques.value > 1 ? `${masques.value} autres ${props.quoi}` : `1 autre ${props.quoi.replace(/s$/, '')}`))
const tous = computed(() => props.personnes.map(p => (p.compte ? `${p.prenom} ${p.nom}` : `${p.email} (invitation en attente)`)).join(', '))
</script>

<template>
  <slot v-if="!personnes.length" />
  <ul
    v-else
    class="personnes"
  >
    <li
      v-for="(p, i) in visibles"
      :key="i"
      class="personne"
    >
      <CspIcon
        :name="p.compte ? 'ri:user-line' : 'ri:mail-line'"
        :size="16"
        class="personne__icone"
      />
      <span v-if="p.compte">{{ p.prenom }} {{ p.nom }}</span>
      <span
        v-else
        class="personne__invitation"
      >
        <span class="personne__email">{{ p.email }}</span>
        <span class="personne__statut">Invitation en attente</span>
      </span>
    </li>
    <li
      v-if="masques > 0"
      class="personnes__plus"
    >
      <CspTooltip
        v-if="detailAuSurvol"
        :content="tous"
        side="top"
      >
        <span
          tabindex="0"
          :aria-label="`${autres} : ${tous}`"
        >
          <CspTag
            :label="`+${masques}`"
            size="sm"
          />
        </span>
      </CspTooltip>
      <template v-else>
        <CspTag
          :label="`+${masques}`"
          size="sm"
        />
        <span class="sr-only">{{ autres }}</span>
      </template>
    </li>
  </ul>
</template>

<style scoped lang="scss">
.personnes {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  margin: 0;
  padding: 0;
  list-style: none;
  white-space: normal;
}

.personne {
  display: grid;
  grid-template-columns: 1rem minmax(0, 1fr);
  column-gap: var(--csp-space-2);
  align-items: start;
}

.personne__icone {
  margin-top: 0.125rem;
  color: var(--text-mention-grey);
}

.personne__invitation {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.personne__email {
  overflow-wrap: anywhere;
}

.personne__statut {
  color: var(--text-mention-grey);
  font-size: 0.75rem;
}

.personnes__plus {
  display: flex;
}
</style>
