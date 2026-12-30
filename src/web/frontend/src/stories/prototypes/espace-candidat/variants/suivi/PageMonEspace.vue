<script setup lang="ts">
import EnTetePage from '../../shared/EnTetePage.vue'
import ColonneEspace from '../../shared/suivi/ColonneEspace.vue'
import ListeLiens from '../../shared/suivi/ListeLiens.vue'
import PageOutilsCarriere from './PageOutilsCarriere.vue'

// « Mon espace » sur téléphone (Alice, 30/12/2026) : l'équivalent de la colonne de gauche de
// l'accueil connecté sur ordinateur. Carte d'identité avec « Voir mon profil », outils de
// carrière déjà ouverts en cartes (Alice, 30/12/2026), puis les liens de service et la
// déconnexion. Ouverte par l'onglet « Profil » du menu flottant.
defineProps<{ nom: string }>()
const emit = defineEmits<{ profil: [], deconnexion: [] }>()

const LIENS = [
  { id: 'a-propos', label: 'À propos de Choisir le service public', icon: 'ri:information-line' },
  { id: 'aide', label: 'Aide', icon: 'ri:question-line' },
  { id: 'mentions', label: 'Mentions légales', icon: 'ri:file-text-line' },
  { id: 'deconnexion', label: 'Se déconnecter', icon: 'ri:logout-box-r-line' },
]

function choisir(id: string) {
  if (id === 'deconnexion') {
    emit('deconnexion')
  }
}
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
    <ListeLiens
      titre="Aide et informations"
      :liens="LIENS"
      @choisir="choisir"
    />
  </div>
</template>

<style scoped lang="scss">
.mon-espace {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-6);
}
</style>
