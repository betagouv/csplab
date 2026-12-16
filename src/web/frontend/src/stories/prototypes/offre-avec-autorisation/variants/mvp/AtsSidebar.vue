<script setup lang="ts">
import CspSidebar from '@/components/layout/CspSidebar/CspSidebar.vue'
import CspSidebarGroup from '@/components/layout/CspSidebar/CspSidebarGroup.vue'
import CspSidebarItem from '@/components/layout/CspSidebar/CspSidebarItem.vue'
import CspSidebarLogo from '@/components/layout/CspSidebar/CspSidebarLogo.vue'
import CspSidebarUser from '@/components/layout/CspSidebar/CspSidebarUser.vue'
import { compte } from './store'

// Navigation principale du MVP : offres d'emploi, recrutements, paramètres de l'organisme. La racine suit la route.
defineProps<{ actif: 'accueil' | 'fiches' | 'offres' | 'recrutements' | 'parametres' }>()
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
