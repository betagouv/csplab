<script setup lang="ts">
import { computed } from 'vue'
import { blocsTexte, enLigne } from './texteRiche'

// Affiche un champ long avec sa mise en forme (puces, numéros, gras, italique), dans l'aperçu candidat (Alice, 10/12/2026).
const props = defineProps<{ texte: string }>()
const blocs = computed(() => blocsTexte(props.texte.trim()).filter(b => b.type !== 'p' || b.lignes[0]!.trim()))
</script>

<template>
  <template
    v-for="(b, i) in blocs"
    :key="i"
  >
    <component
      :is="b.type"
      v-if="b.type !== 'p'"
    >
      <!-- eslint-disable-next-line vue/no-v-html -- texte échappé par enLigne -->
      <li
        v-for="(l, j) in b.lignes"
        :key="j"
        v-html="enLigne(l)"
      />
    </component>
    <!-- eslint-disable-next-line vue/no-v-html -- texte échappé par enLigne -->
    <p
      v-else
      v-html="enLigne(b.lignes[0]!)"
    />
  </template>
</template>
