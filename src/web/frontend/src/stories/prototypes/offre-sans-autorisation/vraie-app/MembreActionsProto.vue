<script setup lang="ts">
import type { Membre } from './equipe'
import { computed } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDropdownMenu from '@/components/base/CspDropdownMenu/CspDropdownMenu.vue'
// eslint-disable-next-line no-restricted-imports -- proto : copie du menu du vrai écran
import { formatAgentLabel } from '@/features/agents/format'
// eslint-disable-next-line no-restricted-imports -- proto : copie du menu du vrai écran
import { useMembreEquipeActions } from '@/features/equipe-recrutement/composables/useMembreEquipeActions'
import { modification, MODIFIER_DROITS } from './equipe'

// Copie de MembreActionsCell, sans l'entrée « Modifier l'étiquette » : l'étiquette se change avec les droits d'accès.
defineOptions({ inheritAttrs: false })
const props = defineProps<{ row: Membre }>()

const { revocation } = useMembreEquipeActions()
const sections = computed(() => [
  { items: [{ label: MODIFIER_DROITS, icon: 'ri:shield-user-line', onSelect: () => modification.request(props.row) }] },
  { items: [{ label: 'Retirer de l\'équipe', icon: 'ri:user-unfollow-line', destructive: true, onSelect: () => revocation.request(props.row) }] },
])
</script>

<template>
  <div class="actions">
    <CspDropdownMenu
      :sections="sections"
      side="bottom"
      align="end"
    >
      <template #trigger>
        <CspButton
          icon="ri:more-2-fill"
          variant="tertiary-no-outline"
          size="sm"
          :aria-label="`Actions pour ${formatAgentLabel(row)}`"
        />
      </template>
    </CspDropdownMenu>
  </div>
</template>

<style scoped lang="scss">
.actions {
  display: flex;
  justify-content: flex-end;
}
</style>
