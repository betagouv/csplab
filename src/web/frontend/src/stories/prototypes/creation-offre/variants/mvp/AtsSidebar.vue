<script setup lang="ts">
import type { ValidatorEntry } from './nav'
import { computed, inject, ref } from 'vue'
import CspSidebar from '@/components/layout/CspSidebar/CspSidebar.vue'
import CspSidebarGroup from '@/components/layout/CspSidebar/CspSidebarGroup.vue'
import CspSidebarItem from '@/components/layout/CspSidebar/CspSidebarItem.vue'
import CspSidebarLogo from '@/components/layout/CspSidebar/CspSidebarLogo.vue'
import CspSidebarUser from '@/components/layout/CspSidebar/CspSidebarUser.vue'
import { VALIDATOR_ENTRY, WITH_AUTHORIZATION } from './nav'
import { aValiderParMoi, compte, db, estValideurOrganisme } from './store'

// Navigation principale du MVP : offres d'emploi, autorisations (option barre latérale), recrutements, paramètres.
defineProps<{ actif: 'accueil' | 'fiches' | 'offres' | 'autorisations' | 'recrutements' | 'parametres' }>()

const withAuthorization = inject(WITH_AUTHORIZATION, ref(true))
const validatorEntry = inject(VALIDATOR_ENTRY, ref<ValidatorEntry>('tab'))
const showAutorisations = computed(() => withAuthorization.value && validatorEntry.value === 'sidebar' && estValideurOrganisme())
const nbAutorisations = computed(() => db.offres.filter(o => aValiderParMoi(o)).length)
</script>

<template>
  <aside class="ats-sidebar">
    <CspSidebar>
      <template #logo>
        <CspSidebarLogo />
      </template>
      <CspSidebarGroup>
        <CspSidebarItem
          icon="ri:megaphone-line"
          label="Offres d'emploi"
          :to="{ path: '/offres' }"
          :is-active="actif === 'offres'"
        />
        <CspSidebarItem
          v-if="showAutorisations"
          icon="ri:shield-check-line"
          :label="nbAutorisations ? `Autorisations (${nbAutorisations})` : 'Autorisations'"
          :to="{ path: '/autorisations' }"
          :is-active="actif === 'autorisations'"
        />
        <CspSidebarItem
          icon="ri:briefcase-line"
          label="Recrutements"
          :to="{ path: '/recrutements' }"
          :is-active="actif === 'recrutements'"
        />
      </CspSidebarGroup>
      <CspSidebarGroup>
        <CspSidebarItem
          icon="ri:settings-3-line"
          label="Paramètres de l'organisme"
          :to="{ path: '/parametres' }"
          :is-active="actif === 'parametres'"
        />
      </CspSidebarGroup>
      <template #footer>
        <CspSidebarUser :name="compte.nom" />
      </template>
    </CspSidebar>
  </aside>
</template>

<style scoped lang="scss">
.ats-sidebar {
  flex-shrink: 0;
  height: 100vh;
  background: var(--background-alt-grey);
  border-right: 1px solid var(--border-default-grey);
}
</style>
