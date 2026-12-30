<script setup lang="ts">
import CspButton from '@/components/base/CspButton/CspButton.vue'
import EnTetePage from '../../shared/EnTetePage.vue'
import ColonneEspace from '../../shared/suivi/ColonneEspace.vue'
import PageOutilsCarriere from './PageOutilsCarriere.vue'

// « Mon espace » sur téléphone (Alice, 30/12/2026) : l'équivalent de la colonne de gauche de
// l'accueil connecté sur ordinateur. Carte d'identité avec « Voir mon profil », outils de
// carrière déjà ouverts en cartes (Alice, 30/12/2026), puis la déconnexion, à part. Ouverte par l'onglet « Profil » du menu flottant.
defineProps<{ nom: string }>()
const emit = defineEmits<{ profil: [], deconnexion: [] }>()
</script>

<template>
  <div class="mon-espace">
    <EnTetePage titre="Mon espace" />
    <ColonneEspace
      model-value="suivi"
      :nom="nom"
      :rubriques="[]"
      @profil="emit('profil')"
    />
    <PageOutilsCarriere section />
    <!-- Déconnexion à part, sous un trait ; les autres liens sont dans le menu burger
         (Alice, 30/12/2026). -->
    <div class="mon-espace__deconnexion">
      <CspButton
        variant="tertiary"
        icon="ri:logout-box-r-line"
        is-icon-left
        label="Se déconnecter"
        @click="emit('deconnexion')"
      />
    </div>
  </div>
</template>

<style scoped lang="scss">
.mon-espace {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-6);
}

.mon-espace__deconnexion {
  padding-top: var(--csp-space-6);
  border-top: 1px solid var(--border-default-grey);
}
</style>
