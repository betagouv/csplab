<script setup lang="ts">
// Dialogue « Demander un changement d'ordre » (Alice, 08/12/2026) : la personne qui valide renvoie le classement à
// l'équipe avec un commentaire obligatoire.
import { ref, watch } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspTextarea from '@/components/base/CspTextarea/CspTextarea.vue'
import { repondreClassement } from '../../data/evaluations'

const props = defineProps<{ recrutementUuid: string }>()
const open = defineModel<boolean>('open', { default: false })

const commentaire = ref('')
watch(open, (o) => {
  if (o) {
    commentaire.value = ''
  }
})

function envoyer() {
  repondreClassement(props.recrutementUuid, 'a_revoir', commentaire.value.trim())
  open.value = false
}
</script>

<template>
  <CspDialog
    v-model:open="open"
    title="Demander un changement d'ordre"
    description="Le classement revient à l'équipe de recrutement avec votre commentaire. Elle pourra le modifier et vous le renvoyer."
  >
    <CspTextarea
      v-model="commentaire"
      label="Changement demandé"
      placeholder="Par exemple : candidat prioritaire à reclasser, entretien à prévoir."
      :rows="4"
    />
    <template #footer>
      <CspButton
        label="Annuler"
        variant="secondary"
        @click="open = false"
      />
      <CspButton
        label="Renvoyer à l'équipe"
        icon="ri:arrow-go-back-line"
        is-icon-left
        :disabled="!commentaire.trim()"
        @click="envoyer"
      />
    </template>
  </CspDialog>
</template>
