<script setup lang="ts">
import type { Offre } from './store'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import { useNav } from './nav'
import { supprimerOffre } from './store'

// Confirmation de la suppression d'un brouillon (ticket #3017, Alice, 30/12/2026), depuis la liste ou la page de l'offre.
// Puis retour sur l'onglet « En préparation » de la liste.
const props = defineProps<{ offre: Offre }>()
const open = defineModel<boolean>('open', { required: true })
const { aller, notifier } = useNav()

function confirmer() {
  const titre = props.offre.titre || 'Sans titre'
  open.value = false
  supprimerOffre(props.offre)
  aller({ nom: 'offres', filtre: 'brouillon' })
  notifier(`Brouillon « ${titre} » supprimé.`)
}
</script>

<template>
  <CspDialog
    v-model:open="open"
    title="Supprimer le brouillon ?"
    size="sm"
  >
    <p class="texte">
      Le brouillon «&nbsp;{{ offre.titre || 'Sans titre' }}&nbsp;» sera supprimé définitivement. Cette action ne peut pas être annulée.
    </p>
    <template #footer>
      <CspButton
        label="Annuler"
        variant="secondary"
        @click="open = false"
      />
      <CspButton
        label="Supprimer le brouillon"
        @click="confirmer"
      />
    </template>
  </CspDialog>
</template>

<style scoped lang="scss">
.texte {
  margin: 0;
}
</style>
