<script setup lang="ts">
import type { PartieOffre } from './etapes'
import type { Offre } from './store'
import { computed } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import { champsObligatoires } from './aide'
import { useDemande } from './demande'
import ListeCorrections from './ListeCorrections.vue'
import { aValiderParMoi, leComplet } from './store'

// En tête du formulaire : où en est l'autorisation et ce qu'il reste à faire (Alice, 11 et 16/12/2026). Les champs qui
// manquent sont nommés, et le bouton mène à la demande.
const props = defineProps<{ offre: Offre }>()
const emit = defineEmits<{ demander: [], aller: [partie: PartieOffre, label: string] }>()
const o = computed(() => props.offre)
const { aDemander, aCorriger, champs, remplis, complet, manquants } = useDemande(o)
const reste = computed(() => champsObligatoires(o.value).filter(c => !c.ok).map(c => c.label.toLowerCase()))
</script>

<template>
  <CspCallout
    v-if="aDemander && o.correction"
    :variant="aCorriger.length ? 'warning' : 'success'"
    :title="aCorriger.length ? `Correction demandée par ${o.correction.par} (${o.correction.nom}) ${leComplet(o.correction.le)}` : 'Corrections faites : vous pouvez renvoyer la demande'"
  >
    <div class="contenu">
      <ListeCorrections
        :offre="o"
        @aller="(p, l) => emit('aller', p, l)"
      />
      <CspButton
        v-if="!aCorriger.length"
        label="Renvoyer la demande"
        size="sm"
        icon="ri:send-plane-line"
        is-icon-left
        @click="emit('demander')"
      />
    </div>
  </CspCallout>
  <CspCallout
    v-else-if="aDemander"
    :variant="complet ? 'success' : 'info'"
    :title="complet ? 'Vous pouvez demander l\'autorisation de recrutement' : `Autorisation de recrutement : ${remplis} / ${champs.length} informations remplies`"
    :description="complet ? 'Les informations nécessaires sont remplies. Vous pouvez aussi finir l\'annonce d\'abord.' : `Pour demander l'autorisation, il manque : ${manquants.join(', ').toLowerCase()}.`"
  >
    <CspButton
      :label="complet ? 'Demander l\'autorisation' : 'Voir la demande d\'autorisation'"
      size="sm"
      variant="secondary"
      icon="ri:shield-check-line"
      is-icon-left
      @click="emit('demander')"
    />
  </CspCallout>
  <CspCallout
    v-else-if="o.validationEtat === 'en_attente' && aValiderParMoi(o)"
    variant="info"
    title="Vous êtes valideur de cette offre"
    description="Vous pouvez la corriger et remplir les références du poste avant de répondre, depuis la page de l'offre."
  />
  <CspCallout
    v-else-if="o.validationEtat === 'en_attente'"
    variant="info"
    :title="`Demande d'autorisation envoyée ${leComplet(o.validationDemandeeLe)}`"
    description="Les informations examinées par les valideurs sont verrouillées. Vous pouvez compléter le reste de l'annonce."
  />
  <CspCallout
    v-else-if="o.validationEtat === 'validee'"
    variant="success"
    :title="`Recrutement autorisé ${leComplet(o.validationObtenueLe)}`"
    :description="reste.length ? `Les champs autorisés sont verrouillés. Avant de publier, il reste à remplir : ${reste.join(', ')}.` : 'Les champs autorisés sont verrouillés ; vous pouvez modifier le reste de l\'annonce ou publier l\'offre.'"
  />
  <CspCallout
    v-else-if="o.validationEtat === 'refusee'"
    variant="error"
    title="Recrutement refusé"
    description="L'offre reste consultable mais n'est plus modifiable. Pour relancer le recrutement, dupliquez-la."
  />
</template>

<style scoped lang="scss">
.contenu {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--csp-space-3);
}
</style>
