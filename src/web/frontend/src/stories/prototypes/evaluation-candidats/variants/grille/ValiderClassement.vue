<script setup lang="ts">
// Tiroir « Valider et envoyer pour vérification » (Alice, 08/12/2026), simplifié le 09/12/2026 : le rang s'ajuste
// dans la grille (colonne « Rang proposé ») ; le tiroir ne demande plus que le motif de chaque candidat remonté
// au-dessus de son rang des notes, puis envoie. Le classement envoyé garde les deux rangs.
/* eslint-disable no-restricted-imports -- proto : format du nom de l'application */
import type { CandidatureListe } from '@/features/candidatures/types'
import { computed, ref, watch } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import CspDrawerFooter from '@/components/base/CspDrawer/CspDrawerFooter.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'
import { formatCandidatName } from '@/features/candidatures/format'
import { classementDe, derniereReponse, envoyerClassement, MOTIFS_REMONTEE, ordreNotes, ordrePropose, placesDe, VALIDEURS } from '../../data/evaluations'

const props = defineProps<{ recrutementUuid: string, candidatures: CandidatureListe[] }>()
const open = defineModel<boolean>('open', { default: false })

const base = computed(() => ordreNotes(props.candidatures))
const places = computed(() => placesDe(props.candidatures))
const nonEvaluees = computed(() => props.candidatures.length - base.value.length)

const ordre = ref<CandidatureListe[]>([])
const motifs = ref<Record<string, string>>({})

// Changement d'ordre demandé : rappel de la demande.
const precedent = computed(() => {
  const c = classementDe(props.recrutementUuid)
  return c?.etat === 'a_revoir' ? c : undefined
})
const demande = computed(() => derniereReponse(precedent.value))

watch(open, (o) => {
  if (o) {
    ordre.value = ordrePropose(props.recrutementUuid, props.candidatures)
      .map(u => base.value.find(c => c.uuid === u))
      .filter((c): c is CandidatureListe => Boolean(c))
    motifs.value = { ...precedent.value?.motifs }
  }
})

/** Candidats placés au-dessus de leur rang des notes : un motif est demandé pour chacun. */
const remontes = computed(() => ordre.value
  .map((c, i) => ({ c, rang: i + 1, rangNotes: places.value.get(c.uuid)?.rang ?? i + 1 }))
  .filter(r => r.rang < r.rangNotes))
const motifsManquants = computed(() => remontes.value.filter(r => !motifs.value[r.c.uuid]).length)

const OPTIONS_MOTIF = MOTIFS_REMONTEE.map(m => ({ value: m, label: m }))

function valider() {
  const choisis = Object.fromEntries(remontes.value.map(r => [r.c.uuid, motifs.value[r.c.uuid]!]))
  envoyerClassement(props.recrutementUuid, ordre.value.map(c => c.uuid), choisis)
  open.value = false
}
</script>

<template>
  <CspDrawer
    v-model:open="open"
    title="Valider et envoyer pour vérification"
    :description="`Le classement de la grille (${ordre.length} candidat${ordre.length > 1 ? 's' : ''}, colonne « Rang proposé ») sera envoyé pour vérification à ${VALIDEURS.join(', ')}.`"
    size="md"
  >
    <div class="valider-classement">
      <CspCallout
        v-if="demande"
        variant="warning"
        :title="`Changement d'ordre demandé par ${demande.qui}`"
        :description="demande.commentaire"
      />

      <template v-if="remontes.length">
        <p class="valider-classement__intro">
          {{ remontes.length > 1 ? 'Ces candidats sont placés' : 'Ce candidat est placé' }} au-dessus de {{ remontes.length > 1 ? 'leur' : 'son' }} rang des notes. Précisez le motif.
        </p>
        <ul class="valider-classement__liste">
          <li
            v-for="r in remontes"
            :key="r.c.uuid"
            class="valider-classement__ligne"
          >
            <div class="valider-classement__nom">
              <strong>{{ formatCandidatName(r.c.candidat) }}</strong>
              <span>Rang {{ r.rang }} · {{ r.rangNotes }} selon les notes</span>
            </div>
            <CspSelect
              v-model="motifs[r.c.uuid]"
              :options="OPTIONS_MOTIF"
              label="Motif"
              placeholder="Choisir un motif"
              size="sm"
            />
          </li>
        </ul>
      </template>
      <p
        v-else
        class="valider-classement__intro"
      >
        Le classement suit l'ordre des notes.
      </p>

      <p
        v-if="nonEvaluees"
        class="valider-classement__aide"
      >
        {{ nonEvaluees }} candidature{{ nonEvaluees > 1 ? 's' : '' }} non évaluée{{ nonEvaluees > 1 ? 's' : '' }} ne {{ nonEvaluees > 1 ? 'sont' : 'est' }} pas classée{{ nonEvaluees > 1 ? 's' : '' }}.
      </p>
    </div>

    <CspDrawerFooter>
      <CspButton
        label="Annuler"
        variant="secondary"
        @click="open = false"
      />
      <CspButton
        :label="motifsManquants ? `Motif à préciser (${motifsManquants})` : 'Valider et envoyer'"
        icon="ri:send-plane-line"
        is-icon-left
        :disabled="motifsManquants > 0"
        @click="valider"
      />
    </CspDrawerFooter>
  </CspDrawer>
</template>

<style scoped lang="scss">
.valider-classement {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.valider-classement__intro {
  margin: 0;
}

.valider-classement__liste {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  margin: 0;
  padding: 0;
  list-style: none;
}

.valider-classement__ligne {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid var(--border-default-grey);
}

.valider-classement__nom {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;

  span {
    color: var(--text-mention-grey);
    font-size: 0.875rem;
  }
}

.valider-classement__aide {
  margin: 0;
  color: var(--text-mention-grey);
  font-size: 0.875rem;
}
</style>
