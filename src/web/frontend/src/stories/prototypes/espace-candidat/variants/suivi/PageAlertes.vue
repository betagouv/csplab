<script setup lang="ts">
import CspEmptyState from '@/components/base/CspEmptyState/CspEmptyState.vue'

// Alertes sauvegardées, ouvertes depuis le menu du bas (Alice, 30/12/2026). Écran à concevoir :
// la création et la modification d'alertes sont un sujet à part (retour de Marion, D12).
</script>

<template>
  <div class="alertes">
    <h1 class="alertes__titre">
      Alertes sauvegardées
    </h1>
    <CspEmptyState
      icon="ri:notification-3-line"
      title="Aucune alerte pour le moment"
      description="Écran à concevoir : création et modification des alertes emploi."
    />
  </div>
</template>

<style scoped lang="scss">
.alertes {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-6);
}

.alertes__titre {
  margin: 0;
  font-size: var(--csp-font-size-2xl);
  font-weight: var(--csp-font-weight-bold);
  line-height: 2.25rem;
  color: var(--text-title-grey);
}
</style>
