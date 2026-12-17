<script setup lang="ts">
import { PiniaColadaDevtools } from '@pinia/colada-devtools'
import { useHead } from '@unhead/vue'
import { computed } from 'vue'
import { RouterView } from 'vue-router'
import { logout } from '@/api/utilisateur'
import { navigationFor } from '@/app/navigation'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspErrorState from '@/components/base/CspErrorState/CspErrorState.vue'
import CspToaster from '@/components/base/CspToast/CspToaster.vue'
import ErrorBoundary from '@/components/ErrorBoundary.vue'
import CspAppShell from '@/components/layout/CspAppShell/CspAppShell.vue'
import OrganismeSwitcher from '@/features/organismes/components/OrganismeSwitcher.vue'
import { useCurrentUser } from '@/stores/currentUser'
import { useRouteOrganisme } from '@/stores/routeOrganisme'

const LOADING_TITLE = document.title

useHead({ titleTemplate: title => (title ? `${title} | CSPLab` : LOADING_TITLE) })

const { user, displayName, error: userError, refetch: refetchUser } = useCurrentUser()
const { organismeUuid, actionsPending, canBrowseOrganismes, canOnOrganisme } = useRouteOrganisme()

const navigation = computed(() => navigationFor({
  canListOrganismes: canBrowseOrganismes.value,
  organismeUuid: organismeUuid.value,
  organismeActionsPending: actionsPending.value,
  canAccessOrganismeSettings: canOnOrganisme('get_organisme'),
}))

const userLoadFailed = computed(() => !user.value && Boolean(userError.value))
</script>

<template>
  <div class="ats-app">
    <CspToaster>
      <main
        v-if="userLoadFailed"
        class="ats-app__error"
      >
        <CspErrorState title="Une erreur est survenue lors du chargement de votre compte.">
          <template #action>
            <CspButton
              label="Réessayer"
              variant="secondary"
              @click="refetchUser()"
            />
          </template>
        </CspErrorState>
      </main>
      <CspAppShell
        v-else-if="user"
        :navigation="navigation"
        :user-name="displayName"
        @logout="logout"
      >
        <template #context>
          <OrganismeSwitcher />
        </template>
        <ErrorBoundary>
          <RouterView />
        </ErrorBoundary>
      </CspAppShell>
    </CspToaster>
    <PiniaColadaDevtools />
  </div>
</template>

<style scoped lang="scss">
.ats-app__error {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100dvh;
}
</style>
