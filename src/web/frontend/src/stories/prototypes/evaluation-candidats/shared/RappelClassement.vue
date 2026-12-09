<script setup lang="ts">
// Rappel du classement sur une carte du kanban (Alice, 08/12/2026) : rang dans la grille de sélection et total. Trois
// façons de l'afficher (`styleRappel.ts`). Le rang est celui de tout le recrutement, comme dans la grille.
/* eslint-disable no-restricted-imports -- proto : liste des candidatures du recrutement, déjà chargée par le kanban */
import { useQuery } from '@pinia/colada'
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { candidatureListeQuery } from '@/features/candidatures/queries'
import { classementDe, evaluationDe, nbNotes, nombreEvalues, ordinal, placesDe, rangFinal } from '../data/evaluations'
import { styleRappel } from './styleRappel'
import TotalNote from './TotalNote.vue'

const props = defineProps<{ candidatureUuid: string }>()

const route = useRoute()
const liste = useQuery(() => candidatureListeQuery({
  organismeUuid: String(route.params.organismeUuid),
  recrutementUuid: String(route.params.recrutementUuid),
}))

const recrutementUuid = computed(() => String(route.params.recrutementUuid))
// Classement validé : la pastille montre le rang final ; le rang des notes est lu par les lecteurs d'écran.
// Pas d'infobulle (Alice, 09/12/2026) : le survol n'est pas accessible et la carte se déplace en glisser-déposer ; le
// détail (total, avis) est dans la fiche et la grille.
// Seulement une fois validé par la personne qui valide (circuit de validation).
const valide = computed(() => {
  const c = classementDe(recrutementUuid.value)
  return c?.etat === 'valide' ? c : undefined
})
const final = computed(() => (valide.value ? rangFinal(recrutementUuid.value, props.candidatureUuid) : null))
const motif = computed(() => valide.value?.motifs[props.candidatureUuid])
const toutes = computed(() => liste.data.value?.results ?? [])
const ligne = computed(() => toutes.value.find(c => c.uuid === props.candidatureUuid))
const place = computed(() => placesDe(toutes.value).get(props.candidatureUuid))
// Refusé : il garde son rang (pastille grise) et affiche son avis non favorable.
const refusee = computed(() => ligne.value?.etape.categorie === 'REFUS')
const notes = computed(() => (ligne.value ? nbNotes(evaluationDe(ligne.value)) : 0))
const description = computed(() => {
  const p = place.value
  if (!p?.rang) {
    return ''
  }
  const notes = `${ordinal(p.rang)}${p.exAequo ? ' ex aequo' : ''} sur ${nombreEvalues(toutes.value)} candidatures évaluées, ${p.total} sur 15`
  const rang = final.value
    ? `Rang final ${ordinal(final.value)}${motif.value ? ` (remonté : ${motif.value})` : ''}. Selon les notes : ${notes}`
    : notes
  return refusee.value ? `${rang}, avis non favorable` : rang
})

// Essai « coin-pouce » (Alice, 09/12/2026) : pouce de l'avis général à côté du rang.
const avis = computed(() => (ligne.value ? evaluationDe(ligne.value).conclusion : null))
const LIBELLES_AVIS = { favorable: 'Avis général favorable', non_favorable: 'Avis général défavorable' } as const
const descriptionPouce = computed(() => [avis.value ? LIBELLES_AVIS[avis.value] : '', description.value.replace(', avis non favorable', '')].filter(Boolean).join('. '))
</script>

<template>
  <!-- 1re version : pastilles de couleur -->
  <p
    v-if="ligne && styleRappel === 'pastilles'"
    class="rappel-classement"
  >
    <span
      v-if="place?.rang"
      class="rappel-classement__rang"
      :class="{ 'rappel-classement__rang--refusee': refusee, 'rappel-classement__rang--final': final }"
      aria-hidden="true"
    >
      <CspIcon
        v-if="final"
        :name="motif ? 'ri:arrow-up-line' : 'ri:checkbox-circle-fill'"
        :size="12"
      />
      {{ ordinal(final ?? place.rang) }}
    </span>
    <TotalNote
      :total="place?.total ?? null"
      :notes="notes"
      compact
      :aria-hidden="description ? 'true' : undefined"
    />
    <CspBadge
      v-if="refusee"
      label="Défavorable"
      type="error"
      variant="soft"
      size="sm"
      aria-hidden="true"
    />
    <span
      v-if="description"
      class="sr-only"
    >Classement : {{ description }}</span>
  </p>

  <!-- Discret : texte gris sur la ligne de la date, sans couleur -->
  <span
    v-else-if="ligne && styleRappel === 'discret'"
    class="rappel-discret"
    :class="{ 'rappel-discret--refusee': refusee }"
  >
    <template v-if="place?.rang">
      <CspIcon
        :name="motif ? 'ri:arrow-up-line' : 'ri:medal-line'"
        :size="14"
        aria-hidden="true"
      />
      <span aria-hidden="true"><strong>{{ ordinal(final ?? place.rang) }}</strong> · {{ place.total }}/15</span>
      <span class="sr-only">Classement : {{ description }}</span>
    </template>
    <template v-else>{{ notes ? `${notes}/5 notés` : 'À évaluer' }}</template>
  </span>

  <!-- Coin et pouce : le pouce de l'avis général, puis le rang, en haut à droite -->
  <span
    v-else-if="ligne && styleRappel === 'coin-pouce' && (place?.rang || avis)"
    class="rappel-coin"
    :class="{ 'rappel-coin--refusee': refusee }"
  >
    <CspIcon
      v-if="avis"
      class="rappel-coin__pouce"
      :class="`rappel-coin__pouce--${avis}`"
      :name="avis === 'favorable' ? 'ri:thumb-up-fill' : 'ri:thumb-down-fill'"
      :size="14"
      aria-hidden="true"
    />
    <CspIcon
      v-if="motif"
      name="ri:arrow-up-line"
      :size="12"
      aria-hidden="true"
    />
    <span
      v-if="place?.rang"
      aria-hidden="true"
    >{{ ordinal(final ?? place.rang) }}</span>
    <span class="sr-only">{{ descriptionPouce }}</span>
  </span>

  <!-- Coin : le rang seul en haut à droite ; total et avis dans la fiche et la grille -->
  <span
    v-else-if="ligne && styleRappel === 'coin' && place?.rang"
    class="rappel-coin"
    :class="{ 'rappel-coin--refusee': refusee }"
  >
    <CspIcon
      v-if="motif"
      name="ri:arrow-up-line"
      :size="12"
      aria-hidden="true"
    />
    <span aria-hidden="true">{{ ordinal(final ?? place.rang) }}</span>
    <span class="sr-only">Classement : {{ description }}</span>
  </span>
</template>

<style scoped lang="scss">
.rappel-discret {
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
  margin-left: auto;
  color: var(--text-mention-grey);
  font-size: 0.75rem;
  white-space: nowrap;

  strong {
    color: var(--text-title-grey);
  }

  &--refusee {
    text-decoration: line-through;

    strong {
      color: var(--text-mention-grey);
    }
  }
}

.rappel-coin {
  position: absolute;
  top: 0.625rem;
  right: 0.75rem;
  display: inline-flex;
  align-items: center;
  gap: 0.125rem;
  color: var(--text-title-grey);
  font-size: 0.75rem;
  font-weight: 700;

  &--refusee {
    color: var(--text-mention-grey);
    text-decoration: line-through;
  }
}

.rappel-coin__pouce {
  margin-right: 0.25rem;

  &--favorable {
    color: var(--text-default-success);
  }

  &--non_favorable {
    color: var(--text-default-error);
  }
}

.rappel-classement {
  display: flex;
  align-items: center;
  gap: 0.375rem;
  margin: 0.25rem 0 0;
}

.rappel-classement__rang {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 1.75rem;
  height: 1.375rem;
  padding: 0 0.375rem;
  border-radius: 0.75rem;
  background: var(--background-action-high-blue-france);
  color: var(--text-inverted-blue-france);
  font-size: 0.75rem;
  font-weight: 700;

  &--final {
    gap: 0.125rem;
  }

  &--refusee {
    background: var(--background-contrast-grey);
    color: var(--text-mention-grey);
  }
}
</style>
