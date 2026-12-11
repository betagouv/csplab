<script setup lang="ts">
import type { Offre } from './store'
import { computed } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspInput from '@/components/base/CspInput/CspInput.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'
import FieldRow from '../../shared/FieldRow.vue'
import ChampSimple from './ChampSimple.vue'
import { estValideur, MOTIFS_DEPART, MOTIFS_RECRUTEMENT } from './store'

// Informations internes de l'autorisation (doc PO « Création manuelle des offres », section 4) : six champs repris de
// la DAR, jamais publiés. Le demandeur en remplit trois avant la demande (le motif fait partie du socle) ; les valideurs
// remplissent les trois autres pendant l'autorisation. Étape « Informations internes » (variante 1) ou fin de la
// première étape « Le recrutement à autoriser » (variante 2).
const props = defineProps<{ offre: Offre }>()
const o = computed(() => props.offre)

function modele(cle: 'motifRecrutement' | 'motifDepart' | 'groupeRifseep') {
  return computed({
    get: () => o.value[cle] || 'aucun',
    set: (v: string) => (o.value[cle] = v === 'aucun' ? '' : v),
  })
}
const motif = modele('motifRecrutement')
const depart = modele('motifDepart')
const rifseep = modele('groupeRifseep')
const opts = (l: string[], vide: string) => [{ value: 'aucun', label: vide }, ...l.map(v => ({ value: v, label: v }))]
const RIFSEEP = ['Groupe 1', 'Groupe 2', 'Groupe 3', 'Groupe 4']
const avecAgent = computed(() => ['Remplacement', 'Renouvellement'].includes(o.value.motifRecrutement))
// Les champs des valideurs ne se remplissent que par eux, pendant l'autorisation.
const valideur = computed(() => o.value.validationEtat === 'en_attente' && estValideur(o.value))
const champsValideurs = computed(() => [
  { label: 'Code poste', valeur: o.value.codePoste },
  { label: 'Groupe RIFSEEP', valeur: o.value.groupeRifseep },
  { label: 'Cycle de travail', valeur: o.value.cycleTravail },
])
</script>

<template>
  <div class="interne">
    <section class="bloc">
      <h3 class="bloc__titre">
        Motif du recrutement
      </h3>
      <FieldRow :cols="2">
        <ChampSimple
          label="Motif de recrutement"
          obligatoire
        >
          <CspSelect
            v-model="motif"
            label="Motif de recrutement"
            :options="opts(MOTIFS_RECRUTEMENT, 'Choisir')"
          />
        </ChampSimple>
      </FieldRow>
      <FieldRow
        v-if="avecAgent"
        :cols="2"
      >
        <ChampSimple
          label="Agent remplacé ou renouvelé"
          hint="Donnée personnelle, jamais publiée"
        >
          <CspInput
            v-model="o.agentRemplace"
            label="Agent remplacé ou renouvelé"
            placeholder="Prénom et nom"
          />
        </ChampSimple>
        <ChampSimple label="Motif de départ">
          <CspSelect
            v-model="depart"
            label="Motif de départ"
            :options="opts(MOTIFS_DEPART, 'Non renseigné')"
          />
        </ChampSimple>
      </FieldRow>
    </section>

    <section class="bloc bloc--valideurs">
      <h3 class="bloc__titre">
        Références du poste
      </h3>
      <p class="bloc__aide">
        <CspIcon
          name="ri:information-line"
          :size="16"
        />
        {{ valideur ? 'À remplir par vous, valideur, avant d\'autoriser le recrutement.' : 'Remplies par les valideurs pendant l\'autorisation.' }}
      </p>
      <template v-if="valideur">
        <FieldRow :cols="2">
          <ChampSimple label="Code poste">
            <CspInput
              v-model="o.codePoste"
              label="Code poste"
            />
          </ChampSimple>
          <ChampSimple
            label="Groupe RIFSEEP"
            info="L'organisme peut le reprendre dans la rémunération de l'annonce."
          >
            <CspSelect
              v-model="rifseep"
              label="Groupe RIFSEEP"
              :options="opts(RIFSEEP, 'Non renseigné')"
            />
          </ChampSimple>
        </FieldRow>
        <FieldRow :cols="1">
          <ChampSimple
            label="Cycle de travail"
            info="S'il crée des sujétions (nuit, week-end, astreintes), elles doivent aussi figurer dans les conditions particulières de l'annonce."
          >
            <CspInput
              v-model="o.cycleTravail"
              label="Cycle de travail"
            />
          </ChampSimple>
        </FieldRow>
      </template>
      <dl
        v-else
        class="lecture"
      >
        <div
          v-for="c in champsValideurs"
          :key="c.label"
          class="lecture__ligne"
        >
          <dt>{{ c.label }}</dt>
          <dd :class="{ vide: !c.valeur }">
            {{ c.valeur || 'Pas encore renseigné' }}
          </dd>
        </div>
      </dl>
    </section>
  </div>
</template>

<style scoped lang="scss">
.interne {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-8);
  max-width: 60rem;
}

.bloc {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-5);
}

.bloc--valideurs {
  padding-top: var(--csp-space-6);
  border-top: 1px solid var(--border-default-grey);
}

.bloc__titre {
  margin: 0;
  font-size: 1.125rem;
}

.bloc__aide {
  display: flex;
  align-items: center;
  gap: var(--csp-space-1);
  margin: calc(-1 * var(--csp-space-3)) 0 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.lecture {
  display: grid;
  gap: var(--csp-space-2);
  margin: 0;
}

.lecture__ligne {
  display: grid;
  grid-template-columns: 12rem minmax(0, 1fr);
  gap: var(--csp-space-4);
  font-size: var(--csp-font-size-sm);

  dt {
    color: var(--text-mention-grey);
  }

  dd {
    margin: 0;
  }

  .vide {
    font-style: italic;
    color: var(--text-mention-grey);
  }
}
</style>
