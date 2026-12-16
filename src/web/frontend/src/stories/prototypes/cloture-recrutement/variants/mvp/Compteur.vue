<script setup lang="ts">
import { computed } from 'vue'

// Compteur de caractères sous un champ texte (retours tests, 09/12/2026) : le maximum est visible dès le départ, et le
// nombre de caractères suit la saisie. Le champ lui-même s'arrête au maximum (`maxlength`).
const props = defineProps<{ texte?: string, max: number }>()
const n = computed(() => (props.texte ?? '').length)
const proche = computed(() => n.value >= props.max * 0.9)
</script>

<template>
  <p
    class="compteur"
    :class="{ 'compteur--proche': proche }"
    aria-live="polite"
  >
    {{ n.toLocaleString('fr-FR') }} / {{ max.toLocaleString('fr-FR') }} caractères
  </p>
</template>

<style scoped lang="scss">
.compteur {
  margin: var(--csp-space-1) 0 0;
  font-size: var(--csp-font-size-xs);
  text-align: right;
  color: var(--text-mention-grey);
}

.compteur--proche {
  font-weight: 600;
  color: var(--text-default-warning);
}
</style>
