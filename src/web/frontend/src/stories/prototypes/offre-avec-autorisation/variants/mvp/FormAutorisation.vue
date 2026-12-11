<script setup lang="ts">
import type { Offre } from './store'
import { computed } from 'vue'
import CspInput from '@/components/base/CspInput/CspInput.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'
import FieldRow from '../../shared/FieldRow.vue'
import ChampSimple from './ChampSimple.vue'
import { estValideur, MOTIFS_DEPART, MOTIFS_RECRUTEMENT } from './store'

// Informations internes de l'autorisation (doc PO « Création manuelle des offres », section 4) : six champs repris de
// la DAR, jamais publiés. Le demandeur en remplit trois avant la demande (le motif fait partie du socle) ; les valideurs
// remplissent les trois autres pendant l'autorisation. Variante 1 : seulement les références, à la fin du cadre du
// recrutement. Variante 2 : fin de la première étape « Le recrutement à autoriser ».
const props = defineProps<{ offre: Offre, seulementReferences?: boolean }>()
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
</script>

<template>
  <div class="interne">
    <!-- Variante 2 seulement : en variante 1, ces champs sont à côté du statut du poste (FormAnnonce). -->
    <section
      v-if="!seulementReferences"
      class="bloc"
    >
      <FieldRow :cols="2">
        <ChampSimple
          label="Motif de recrutement"
          obligatoire
          hint="Non visible des candidats"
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
          hint="Donnée personnelle, non visible des candidats"
        >
          <CspInput
            v-model="o.agentRemplace"
            label="Agent remplacé ou renouvelé"
            placeholder="Prénom et nom"
          />
        </ChampSimple>
        <ChampSimple
          label="Motif de départ"
          hint="Non visible des candidats"
        >
          <CspSelect
            v-model="depart"
            label="Motif de départ"
            :options="opts(MOTIFS_DEPART, 'Non renseigné')"
          />
        </ChampSimple>
      </FieldRow>
    </section>

    <!-- Références du poste (Alice, 11/12/2026) : un intertitre, puis de vrais champs au cadre commun (libellé, aide
         grise dessous), grisés tant que ce n'est pas au valideur de les remplir. Largeur selon la réponse : code poste
         au tiers, listes et cycle à la moitié. -->
    <section
      class="bloc"
      :class="{ 'bloc--valideurs': !seulementReferences }"
      aria-labelledby="references-poste"
    >
      <div>
        <h3
          id="references-poste"
          class="bloc__titre"
        >
          Références du poste
        </h3>
        <p class="bloc__aide">
          {{ valideur ? 'À remplir par vous avant d\'autoriser le recrutement.' : 'Remplies par les valideurs pendant l\'autorisation.' }}
          Non visibles des candidats.
        </p>
      </div>
      <FieldRow :cols="3">
        <ChampSimple label="Code poste">
          <CspInput
            v-model="o.codePoste"
            label="Code poste"
            :disabled="!valideur"
            :placeholder="valideur ? undefined : 'Rempli par les valideurs'"
          />
        </ChampSimple>
      </FieldRow>
      <FieldRow :cols="2">
        <ChampSimple
          label="Groupe RIFSEEP"
          :info="valideur ? 'L\'organisme peut le reprendre dans la rémunération de l\'annonce.' : undefined"
        >
          <CspSelect
            v-model="rifseep"
            label="Groupe RIFSEEP"
            :disabled="!valideur"
            :options="opts(RIFSEEP, valideur ? 'Non renseigné' : 'Rempli par les valideurs')"
          />
        </ChampSimple>
        <ChampSimple
          label="Cycle de travail"
          :info="valideur ? 'S\'il crée des sujétions (nuit, week-end, astreintes), elles doivent aussi figurer dans les conditions particulières de l\'annonce.' : undefined"
        >
          <CspInput
            v-model="o.cycleTravail"
            label="Cycle de travail"
            :disabled="!valideur"
            :placeholder="valideur ? undefined : 'Rempli par les valideurs'"
          />
        </ChampSimple>
      </FieldRow>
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
  margin: var(--csp-space-1) 0 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}
</style>
