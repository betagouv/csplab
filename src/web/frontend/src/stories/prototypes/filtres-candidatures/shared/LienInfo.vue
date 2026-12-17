<script setup lang="ts">
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'

// Information cliquable d'un en-tête (Alice, 03/12/2026) : même format que CspMeta (icône, taille, gris), soulignée.
// Sert dans les deux sens : « N candidatures » sur la page de l'offre, « Voir l'offre » sur celle du recrutement.
defineProps<{ icon: string, label: string }>()
defineEmits<{ click: [] }>()
</script>

<template>
  <button
    type="button"
    class="lien"
    @click="$emit('click')"
  >
    <CspIcon
      :name="icon"
      class="lien__icone"
    />
    <span class="lien__texte">{{ label }}</span>
  </button>
</template>

<style scoped lang="scss">
.lien {
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
  padding: 0;
  border: 0;
  background: none;
  font: inherit;
  font-size: 0.875rem;
  line-height: 1.4;
  color: var(--text-mention-grey);
  cursor: pointer;

  &:hover {
    color: var(--text-action-high-blue-france);
  }

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 2px;
  }
}

.lien__icone {
  flex: none;
  width: 1em;
  height: 1em;
}

.lien__texte {
  text-decoration: underline;
  text-underline-offset: 0.2em;
}
</style>
