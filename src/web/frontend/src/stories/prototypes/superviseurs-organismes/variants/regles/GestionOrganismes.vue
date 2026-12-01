<script setup lang="ts">
import type { Organisme } from '../../data/organismes'
import type { CspColumnDef } from '@/components/base/CspDataTable/table'
import { computed, ref } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import ElapsedDaysCell from '@/components/base/CspDataTable/cells/ElapsedDaysCell.vue'
import CspDataTable from '@/components/base/CspDataTable/CspDataTable.vue'
import CspSearchBar from '@/components/base/CspSearchBar/CspSearchBar.vue'
import CspTableToolbar from '@/components/base/CspTableToolbar/CspTableToolbar.vue'
import CspPageContainer from '@/components/layout/CspPageContainer/CspPageContainer.vue'
import CspPageHeader from '@/components/layout/CspPageHeader/CspPageHeader.vue'
import { useTextSearch } from '@/composables/data/useTextSearch'
import { ORGANISMES } from '../../data/organismes'
import { OrganismeActionsCell, OrganismeNomCell } from '../../shared/OrganismeCells'
import SuperviseursCell from '../../shared/SuperviseursCell.vue'

// « Gestion des organismes », repris à l'identique de l'application (GestionOrganismesView + OrganismesSection +
// ORGANISMES_LIST_COLUMNS). Seule la colonne « Superviseurs » change (règles d'Alice, 01/12/2026), élargie de 11 à
// 15rem pour que les courriels ne soient plus coupés.
const COLONNES: CspColumnDef<Organisme>[] = [
  { id: 'nom', header: 'Nom organisme', accessor: row => row.nom, cellComponent: OrganismeNomCell },
  { id: 'siret', header: 'SIRET', width: '9.5rem', accessor: row => row.siret },
  { id: 'superviseurs', header: 'Superviseurs', width: '15rem', accessor: row => row.superviseurs.length, cellComponent: SuperviseursCell },
  { id: 'gestion_ats', header: 'Recrutements sur l\'outil', width: '8.5rem', wrapHeader: true, accessor: row => row.gestionAts ? 'Oui' : 'Non' },
  { id: 'date_derniere_activite', header: 'Dernière activité', width: '9.5rem', wrapHeader: true, accessor: row => row.derniereActivite, cellComponent: ElapsedDaysCell },
  { id: 'nombre_agents', header: 'Nombre d\'agents', align: 'end', width: '7rem', wrapHeader: true, accessor: row => row.nombreAgents },
  { id: 'nombre_offres_publiees', header: 'Nombre de recrutements', align: 'end', width: '8.5rem', wrapHeader: true, accessor: row => row.nombreRecrutements },
  { id: 'actions', header: '', align: 'end', width: '3.5rem', cellComponent: OrganismeActionsCell },
]

const organismes = ref(ORGANISMES)
const { search, filtered } = useTextSearch(organismes, o => [o.nom, o.siret])
const page = ref(1)
const compte = computed(() => `${filtered.value.length} organisme${filtered.value.length > 1 ? 's' : ''}`)
</script>

<template>
  <div class="gestion">
    <CspPageHeader
      :breadcrumb="[{ label: 'Gestion des organismes' }]"
      title="Gestion des organismes"
      subtitle="Les organismes permettent d'organiser les recrutements. Chaque organisme dispose de ses propres utilisateurs, recrutements et paramètres."
    />
    <CspPageContainer width="large">
      <section>
        <CspTableToolbar
          :count="compte"
          :bordered="false"
        >
          <CspSearchBar
            v-model="search"
            mode="live"
            label="Rechercher un organisme, un siret"
            hide-label
            placeholder="Rechercher un organisme, un siret"
          />
          <CspButton
            label="Ajouter un organisme"
            icon="ri:add-line"
            is-icon-left
          />
        </CspTableToolbar>
        <CspDataTable
          v-model:page="page"
          :rows="filtered"
          :columns="COLONNES"
          :row-key="row => row.uuid"
          caption="Organismes"
          empty-label="Aucun organisme"
          :page-size="20"
        />
      </section>
    </CspPageContainer>
  </div>
</template>

<style scoped lang="scss">
.gestion {
  min-height: 100vh;
  background: var(--background-default-grey);
}

// Comme OrganismeNomCell de l'application.
.gestion :deep(.organisme-nom-cell) {
  font-weight: 600;
  color: var(--text-title-grey);
}
</style>
