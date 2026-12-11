<script setup lang="ts">
import type { Offre } from './store'
import { computed, ref, watch } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import { useNav } from './nav'
import { annulerAutorisation, restaurerSocle, sauvegarder, socleModifie } from './store'

// Une fois l'offre autorisée, modifier un champ du socle annule l'autorisation (doc PO, section 4) : un message prévient
// avant. « Garder l'autorisation » remet la valeur autorisée ; « Modifier quand même » fait repasser l'offre en brouillon.
// Une fois l'offre publiée, le socle est verrouillé : la valeur autorisée est remise, avec un message.
const props = defineProps<{ offre: Offre }>()
const { notifier } = useNav()
const ouvert = ref(false)
const champs = computed(() => socleModifie(props.offre))

watch(() => champs.value.join('|'), (liste) => {
  if (!liste) {
    return
  }
  if (props.offre.etat !== 'brouillon') {
    restaurerSocle(props.offre)
    notifier(`${champs.value.join(', ') || 'Ce champ'} ne peut plus être modifié : l'offre autorisée est publiée.`)
    return
  }
  ouvert.value = true
})

function garder() {
  restaurerSocle(props.offre)
  ouvert.value = false
}
function modifier() {
  annulerAutorisation(props.offre, champs.value)
  sauvegarder()
  ouvert.value = false
  notifier('Autorisation annulée : l\'offre est revenue en brouillon. Demandez de nouveau l\'autorisation une fois vos modifications faites.')
}
</script>

<template>
  <CspDialog
    :open="ouvert"
    title="Modifier ce champ annule l'autorisation"
    size="md"
    @update:open="(v: boolean) => !v && garder()"
  >
    <p class="texte">
      <strong>{{ champs.join(', ') }}</strong> fait partie de ce que les valideurs ont autorisé.
      Si vous le modifiez, l'offre repasse en brouillon et il faudra demander de nouveau l'autorisation.
    </p>
    <template #footer>
      <CspButton
        label="Garder l'autorisation"
        variant="secondary"
        @click="garder"
      />
      <CspButton
        label="Modifier quand même"
        @click="modifier"
      />
    </template>
  </CspDialog>
</template>

<style scoped lang="scss">
.texte {
  margin: 0;
}
</style>
