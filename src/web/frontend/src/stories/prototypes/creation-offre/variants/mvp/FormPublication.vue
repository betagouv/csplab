<script setup lang="ts">
import type { Offre } from './store'
import { computed } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import ChampsPublication from './ChampsPublication.vue'
import { dateLongue, SUPPORT_MAITRE } from './store'

// Étape 8 « Publication sur Choisir le Service Public » (Alice, 03/12/2026), séparée de la multidiffusion : la date de
// fin de publication, obligatoire. Une fois l'offre en ligne, elle se change avec « Prolonger ».
const props = defineProps<{ offre: Offre, lecture?: boolean }>()
const o = computed(() => props.offre)
const publication = computed(() => o.value.publications[SUPPORT_MAITRE.id])
</script>

<template>
  <div class="publication">
    <p
      v-if="publication"
      class="texte texte--etat"
    >
      <CspBadge
        :label="publication.etat === 'publiee' ? 'En ligne' : 'Arrêtée'"
        :type="publication.etat === 'publiee' ? 'success' : 'info'"
        size="sm"
      />
      Depuis le {{ publication.debut }} · jusqu'au {{ dateLongue(publication.fin) }}
    </p>
    <template v-else>
      <p class="texte">
        L'offre est publiée par défaut sur {{ SUPPORT_MAITRE.nom }}, dès que vous cliquez sur «&nbsp;Publier&nbsp;».
      </p>
      <p
        v-if="lecture"
        class="texte"
      >
        <span class="texte__label">Date de fin de publication</span>
        {{ o.dateFin ? dateLongue(o.dateFin) : 'À renseigner' }}
      </p>
      <ChampsPublication
        v-else
        :offre="o"
      />
    </template>
  </div>
</template>

<style scoped lang="scss">
.publication {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
  max-width: 60rem;
}

.texte {
  margin: 0;
  font-size: var(--csp-font-size-sm);
}

.texte--etat {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-3);
}

.texte__label {
  display: block;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}
</style>
