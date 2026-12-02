<script setup lang="ts">
import type { Candidature, Colonne } from '../data/donnees'
import { computed, ref } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCheckbox from '@/components/base/CspCheckbox/CspCheckbox.vue'
import { COLONNES, nomComplet, OFFRE, ORGANISME } from '../data/donnees'

// Kanban simplifié d'un recrutement, commun aux variantes : on refuse une candidature depuis sa carte, ou plusieurs
// d'un coup en les cochant. Le pied de colonne rappelle le statut visible par le candidat, comme dans l'application.

const props = defineProps<{ parColonne: Record<Colonne, Candidature[]>, avecEcrire?: boolean }>()
const emit = defineEmits<{ refuser: [candidatures: Candidature[]], ecrire: [candidature: Candidature] }>()

const coches = ref<string[]>([])
const selection = computed(() => COLONNES.flatMap(col => props.parColonne[col.id]).filter(c => coches.value.includes(c.id)))

function cocher(id: string, valeur: boolean | undefined) {
  coches.value = valeur ? [...coches.value, id] : coches.value.filter(c => c !== id)
}

function refuser(candidatures: Candidature[]) {
  emit('refuser', candidatures)
  coches.value = []
}
</script>

<template>
  <div class="kanban-page">
    <p class="kanban-page__fil">
      Accueil › Recrutements › {{ OFFRE }}
    </p>
    <h1 class="kanban-page__titre">
      {{ OFFRE }}
    </h1>
    <p class="kanban-page__meta">
      {{ ORGANISME }} · Toulouse (31) · Catégorie B
    </p>

    <div class="kanban-page__barre">
      <span>{{ COLONNES.reduce((n, col) => n + parColonne[col.id].length, 0) }} candidatures</span>
      <CspButton
        v-if="selection.length"
        :label="`Refuser la sélection (${selection.length})`"
        icon="ri:close-circle-line"
        is-icon-left
        variant="secondary"
        size="sm"
        @click="refuser(selection)"
      />
    </div>

    <div class="kanban">
      <section
        v-for="col in COLONNES"
        :key="col.id"
        class="colonne"
        :style="{ borderTopColor: col.couleur }"
      >
        <h2 class="colonne__titre">
          {{ col.nom }} <span class="colonne__compte">{{ parColonne[col.id].length }}</span>
        </h2>
        <ul class="colonne__cartes">
          <li
            v-for="c in parColonne[col.id]"
            :key="c.id"
            class="carte"
          >
            <div class="carte__tete">
              <CspCheckbox
                v-if="col.id !== 'refus'"
                variant="checkbox-only"
                :label="`Sélectionner ${nomComplet(c)}`"
                size="sm"
                :model-value="coches.includes(c.id)"
                @update:model-value="cocher(c.id, $event)"
              />
              <strong class="carte__nom">{{ nomComplet(c) }}</strong>
              <CspButton
                v-if="col.id !== 'refus'"
                class="carte__refuser"
                label="Refuser"
                variant="tertiary-no-outline"
                size="sm"
                @click="refuser([c])"
              />
            </div>
            <span class="carte__depuis">{{ c.depuis }}</span>
            <CspBadge
              v-if="c.prevenu === 'message'"
              class="carte__badge"
              label="Message de refus envoyé"
              type="success"
              variant="soft"
              size="sm"
            />
            <CspBadge
              v-else-if="c.prevenu === 'non'"
              class="carte__badge"
              label="Candidat pas encore prévenu"
              type="warning"
              variant="soft"
              size="sm"
            />
            <CspButton
              v-if="avecEcrire && c.prevenu === 'non'"
              class="carte__badge"
              label="Écrire au candidat"
              icon="ri:mail-send-line"
              is-icon-left
              variant="tertiary"
              size="sm"
              @click="emit('ecrire', c)"
            />
          </li>
        </ul>
        <footer class="colonne__pied">
          Statut visible par le candidat : <strong>{{ col.statut }}</strong>
        </footer>
      </section>
    </div>
  </div>
</template>

<style scoped lang="scss">
.kanban-page {
  min-height: 100vh;
  padding: var(--csp-space-6) var(--csp-space-8);
  background: var(--background-default-grey);
}

.kanban-page__fil,
.kanban-page__meta {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.kanban-page__titre {
  margin: var(--csp-space-2) 0 var(--csp-space-1);
  font-size: 1.75rem;
}

.kanban-page__barre {
  display: flex;
  align-items: center;
  gap: var(--csp-space-4);
  min-height: 2.5rem;
  margin: var(--csp-space-6) 0 var(--csp-space-3);
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.kanban {
  display: grid;
  grid-template-columns: repeat(3, minmax(16rem, 1fr));
  gap: var(--csp-space-4);
}

.colonne {
  display: flex;
  flex-direction: column;
  border: 1px solid var(--border-default-grey);
  border-top-width: 3px;
  background: var(--background-alt-grey);
}

.colonne__titre {
  margin: 0;
  padding: var(--csp-space-3);
  font-size: var(--csp-font-size-sm);
  font-weight: 700;
}

.colonne__compte {
  margin-left: var(--csp-space-1);
  color: var(--text-mention-grey);
}

.colonne__cartes {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: var(--csp-space-2);
  margin: 0;
  padding: 0 var(--csp-space-3) var(--csp-space-3);
  list-style: none;
}

.carte {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-1);
  padding: var(--csp-space-3);
  border: 1px solid var(--border-default-grey);
  background: var(--background-default-grey);
}

.carte__tete {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
}

.carte__nom {
  flex: 1;
  font-size: var(--csp-font-size-sm);
}

.carte__refuser {
  opacity: 0;
}

.carte:hover .carte__refuser,
.carte:focus-within .carte__refuser {
  opacity: 1;
}

.carte__depuis {
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.carte__badge {
  align-self: flex-start;
}

.colonne__pied {
  padding: var(--csp-space-3);
  border-top: 1px solid var(--border-default-grey);
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}
</style>
