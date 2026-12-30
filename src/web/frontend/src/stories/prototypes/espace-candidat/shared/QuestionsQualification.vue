<script setup lang="ts">
import CspSegmentedControl from '@/components/base/CspSegmentedControl/CspSegmentedControl.vue'

// Questions de l'offre, toutes en Oui / Non. La liste vient de data/candidature.ts ; elle en compte
// 7, le maximum possible aujourd'hui (retour de Marion, 30/12/2026). Réponse avec le même choix
// segmenté que les pièces demandées de la création d'offre, plus facile à cliquer que des boutons
// radio (Alice, 30/12/2026).
export type ReponsesQualification = Record<string, string>

withDefaults(defineProps<{
  questions: readonly { cle: string, label: string }[]
  showIntro?: boolean
}>(), {
  showIntro: true,
})

const model = defineModel<ReponsesQualification>({ default: () => ({}) })

const ouiNon = [
  { value: 'oui', label: 'Oui' },
  { value: 'non', label: 'Non' },
]
</script>

<template>
  <div class="questions">
    <p
      v-if="showIntro"
      class="questions__intro"
    >
      Quelques questions courtes, propres à cette offre. Cela ne prend qu'une minute.
    </p>

    <CspSegmentedControl
      v-for="question in questions"
      :key="question.cle"
      v-model="model[question.cle]"
      class="questions__question"
      :legend="question.label"
      :name="question.cle"
      :options="ouiNon"
    />
  </div>
</template>

<style scoped lang="scss">
.questions {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-5);
}

.questions__intro {
  margin: 0;
  font-size: 0.875rem;
  color: var(--text-mention-grey);
}
</style>
