<script setup lang="ts">
import type { Offre } from './store'
import type { CspColumnDef } from '@/components/base/CspDataTable/table'
import type { CspTabItem } from '@/components/base/CspTabs/CspTabs.vue'
import { computed, ref } from 'vue'
import CspDataTable from '@/components/base/CspDataTable/CspDataTable.vue'
import CspSearchBar from '@/components/base/CspSearchBar/CspSearchBar.vue'
import CspTableToolbar from '@/components/base/CspTableToolbar/CspTableToolbar.vue'
import { useTextSearch } from '@/composables/data/useTextSearch'
import ActionsOffreCell from './cellules/ActionsOffreCell.vue'
import AutresAutorisationsCell from './cellules/AutresAutorisationsCell.vue'
import DecisionValideurCell from './cellules/DecisionValideurCell.vue'
import DemandeCell from './cellules/DemandeCell.vue'
import IntituleCell from './cellules/IntituleCell.vue'
import ReferencesPosteCell from './cellules/ReferencesPosteCell.vue'
import { useNav } from './nav'
import PageAts from './PageAts.vue'
import { aValiderParMoi, compte, dateTri, db, decisionValideur } from './store'

const props = withDefaults(defineProps<{ ongletInitial?: 'a_traiter' | 'traitees' }>(), { ongletInitial: 'a_traiter' })
const { aller } = useNav()

type OngletAutorisations = 'a_traiter' | 'traitees'
const onglet = ref<OngletAutorisations>(props.ongletInitial)

const groupesUtilisateur = computed(() => db.organisme.groupes.filter(g => g.valideurs.includes(compte.nom)).map(g => g.nom))
const sousTitre = computed(() => (groupesUtilisateur.value.length
  ? `Demandes d'autorisation de recrutement à examiner pour ${groupesUtilisateur.value.join(', ')}.`
  : 'Demandes d\'autorisation de recrutement à examiner avant publication.'))

const aTraiter = computed(() => db.offres
  .filter(o => aValiderParMoi(o))
  .sort((a, b) => dateTri(a.validationDemandeeLe ?? '').localeCompare(dateTri(b.validationDemandeeLe ?? ''))))

const traitees = computed(() => db.offres
  .filter(o => !aValiderParMoi(o) && Boolean(decisionValideur(o)))
  .sort((a, b) => dateTri(decisionValideur(b)?.le ?? '').localeCompare(dateTri(decisionValideur(a)?.le ?? ''))))

const source = computed(() => (onglet.value === 'a_traiter' ? aTraiter.value : traitees.value))
const { search, filtered: lignes } = useTextSearch(source, o => [o.titre, o.id, o.creePar ?? '', o.service ?? '', o.lieu])

const onglets = computed<CspTabItem<OngletAutorisations>[]>(() => [
  { value: 'a_traiter', label: `À traiter (${aTraiter.value.length})` },
  { value: 'traitees', label: `Traitées (${traitees.value.length})` },
])

const COLONNES = computed<CspColumnDef<Offre>[]>(() => {
  if (onglet.value === 'a_traiter') {
    return [
      { id: 'intitule', header: 'Offre d\'emploi', accessor: o => o.titre, cellComponent: IntituleCell },
      { id: 'reference', header: 'Référence', sortable: true, accessor: o => o.id.replace(/-/g, '\u2011'), width: '8.5rem' },
      { id: 'demande', header: 'Demande envoyée', sortable: true, accessor: o => dateTri(o.validationDemandeeLe ?? ''), cellComponent: DemandeCell, width: '13rem' },
      { id: 'autres', header: 'Autres autorisations', accessor: o => o.id, cellComponent: AutresAutorisationsCell, width: '12rem' },
      { id: 'references', header: 'Références poste', wrapHeader: true, sortable: true, accessor: o => [o.codePoste, o.groupeRifseep, o.cycleTravail].filter(Boolean).length, cellComponent: ReferencesPosteCell, width: '8rem' },
      { id: 'actions', header: 'Actions', align: 'end', width: '10rem', cellComponent: ActionsOffreCell },
    ]
  }
  return [
    { id: 'intitule', header: 'Offre d\'emploi', accessor: o => o.titre, cellComponent: IntituleCell },
    { id: 'reference', header: 'Référence', sortable: true, accessor: o => o.id.replace(/-/g, '\u2011'), width: '8.5rem' },
    { id: 'decision', header: 'Votre décision', sortable: true, accessor: o => dateTri(decisionValideur(o)?.le ?? ''), cellComponent: DecisionValideurCell, width: '13rem' },
    { id: 'autres', header: 'Autres autorisations', accessor: o => o.id, cellComponent: AutresAutorisationsCell, width: '12rem' },
    { id: 'actions', header: 'Actions', align: 'end', width: '10rem', cellComponent: ActionsOffreCell },
  ]
})

const nombre = computed(() => {
  const n = lignes.value.length
  return `${n} demande${n > 1 ? 's' : ''}`
})
const page = ref(1)
</script>

<template>
  <PageAts
    v-model:onglet="onglet"
    actif="autorisations"
    titre="Autorisations"
    :sous-titre="sousTitre"
    :fil="[{ label: 'Autorisations' }]"
    :onglets="onglets"
  >
    <div>
      <CspTableToolbar :bordered="false">
        <template #status>
          <p class="compte">
            {{ nombre }}
          </p>
        </template>
        <CspSearchBar
          v-model="search"
          mode="live"
          label="Rechercher une demande d'autorisation"
          hide-label
          placeholder="Intitulé, demandeur, référence"
          class="recherche"
        />
      </CspTableToolbar>
      <CspDataTable
        :key="onglet"
        v-model:page="page"
        :rows="lignes"
        :columns="COLONNES"
        :row-key="o => o.id"
        activation-mode="cell"
        caption="Demandes d'autorisation de recrutement"
        :empty-label="search ? 'Aucune demande ne correspond à votre recherche.' : onglet === 'a_traiter' ? 'Aucune demande d\'autorisation en attente de votre réponse.' : 'Aucune demande traitée.'"
        :page-size="10"
        @activate="id => aller({ nom: 'offre', id, section: 'autorisation' })"
      />
    </div>
  </PageAts>
</template>

<style scoped lang="scss">
.compte {
  margin: 0;
  font-size: var(--csp-font-size-base);
  font-variant-numeric: tabular-nums;
  color: var(--text-mention-grey);
}

.recherche {
  min-width: 20rem;
}
</style>
