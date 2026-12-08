<script setup lang="ts">
// Tiroir « Valider et envoyer pour vérification » (Alice, 08/12/2026) : l'équipe part de l'ordre des notes (ou de
// l'ordre déjà envoyé, si un changement a été demandé), peut remonter un candidat (glisser) ; chaque candidat remonté
// au-dessus de sa place selon les notes demande un motif (priorité légale de mutation…). Le classement envoyé garde
// les deux rangs.
/* eslint-disable no-restricted-imports -- proto : format du nom de l'application */
import type { CandidatureListe } from '@/features/candidatures/types'
import { computed, ref, watch } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import CspDrawerFooter from '@/components/base/CspDrawer/CspDrawerFooter.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'
import CspSortableList from '@/components/base/CspSortableList/CspSortableList.vue'
import { formatCandidatName } from '@/features/candidatures/format'
import { classementDe, derniereReponse, envoyerClassement, evaluationDe, MOTIFS_REMONTEE, ordinal, ordreNotes, placesDe, total, VALIDEURS } from '../../data/evaluations'
import TotalNote from '../../shared/TotalNote.vue'

const props = defineProps<{ recrutementUuid: string, candidatures: CandidatureListe[] }>()
const open = defineModel<boolean>('open', { default: false })

const base = computed(() => ordreNotes(props.candidatures))
const places = computed(() => placesDe(props.candidatures))
const nonEvaluees = computed(() => props.candidatures.length - base.value.length)

const ordre = ref<CandidatureListe[]>([])
const motifs = ref<Record<string, string>>({})

// Changement d'ordre demandé : on repart de l'ordre envoyé (candidatures nouvellement évaluées à la fin).
const precedent = computed(() => {
  const c = classementDe(props.recrutementUuid)
  return c?.etat === 'a_revoir' ? c : undefined
})
const demande = computed(() => derniereReponse(precedent.value))

watch(open, (o) => {
  if (o) {
    const p = precedent.value
    if (p) {
      const envoyees = p.ordre.map(u => base.value.find(c => c.uuid === u)).filter((c): c is CandidatureListe => Boolean(c))
      ordre.value = [...envoyees, ...base.value.filter(c => !p.ordre.includes(c.uuid))]
      motifs.value = { ...p.motifs }
    }
    else {
      ordre.value = [...base.value]
      motifs.value = {}
    }
  }
})

function indexNotes(c: CandidatureListe): number {
  return base.value.findIndex(x => x.uuid === c.uuid)
}

function remonte(c: CandidatureListe, index: number): boolean {
  return index < indexNotes(c)
}

const prioritairesNonRemontes = computed(() => ordre.value.filter((c, i) => evaluationDe(c).prioritesMutation.length && !remonte(c, i) && i > 0))
const motifsManquants = computed(() => ordre.value.filter((c, i) => remonte(c, i) && !motifs.value[c.uuid]).length)
const modifie = computed(() => ordre.value.some((c, i) => c.uuid !== base.value[i]?.uuid))

const OPTIONS_MOTIF = MOTIFS_REMONTEE.map(m => ({ value: m, label: m }))

function valider() {
  const remontes = Object.fromEntries(ordre.value
    .map((c, i) => [c.uuid, remonte(c, i) ? motifs.value[c.uuid] : undefined] as const)
    .filter((x): x is readonly [string, string] => Boolean(x[1])))
  envoyerClassement(props.recrutementUuid, ordre.value.map(c => c.uuid), remontes)
  open.value = false
}
</script>

<template>
  <CspDrawer
    v-model:open="open"
    title="Valider et envoyer pour vérification"
    :description="`Le classement part de l'ordre des notes. Remontez un candidat si besoin, par exemple au titre d'une priorité légale de mutation : un motif est alors demandé. Il sera envoyé pour vérification à ${VALIDEURS.join(', ')}.`"
    size="lg"
  >
    <div class="valider-classement">
      <CspCallout
        v-if="demande"
        variant="warning"
        :title="`Changement d'ordre demandé par ${demande.qui}`"
        :description="demande.commentaire"
      />
      <CspCallout
        v-if="prioritairesNonRemontes.length"
        variant="info"
        title="Priorité légale de mutation"
      >
        <template #description>
          {{ prioritairesNonRemontes.map(c => formatCandidatName(c.candidat)).join(', ') }}
          {{ prioritairesNonRemontes.length > 1 ? 'bénéficient' : 'bénéficie' }} d'une priorité légale de mutation.
          À mérite comparable, un candidat prioritaire peut passer devant.
        </template>
      </CspCallout>

      <CspSortableList
        :items="ordre"
        :get-item-key="c => c.uuid"
        :get-item-label="c => formatCandidatName(c.candidat)"
        show-position
        handle-placement="gutter"
        @reorder="ordre = $event"
      >
        <template #header>
          <span class="valider-classement__col-nom">Candidat</span>
          <span class="valider-classement__col-notes">Selon les notes</span>
        </template>
        <template #item="{ item, index }">
          <div class="valider-classement__ligne">
            <div class="valider-classement__nom">
              <strong>{{ formatCandidatName(item.candidat) }}</strong>
              <span class="valider-classement__badges">
                <CspBadge
                  v-if="evaluationDe(item).prioritesMutation.length"
                  :label="evaluationDe(item).prioritesMutation.length > 1 ? `${evaluationDe(item).prioritesMutation.length} priorités de mutation` : 'Priorité de mutation'"
                  :title="evaluationDe(item).prioritesMutation.join(', ')"
                  type="warning"
                  size="sm"
                />
                <CspBadge
                  v-if="item.etape.categorie === 'REFUS'"
                  label="Non favorable"
                  type="error"
                  variant="soft"
                  size="sm"
                />
                <CspBadge
                  v-if="remonte(item, index)"
                  :label="`Remonté de ${indexNotes(item) - index} place${indexNotes(item) - index > 1 ? 's' : ''}`"
                  icon="ri:arrow-up-line"
                  type="info"
                  variant="soft"
                  size="sm"
                />
              </span>
            </div>
            <div class="valider-classement__notes">
              <span>{{ ordinal(places.get(item.uuid)!.rang!) }}{{ places.get(item.uuid)!.exAequo ? ' ex aequo' : '' }}</span>
              <TotalNote
                :total="total(evaluationDe(item))"
                compact
              />
            </div>
            <CspSelect
              v-if="remonte(item, index)"
              v-model="motifs[item.uuid]"
              class="valider-classement__motif"
              :options="OPTIONS_MOTIF"
              label="Motif de la remontée"
              placeholder="Choisir un motif"
              size="sm"
            />
          </div>
        </template>
      </CspSortableList>

      <CspButton
        v-if="modifie"
        class="valider-classement__revenir"
        label="Revenir à l'ordre des notes"
        icon="ri:arrow-go-back-line"
        is-icon-left
        variant="tertiary-no-outline"
        size="sm"
        @click="ordre = [...base]; motifs = {}"
      />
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

.valider-classement__col-nom {
  flex: 1;
}

.valider-classement__col-notes {
  width: 9rem;
  text-align: end;
}

.valider-classement__ligne {
  display: grid;
  flex: 1;
  grid-template-columns: minmax(0, 1fr) 9rem;
  align-items: center;
  gap: 0.5rem 1rem;
  min-width: 0;
}

.valider-classement__nom {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  font-size: 0.875rem;
}

.valider-classement__badges {
  display: flex;
  flex-wrap: wrap;
  gap: 0.25rem;
}

.valider-classement__notes {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 0.5rem;
  color: var(--text-mention-grey);
  font-size: 0.875rem;
}

.valider-classement__motif {
  grid-column: 1 / -1;
  max-width: 22rem;
}

.valider-classement__revenir {
  align-self: flex-start;
}

.valider-classement__aide {
  margin: 0;
  color: var(--text-mention-grey);
  font-size: 0.875rem;
}
</style>
