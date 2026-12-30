<script setup lang="ts">
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'

// Accueil connecté sur ordinateur, sur le modèle de LinkedIn (Alice, 30/12/2026) : colonne de
// gauche avec la carte d'identité (avec « Voir mon profil », seul accès au profil sur ordinateur, Alice 30/12/2026) et un menu ; la colonne de droite affiche la rubrique choisie.
export type RubriqueEspace = 'recherches' | 'suivi' | 'outils'

// `rubriques` : entrées du menu à afficher. Sur téléphone, « Mon espace » ne garde que les outils
// de carrière, le suivi et les recherches étant dans le menu du bas.
const props = withDefaults(defineProps<{ nom: string, rubriques?: RubriqueEspace[] }>(), {
  rubriques: () => ['recherches', 'suivi', 'outils'],
})
const emit = defineEmits<{ profil: [] }>()
const rubrique = defineModel<RubriqueEspace>({ required: true })
const RUBRIQUES: { id: RubriqueEspace, label: string, icon: string }[] = [
  { id: 'recherches', label: 'Recherches sauvegardées', icon: 'ri:notification-3-line' },
  { id: 'suivi', label: 'Suivi des opportunités', icon: 'ri:briefcase-line' },
  { id: 'outils', label: 'Outils de carrière', icon: 'ri:tools-line' },
]

const initiales = (nom: string) => nom.split(' ').map(mot => mot[0]).join('')
</script>

<template>
  <aside class="colonne">
    <section
      class="colonne__bloc colonne__identite"
      aria-label="Votre identité"
    >
      <span
        class="colonne__avatar"
        aria-hidden="true"
      >{{ initiales(nom) }}</span>
      <p class="colonne__nom">
        {{ nom }}
      </p>
      <p class="colonne__connexion">
        Connecté avec FranceConnect
      </p>
      <button
        type="button"
        class="colonne__profil"
        @click="emit('profil')"
      >
        Voir mon profil
      </button>
    </section>

    <nav
      v-if="props.rubriques.length"
      class="colonne__bloc colonne__menu"
      aria-label="Mon espace candidat"
    >
      <button
        v-for="entree in RUBRIQUES.filter(r => props.rubriques.includes(r.id))"
        :key="entree.id"
        type="button"
        class="colonne__entree"
        :class="{ 'colonne__entree--active': entree.id === rubrique }"
        :aria-current="entree.id === rubrique ? 'page' : undefined"
        @click="rubrique = entree.id"
      >
        <CspIcon
          :name="entree.icon"
          :size="20"
        />
        {{ entree.label }}
      </button>
    </nav>
  </aside>
</template>

<style scoped lang="scss">
.colonne {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
}

.colonne__bloc {
  border: 1px solid var(--border-default-grey);
  background-color: var(--background-default-grey);
}

.colonne__identite {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  padding: var(--csp-space-6) var(--csp-space-4) var(--csp-space-4);
}

.colonne__avatar {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 4rem;
  height: 4rem;
  margin-bottom: var(--csp-space-3);
  border-radius: 50%;
  background-color: var(--background-action-low-blue-france);
  font-size: var(--csp-font-size-xl);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-action-high-blue-france);
}

.colonne__nom {
  margin: 0;
  font-size: var(--csp-font-size-lg);
  font-weight: var(--csp-font-weight-bold);
  line-height: 1.75rem;
  color: var(--text-title-grey);
}

.colonne__connexion {
  margin: 0 0 var(--csp-space-2);
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.colonne__profil,
.colonne__entree {
  border: none;
  background: none;
  font: inherit;
  cursor: pointer;

  &:focus-visible {
    outline: var(--focus-ring);
    outline-offset: var(--csp-focus-ring-offset);
  }
}

.colonne__profil {
  padding: 0;
  font-size: var(--csp-font-size-sm);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-action-high-blue-france);
  text-decoration: underline;
}

.colonne__menu {
  display: flex;
  flex-direction: column;
  padding: var(--csp-space-2) 0;
}

.colonne__entree {
  display: flex;
  gap: var(--csp-space-3);
  align-items: center;
  padding: var(--csp-space-3) var(--csp-space-4);
  border-left: 0.25rem solid transparent;
  font-size: var(--csp-font-size-md);
  font-weight: var(--csp-font-weight-bold);
  text-align: left;
  color: var(--text-title-grey);

  &:hover {
    background-color: var(--background-default-grey-hover);
  }
}

.colonne__entree--active {
  border-left-color: var(--border-active-blue-france);
  color: var(--text-active-blue-france);
}
</style>
