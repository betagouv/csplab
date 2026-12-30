<script setup lang="ts">
import type { CarteAFaire } from './AFaire.vue'
import type { ValidatorEntry } from './nav'
import type { Offre } from './store'
import type { CategorieOffre } from './suivi'
import type { CspColumnDef } from '@/components/base/CspDataTable/table'
import type { CspTabItem } from '@/components/base/CspTabs/CspTabs.vue'
import { computed, inject, ref } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDataTable from '@/components/base/CspDataTable/CspDataTable.vue'
import CspFiltersDrawer from '@/components/base/CspFiltersDrawer/CspFiltersDrawer.vue'
import CspSearchBar from '@/components/base/CspSearchBar/CspSearchBar.vue'
import CspSegmentedControl from '@/components/base/CspSegmentedControl/CspSegmentedControl.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'
import CspTableToolbar from '@/components/base/CspTableToolbar/CspTableToolbar.vue'
import CspTag from '@/components/base/CspTag/CspTag.vue'
import { useTextSearch } from '@/composables/data/useTextSearch'
import { useDraft } from '@/composables/storage/useDraft'
import { useDisclosure } from '@/composables/ui/useDisclosure'
import AFaire from './AFaire.vue'
import { champsObligatoires } from './aide'
import ActionsOffreCell from './cellules/ActionsOffreCell.vue'
import ActiviteOffreCell from './cellules/ActiviteOffreCell.vue'
import AutresAutorisationsCell from './cellules/AutresAutorisationsCell.vue'
import CandidaturesCell from './cellules/CandidaturesCell.vue'
import CompletionCell from './cellules/CompletionCell.vue'
import DecisionValideurCell from './cellules/DecisionValideurCell.vue'
import DemandeCell from './cellules/DemandeCell.vue'
import DepublicationCell from './cellules/DepublicationCell.vue'
import EtatPreparationCell from './cellules/EtatPreparationCell.vue'
import IntituleCell from './cellules/IntituleCell.vue'
import MiseEnLigneCell from './cellules/MiseEnLigneCell.vue'
import ResponsablesCell from './cellules/ResponsablesCell.vue'
import StatutLigneCell from './cellules/StatutLigneCell.vue'
import { useNav, VALIDATOR_ENTRY } from './nav'
import PageAts from './PageAts.vue'
import { candidatures } from './recrutement'
import { aujourdhui, aValiderParMoi, compte, dateTri, db, decisionValideur, joursRestants, peutCreer, plusJours } from './store'
import { actionOffre, categorieOffre, dateHorsLigne, derniereActivite, etatPreparation, horsAts, PHASES, responsable, responsables } from './suivi'

// « Mes offres d'emploi » (sans autorisation) : onglets par statut, recherche, filtres, colonnes selon l'onglet (Alice, 25/11/2026).
const props = defineProps<{ filtre?: string }>()
const { aller } = useNav()

const offres = computed(() => db.offres)
const { search, filtered: trouvees } = useTextSearch(offres, o => [o.titre, o.id])

// Onglets par statut (voir plus bas).
// Plus d'onglet « Toutes » pour le MVP (Alice, 30/11/2026).
type Onglet = CategorieOffre | 'a_autoriser'
const validatorEntry = inject(VALIDATOR_ENTRY, ref<ValidatorEntry>('tab'))
// Onglet « À autoriser », avec ou sans le sélecteur « À traiter / Traitées » (piste de Marion, 30/12/2026).
const enOnglet = computed(() => validatorEntry.value === 'tab' || validatorEntry.value === 'tab_suivi')
const ongletDe = (o: Offre): Onglet => (enOnglet.value && db.organisme.validationActive && aValiderParMoi(o) ? 'a_autoriser' : categorieOffre(o))
const valideur = computed(() => db.organisme.validationActive && db.organisme.groupes.some(g => g.valideurs.includes(compte.nom)))
const DEPUIS_ACCUEIL: Record<string, CategorieOffre> = { brouillon: 'brouillon', en_ligne: 'en_ligne', depubliee: 'hors_ligne', en_pause: 'hors_ligne', archivee: 'archivee' }
const onglet = ref<Onglet>((props.filtre && DEPUIS_ACCUEIL[props.filtre]) || (valideur.value && !peutCreer() ? (enOnglet.value ? 'a_autoriser' : 'brouillon') : 'en_ligne'))

// --- Filtres (retour PO, L3), dans un tiroir et appliqués au clic, comme sur les autres listes ---
// Adaptés aux colonnes de chaque onglet (retour PO, 27/11/2026) : partout Date de publication, Fin de publication,
// Responsable et Lieu ; Statut là où la colonne existe. Pas de dates dans « En préparation » : rien n'est encore publié.
const TOUS = 'tous'
type CleFiltre = 'statut' | 'publication' | 'fin' | 'responsable' | 'lieu'
const filtres = useDraft<Record<CleFiltre, string>>(() => ({ statut: TOUS, publication: TOUS, fin: TOUS, responsable: TOUS, lieu: TOUS }))
const peutPublier = computed(() => Boolean(db.organisme.agents.find(a => a.nom === compte.nom)?.publier))
const tiroir = useDisclosure()
function ouvrirFiltres() {
  filtres.syncDraft()
  tiroir.open()
}
function appliquer() {
  filtres.apply()
  tiroir.close()
}
function options(tous: string, valeurs: string[]) {
  return [{ value: TOUS, label: tous }, ...[...new Set(valeurs.filter(Boolean))].sort().map(v => ({ value: v, label: v }))]
}
const OPTIONS_RESPONSABLE = computed(() => options('Tous les responsables', offres.value.flatMap(responsables)))
const OPTIONS_LIEU = computed(() => options('Tous les lieux', offres.value.flatMap(o => o.lieu.split(',').map(l => l.trim()))))
// Filtre « Statut » : les statuts, avec les deux sous-statuts d'une offre en préparation.
// Avec autorisation (Alice, 11/12/2026) : les états de la demande d'autorisation s'ajoutent aux sous-statuts.
const STATUTS_PREPARATION = computed(() => (db.organisme.validationActive
  ? [...(validatorEntry.value === 'filter' && valideur.value ? ['À autoriser par moi'] : []), 'Brouillon', 'Correction demandée', 'En attente d\'autorisation', 'Autorisée', 'Prête à publier', 'Refusée']
  : ['Brouillon', 'Prête à publier']))
const OPTIONS_STATUT = computed(() => [{ value: TOUS, label: 'Tous les statuts' }, ...STATUTS_PREPARATION.value.map(v => ({ value: v, label: v }))])
function correspondStatut(o: Offre, filtre: string): boolean {
  if (filtre === 'À autoriser par moi') {
    return aValiderParMoi(o)
  }
  const c = categorieOffre(o)
  return (c === 'brouillon' ? etatPreparation(o) : c) === filtre
}
// Filtre « Date de publication » : publiée depuis moins de 7 ou 30 jours, ou depuis plus longtemps.
const OPTIONS_PUBLICATION = [
  { value: TOUS, label: 'Toutes les dates' },
  { value: '7', label: 'Depuis moins de 7 jours' },
  { value: '30', label: 'Depuis moins de 30 jours' },
  { value: 'plus', label: 'Depuis plus de 30 jours' },
]
function publicationFiltre(o: Offre, v: string): boolean {
  if (o.etat === 'brouillon' || !o.dateDebut) {
    return false
  }
  return v === 'plus' ? o.dateDebut < plusJours(aujourdhui(), -30) : o.dateDebut >= plusJours(aujourdhui(), -Number(v))
}
// Filtre « Fin de publication » : fin dans moins de 7 ou 30 jours, ou déjà passée.
const OPTIONS_FIN = [
  { value: TOUS, label: 'Toutes les dates' },
  { value: '7', label: 'Dans moins de 7 jours' },
  { value: '30', label: 'Dans moins de 30 jours' },
  { value: 'passee', label: 'Date passée' },
]
function finFiltre(o: Offre, v: string): boolean {
  if (o.etat === 'brouillon' || !o.dateFin) {
    return false
  }
  return v === 'passee' ? o.dateFin < aujourdhui() : o.dateFin >= aujourdhui() && joursRestants(o.dateFin) <= Number(v)
}
// Filtres proposés dans l'onglet affiché ; ceux d'un autre onglet ne s'appliquent pas.
const FILTRES_ONGLET = computed<CleFiltre[]>(() => [
  ...(onglet.value === 'brouillon' ? ['statut' as const] : []),
  ...(!['brouillon', 'a_autoriser'].includes(onglet.value) ? ['publication' as const, 'fin' as const] : []),
  'responsable',
  'lieu',
])
const actif = (cle: CleFiltre) => FILTRES_ONGLET.value.includes(cle) && filtres.applied[cle] !== TOUS
const nbFiltres = computed(() => FILTRES_ONGLET.value.filter(actif).length)
// Filtres appliqués, annoncés au-dessus du tableau (« Vue filtrée »), chacun supprimable.
const LIBELLES_FILTRES: Record<CleFiltre, string> = { statut: 'Statut', publication: 'Date de publication', fin: 'Fin de publication', responsable: 'Responsable', lieu: 'Lieu' }
const OPTIONS_PAR_CLE = computed<Partial<Record<CleFiltre, { value: string, label: string }[]>>>(() => ({ statut: OPTIONS_STATUT.value, publication: OPTIONS_PUBLICATION, fin: OPTIONS_FIN }))
const filtresActifs = computed(() => FILTRES_ONGLET.value.filter(actif).map((cle) => {
  const v = filtres.applied[cle]
  return { cle, label: `${LIBELLES_FILTRES[cle]} : ${OPTIONS_PAR_CLE.value[cle]?.find(x => x.value === v)?.label ?? v}` }
}))
function retirerFiltre(cle: CleFiltre) {
  filtres.syncDraft()
  filtres.draft[cle] = TOUS
  filtres.apply()
}
function reinitialiser() {
  filtres.syncDraft()
  for (const cle of FILTRES_ONGLET.value) {
    filtres.draft[cle] = TOUS
  }
  filtres.apply()
}
const filtrees = computed(() => trouvees.value.filter((o) => {
  const f = filtres.applied
  return (!actif('responsable') || responsables(o).includes(f.responsable))
    && (!actif('lieu') || o.lieu.split(',').map(l => l.trim()).includes(f.lieu))
    && (!actif('statut') || correspondStatut(o, f.statut))
    && (!actif('publication') || publicationFiltre(o, f.publication))
    && (!actif('fin') || finFiltre(o, f.fin))
}))

// --- Onglets par statut : En préparation, En ligne, Hors ligne, Archivée ---
// Les compteurs des onglets restent les totaux, même quand la vue est filtrée (Alice).
const parPhase = computed(() => {
  const m = new Map<Onglet, number>()
  for (const o of offres.value) {
    m.set(ongletDe(o), (m.get(ongletDe(o)) ?? 0) + 1)
  }
  return m
})
const onglets = computed<CspTabItem<Onglet>[]>(() => [
  ...(valideur.value && enOnglet.value ? [{ value: 'a_autoriser' as const, label: `À autoriser (${parPhase.value.get('a_autoriser') ?? 0})` }] : []),
  ...PHASES.map(p => ({ value: p.id, label: `${p.label} (${parPhase.value.get(p.id) ?? 0})` })),
])

// Tri par défaut : en ligne, les fins les plus proches d'abord (L4) ; ailleurs, l'activité la plus récente d'abord.
function dateActivite(o: Offre) {
  return dateTri(derniereActivite(o))
}
// --- Encart « À faire » (prolonger, publier) : un clic applique un filtre et ouvre l'onglet concerné ---
const offresAFaire = computed(() => {
  const c: Record<CarteAFaire, Offre[]> = { autoriser: [], prolonger: [], publier: [] }
  for (const o of offres.value) {
    const a = actionOffre(o, peutPublier.value)
    if (a && (a.type === 'autoriser' || a.type === 'prolonger' || a.type === 'publier')) {
      c[a.type].push(o)
    }
  }
  return c
})
const ONGLET_ACTION: Record<CarteAFaire, Onglet> = { autoriser: 'a_autoriser', prolonger: 'en_ligne', publier: 'brouillon' }
function choisirAction(t: CarteAFaire) {
  if (t === 'autoriser' && validatorEntry.value === 'sidebar') {
    aller({ nom: 'autorisations' })
    return
  }
  filtres.syncDraft()
  filtres.draft.statut = t === 'publier'
    ? 'Prête à publier'
    : t === 'autoriser' && validatorEntry.value === 'filter'
      ? 'À autoriser par moi'
      : TOUS
  filtres.draft.fin = t === 'prolonger' ? '7' : TOUS
  filtres.draft.publication = TOUS
  filtres.apply()
  onglet.value = t === 'autoriser' && validatorEntry.value === 'filter' ? 'brouillon' : ONGLET_ACTION[t]
}
const nbAAutoriserParMoi = computed(() => offres.value.filter(o => aValiderParMoi(o)).length)
function basculerFiltreAutoriser() {
  filtres.syncDraft()
  filtres.draft.statut = filtres.applied.statut === 'À autoriser par moi' ? TOUS : 'À autoriser par moi'
  filtres.apply()
}

// Demandes auxquelles le valideur a déjà répondu, la plus récente d'abord (comme la page « Autorisations »).
// L'offre reste aussi dans son onglet habituel (En préparation, En ligne…).
type Suivi = 'a_traiter' | 'traitees'
const suivi = ref<Suivi>('a_traiter')
const avecSuivi = computed(() => validatorEntry.value === 'tab_suivi' && onglet.value === 'a_autoriser')
const traitees = computed(() => filtrees.value
  .filter(o => !aValiderParMoi(o) && Boolean(decisionValideur(o)))
  .sort((a, b) => dateTri(decisionValideur(b)?.le ?? '').localeCompare(dateTri(decisionValideur(a)?.le ?? ''))))
const optionsSuivi = computed(() => [
  { value: 'a_traiter' as const, label: `À traiter (${parPhase.value.get('a_autoriser') ?? 0})` },
  { value: 'traitees' as const, label: `Traitées (${traitees.value.length})` },
])

const lignes = computed(() => {
  if (avecSuivi.value && suivi.value === 'traitees') {
    return traitees.value
  }
  const l = filtrees.value.filter(o => ongletDe(o) === onglet.value)
  if (onglet.value === 'a_autoriser') {
    return [...l].sort((a, b) => dateTri(a.validationDemandeeLe ?? '').localeCompare(dateTri(b.validationDemandeeLe ?? '')))
  }
  if (onglet.value === 'en_ligne') {
    return [...l].sort((a, b) => a.dateFin.localeCompare(b.dateFin))
  }
  return [...l].sort((a, b) => dateActivite(b).localeCompare(dateActivite(a)))
})

const COLONNES = computed<CspColumnDef<Offre>[]>(() => {
  if (avecSuivi.value && suivi.value === 'traitees') {
    return [
      { id: 'intitule', header: 'Offre d\'emploi', accessor: o => o.titre, cellComponent: IntituleCell },
      { id: 'reference', header: 'Référence', sortable: true, accessor: o => o.id.replace(/-/g, '\u2011'), width: '8.5rem' },
      { id: 'decision', header: 'Votre décision', sortable: true, accessor: o => dateTri(decisionValideur(o)?.le ?? ''), cellComponent: DecisionValideurCell, width: '13rem' },
      { id: 'autres', header: 'Autres autorisations', accessor: o => o.id, cellComponent: AutresAutorisationsCell, width: '11rem' },
      { id: 'actions', header: 'Actions', align: 'end', width: '10rem', cellComponent: ActionsOffreCell },
    ]
  }
  if (onglet.value === 'a_autoriser') {
    return [
      { id: 'intitule', header: 'Offre d\'emploi', accessor: o => o.titre, cellComponent: IntituleCell },
      { id: 'reference', header: 'Référence', sortable: true, accessor: o => o.id.replace(/-/g, '\u2011'), width: '8.5rem' },
      { id: 'demande', header: 'Demande envoyée', sortable: true, accessor: o => dateTri(o.validationDemandeeLe ?? ''), cellComponent: DemandeCell, width: '13rem' },
      { id: 'autres', header: 'Autres autorisations', accessor: o => o.id, cellComponent: AutresAutorisationsCell, width: '11rem' },
      { id: 'actions', header: 'Actions', align: 'end', width: '10rem', cellComponent: ActionsOffreCell },
    ]
  }
  const avecFin = ['en_ligne', 'hors_ligne'].includes(onglet.value)
  const avecCandidatures = onglet.value !== 'brouillon'
  return [
    { id: 'intitule', header: 'Offre d\'emploi', accessor: o => o.titre, cellComponent: IntituleCell },
    // Référence dans sa propre colonne, sans coupure sur les tirets (retours tests, 09/12/2026).
    { id: 'reference', header: 'Référence', sortable: true, accessor: o => o.id.replace(/-/g, '\u2011'), width: '8.5rem' },
    // Champs obligatoires remplis, dans « En préparation » (retour PO, 26/11/2026).
    ...(onglet.value === 'brouillon' ? [{ id: 'completion', header: 'Champs obligatoires remplis', wrapHeader: true, sortable: true, accessor: (o: Offre) => champsObligatoires(o).filter(c => c.ok).length / Math.max(1, champsObligatoires(o).length), cellComponent: CompletionCell, width: '8.5rem' }] : []),
    // En ligne : date de publication, à la place du statut « créée manuellement / téléversée » (retour PO, 01/12/2026).
    // Hors ligne : en pause ou publication terminée, et depuis quand (Alice, 30/11 et 03/12/2026).
    ...(onglet.value === 'en_ligne' ? [{ id: 'publication', header: 'Date de publication', wrapHeader: true, sortable: true, accessor: (o: Offre) => o.dateDebut, cellComponent: MiseEnLigneCell, width: '8rem' }] : []),
    ...(onglet.value === 'hors_ligne' ? [{ id: 'statut', header: 'Statut', sortable: true, accessor: (o: Offre) => dateTri(dateHorsLigne(o)), cellComponent: StatutLigneCell, width: '13rem' }] : []),
    ...(onglet.value === 'brouillon' ? [{ id: 'statut', header: 'Statut', sortable: true, accessor: (o: Offre) => etatPreparation(o), cellComponent: EtatPreparationCell, width: '8rem' }] : []),
    { id: 'responsable', header: 'Responsable', accessor: o => responsable(o), cellComponent: ResponsablesCell, width: '15rem' },
    { id: 'activite', header: 'Dernière activité', wrapHeader: true, sortable: true, accessor: (o: Offre) => dateActivite(o), cellComponent: ActiviteOffreCell, width: '11rem' },
    ...(avecFin ? [{ id: 'fin', header: 'Fin de publication', wrapHeader: true, sortable: true, accessor: (o: Offre) => (o.etat === 'publiee' || o.etat === 'retiree' ? o.dateFin : ''), cellComponent: DepublicationCell, width: '8rem' }] : []),
    ...(avecCandidatures ? [{ id: 'candidatures', header: 'Candidatures', wrapHeader: true, sortable: true, accessor: (o: Offre) => (o.etat === 'brouillon' ? -2 : horsAts(o) ? -1 : candidatures(o).total), cellComponent: CandidaturesCell, width: '9rem' }] : []),
    // Le bouton d'action et le menu « … » côte à côte, sous l'en-tête « Actions » (Alice, 30/11/2026).
    { id: 'actions', header: 'Actions', align: 'end', width: '13rem', cellComponent: ActionsOffreCell },
  ]
})

const nombre = computed(() => {
  const n = lignes.value.length
  return `${n} ${onglet.value === 'a_autoriser' ? 'demande' : 'offre'}${n > 1 ? 's' : ''}`
})
const page = ref(1)
</script>

<template>
  <PageAts
    v-model:onglet="onglet"
    actif="offres"
    titre="Mes offres d'emploi"
    sous-titre="Créez et gérez vos offres d'emploi, de leur préparation à leur publication."
    :fil="[{ label: 'Mes offres d\'emploi' }]"
    :onglets="onglets"
  >
    <template #avant-onglets>
      <AFaire
        :offres="offresAFaire"
        @choisir="choisirAction"
      />
    </template>
    <template #actions>
      <CspButton
        v-if="peutCreer()"
        label="Créer une offre"
        icon="ri:add-line"
        is-icon-left
        @click="aller({ nom: 'creation' })"
      />
    </template>

    <div>
      <CspTableToolbar
        :bordered="false"
        :count="nombre"
      >
        <template #start>
          <CspSegmentedControl
            v-if="avecSuivi"
            v-model="suivi"
            :options="optionsSuivi"
            legend="Demandes d'autorisation à afficher"
            hide-legend
            size="sm"
          />
        </template>
        <CspSearchBar
          v-model="search"
          mode="live"
          label="Rechercher une offre"
          hide-label
          placeholder="Nom d'une offre ou référence"
          class="recherche"
        />
        <CspButton
          v-if="validatorEntry === 'filter' && valideur && onglet === 'brouillon' && nbAAutoriserParMoi"
          :label="`À autoriser par moi (${nbAAutoriserParMoi})`"
          :variant="filtres.applied.statut === 'À autoriser par moi' ? 'primary' : 'secondary'"
          icon="ri:shield-check-line"
          is-icon-left
          @click="basculerFiltreAutoriser"
        />
        <CspButton
          :label="nbFiltres ? `Filtres (${nbFiltres})` : 'Filtres'"
          variant="tertiary"
          icon="ri:filter-line"
          is-icon-left
          @click="ouvrirFiltres"
        />
      </CspTableToolbar>
      <div
        v-if="filtresActifs.length"
        class="vue-filtree"
        role="status"
      >
        <span class="vue-filtree__label">Vue filtrée :</span>
        <CspTag
          v-for="f in filtresActifs"
          :key="f.cle"
          variant="dismissible"
          size="sm"
          :label="f.label"
          :dismiss-label="`Retirer le filtre ${f.label}`"
          @dismiss="retirerFiltre(f.cle)"
        />
        <CspButton
          label="Supprimer les filtres"
          variant="tertiary-no-outline"
          size="sm"
          icon="ri:close-circle-line"
          is-icon-left
          @click="reinitialiser"
        />
      </div>
      <CspDataTable
        :key="`${onglet}-${suivi}`"
        v-model:page="page"
        :rows="lignes"
        :columns="COLONNES"
        :row-key="o => o.id"
        activation-mode="cell"
        caption="Mes offres d'emploi"
        :empty-label="search || nbFiltres ? 'Aucune offre ne correspond à votre recherche.' : avecSuivi && suivi === 'traitees' ? 'Aucune demande traitée.' : onglet === 'a_autoriser' ? 'Aucune demande à vérifier.' : 'Aucune offre.'"
        :page-size="10"
        @activate="id => aller({ nom: 'offre', id })"
      />
    </div>

    <CspFiltersDrawer
      v-model:open="tiroir.isOpen.value"
      :can-reset="filtres.canReset.value"
      @apply="appliquer"
      @reset="filtres.reset()"
    >
      <CspSelect
        v-if="FILTRES_ONGLET.includes('statut')"
        v-model="filtres.draft.statut"
        label="Statut"
        :options="OPTIONS_STATUT"
      />
      <template v-if="FILTRES_ONGLET.includes('publication')">
        <CspSelect
          v-model="filtres.draft.publication"
          label="Date de publication"
          :options="OPTIONS_PUBLICATION"
        />
        <CspSelect
          v-model="filtres.draft.fin"
          label="Fin de publication"
          :options="OPTIONS_FIN"
        />
      </template>
      <CspSelect
        v-model="filtres.draft.responsable"
        label="Responsable"
        :options="OPTIONS_RESPONSABLE"
      />
      <CspSelect
        v-model="filtres.draft.lieu"
        label="Lieu"
        :options="OPTIONS_LIEU"
      />
    </CspFiltersDrawer>
  </PageAts>
</template>

<style scoped lang="scss">
.vue-filtree {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-2);
  margin-bottom: var(--csp-space-3);
}

.vue-filtree__label {
  font-size: var(--csp-font-size-sm);
  font-weight: 700;
  color: var(--text-title-grey);
}

.recherche {
  min-width: 20rem;
}
</style>
