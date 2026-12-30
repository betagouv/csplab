<script setup lang="ts">
import CspButton from '@/components/base/CspButton/CspButton.vue'

// En-tête commun aux pages de l'espace candidat (Alice, 30/12/2026 : « une vraie harmonie entre
// les pages ») : titre, introduction et, au besoin, une action à droite. Mêmes tailles partout
// (titre 28 px sur téléphone, 32 px sur ordinateur ; introduction 16 px puis 14 px) et un seul
// style d'action de page : bouton tertiaire, petite taille, sans picto (Alice, 30/12/2026).
// Sur téléphone, ordre titre, introduction, action (Alice, 30/12/2026) ; sur ordinateur,
// l'action reste à droite du titre.
defineProps<{
  titre: string
  introduction?: string
  action?: string
}>()
const emit = defineEmits<{ action: [] }>()
</script>

<template>
  <header class="en-tete-page">
    <div class="en-tete-page__ligne">
      <h1 class="en-tete-page__titre">
        {{ titre }}
      </h1>
      <CspButton
        v-if="action"
        class="en-tete-page__action"
        variant="tertiary"
        size="sm"
        :label="action"
        @click="emit('action')"
      />
    </div>
    <p
      v-if="introduction"
      class="en-tete-page__introduction"
    >
      {{ introduction }}
    </p>
  </header>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.en-tete-page {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-1);
  margin-top: var(--csp-space-4);
}

.en-tete-page__ligne {
  display: contents;
}

.en-tete-page__action {
  order: 1;
  align-self: flex-start;
  margin-top: var(--csp-space-2);
}

.en-tete-page__titre {
  margin: 0;
  font-size: var(--csp-font-size-2xl);
  font-weight: var(--csp-font-weight-bold);
  line-height: 2.25rem;
  color: var(--text-title-grey);
}

.en-tete-page__introduction {
  margin: 0;
  font-size: var(--csp-font-size-md);
  line-height: 1.5rem;
  color: var(--text-mention-grey);
}

@include bp.from(bp.$md) {
  .en-tete-page {
    margin-top: var(--csp-space-1);
  }

  .en-tete-page__ligne {
    display: flex;
    flex-wrap: wrap;
    gap: var(--csp-space-2) var(--csp-space-4);
    align-items: flex-start;
    justify-content: space-between;
  }

  .en-tete-page__action {
    margin-top: 0;
  }

  .en-tete-page__titre {
    font-size: 2rem;
    line-height: 2.5rem;
  }

  .en-tete-page__introduction {
    font-size: var(--csp-font-size-base);
  }
}
</style>
