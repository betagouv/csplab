<script setup lang="ts">
import { ref } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDrawer from '@/components/base/CspDrawer/CspDrawer.vue'
import CspDropdownMenu from '@/components/base/CspDropdownMenu/CspDropdownMenu.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import logoChoisir from '../../assets/choisir-le-service-public.svg'
import devise from '../../assets/devise.svg'
import marianne from '../../assets/marianne.svg'
import ListeLiens from './ListeLiens.vue'

// L'accueil de l'espace candidat est le suivi des opportunités (Alice, 19/12/2026).
// Bouton de l'en-tête (Alice, 30/12/2026) : « Se connecter » déconnecté ; « Espace candidat »
// connecté, avec un menu : Suivi des opportunités, Recherches sauvegardées (les alertes) et Se
// déconnecter. Sur téléphone, un menu burger reprend le menu principal du site, sauf « Offres »
// qui est dans le menu flottant du bas. Sur téléphone, le menu du bas fait ce travail.
// `actif` : entrée du menu principal en surbrillance (« Offres » sur l'offre, Alice 19/12/2026).
const props = withDefaults(defineProps<{ connecte?: boolean, nom?: string, actif?: 'accueil' | 'offres' }>(), { actif: 'accueil' })
const emit = defineEmits<{
  accueil: []
  offres: []
  espace: []
  suivi: []
  recherches: []
  deconnexion: []
}>()

const menuEspace = [
  {
    items: [
      { label: 'Suivi des opportunités', icon: 'ri:briefcase-line', onSelect: () => emit('suivi') },
      { label: 'Recherches sauvegardées', icon: 'ri:notification-3-line', onSelect: () => emit('recherches') },
    ],
  },
  { items: [{ label: 'Se déconnecter', icon: 'ri:logout-box-r-line', onSelect: () => emit('deconnexion') }] },
]

const RUBRIQUES = [
  {
    id: 'decouvrir',
    label: 'Découvrir le service public',
    icon: 'ri:compass-3-line',
    enfants: [
      { id: 'concours', label: 'Concours' },
      { id: 'metiers', label: 'Métiers' },
      { id: 'boite-a-outils', label: 'Boîte à outils' },
    ],
  },
  { id: 'employeurs', label: 'Employeurs', icon: 'ri:building-line' },
  { id: 'territoires', label: 'Territoires', icon: 'ri:map-pin-line' },
  { id: 'actualites', label: 'Actualités', icon: 'ri:newspaper-line' },
  // Déplacé du profil vers le menu burger (Alice, 30/12/2026).
  {
    id: 'aide-informations',
    label: 'Aide et informations',
    icon: 'ri:question-line',
    enfants: [
      { id: 'a-propos', label: 'À propos de Choisir le service public' },
      { id: 'aide', label: 'Aide' },
      { id: 'mentions', label: 'Mentions légales' },
    ],
  },
]
const burger = ref(false)

// Sous-menu de « Découvrir le service public » (Alice, 30/12/2026) ; les entrées ne mènent nulle
// part dans le prototype.
const menuDecouvrir = [{
  items: [
    { label: 'Concours', onSelect: () => {} },
    { label: 'Métiers', onSelect: () => {} },
    { label: 'Boîte à outils', onSelect: () => {} },
  ],
}]

const entrees = [
  { label: 'Offres', depliant: false },
  { label: 'Découvrir le service public', depliant: true },
  { label: 'Employeurs', depliant: false },
  { label: 'Territoires', depliant: true },
  { label: 'Actualités', depliant: false },
]
</script>

<template>
  <header class="en-tete">
    <div class="en-tete__mobile">
      <!-- En-tête compact sur téléphone, connecté ou non (Alice, 30/12/2026) : même marque que
           sur ordinateur. -->
      <div class="en-tete__mobile-marque">
        <img
          :src="logoChoisir"
          alt=""
          width="57"
          height="32"
        >
        <span class="en-tete__mobile-textes">
          <span class="en-tete__mobile-titre">Choisir le service public</span>
          <span class="en-tete__mobile-sous-titre">Espace candidat</span>
        </span>
      </div>
      <div class="en-tete__mobile-actions">
        <CspButton
          v-if="!props.connecte"
          variant="secondary"
          size="sm"
          label="Se connecter"
          @click="emit('espace')"
        />
        <CspDrawer
          v-model:open="burger"
          title="Menu"
          side="right"
          size="full"
        >
          <template #trigger>
            <CspButton
              variant="tertiary-no-outline"
              size="sm"
              icon="ri:menu-line"
              aria-label="Menu"
            />
          </template>
          <ListeLiens
            titre="Menu principal"
            titre-masque
            sous-menus-ouverts
            :liens="RUBRIQUES"
          />
        </CspDrawer>
      </div>
    </div>

    <div class="en-tete__bandeau">
      <div class="en-tete__marque">
        <div class="en-tete__etat">
          <img
            :src="marianne"
            alt=""
            width="33"
            height="12"
          >
          <span class="en-tete__etat-nom">République<br>française</span>
          <img
            :src="devise"
            alt="Liberté, égalité, fraternité"
            width="32"
            height="22"
          >
        </div>
        <img
          :src="logoChoisir"
          alt="Choisir le service public"
          width="128"
          height="72"
        >
        <div>
          <p class="en-tete__site">
            Choisir le service public
            <CspBadge
              label="Lab"
              type="success"
              size="lg"
              :with-icon="false"
            />
          </p>
          <p class="en-tete__espace">
            Espace candidat
          </p>
        </div>
      </div>

      <div class="en-tete__acces">
        <CspButton
          variant="tertiary-no-outline"
          size="sm"
          label="Aides"
          icon="ri:question-line"
          is-icon-left
        />
        <CspDropdownMenu
          v-if="props.connecte"
          :sections="menuEspace"
          side="bottom"
          align="end"
        >
          <template #trigger>
            <CspButton
              variant="secondary"
              size="sm"
              icon="ri:arrow-down-s-line"
              label="Espace candidat"
            />
          </template>
        </CspDropdownMenu>
        <CspButton
          v-else
          variant="secondary"
          size="sm"
          label="Se connecter"
          @click="emit('espace')"
        />
      </div>
    </div>

    <nav
      class="en-tete__nav"
      aria-label="Menu principal"
    >
      <ul class="en-tete__entrees">
        <li>
          <button
            type="button"
            class="en-tete__entree"
            :class="{ 'en-tete__entree--active': props.actif === 'accueil' }"
            :aria-current="props.actif === 'accueil' ? 'page' : undefined"
            :aria-label="props.connecte ? 'Accueil : suivi des opportunités' : 'Accueil'"
            @click="emit('accueil')"
          >
            <CspIcon name="ri:home-4-fill" />
          </button>
        </li>
        <li
          v-for="entree in entrees"
          :key="entree.label"
        >
          <CspDropdownMenu
            v-if="entree.label === 'Découvrir le service public'"
            :sections="menuDecouvrir"
            side="bottom"
            align="start"
          >
            <template #trigger>
              <button
                type="button"
                class="en-tete__entree"
              >
                {{ entree.label }}
                <CspIcon name="ri:arrow-down-s-line" />
              </button>
            </template>
          </CspDropdownMenu>
          <button
            v-else
            type="button"
            class="en-tete__entree"
            :class="{ 'en-tete__entree--active': props.actif === 'offres' && entree.label === 'Offres' }"
            :aria-current="props.actif === 'offres' && entree.label === 'Offres' ? 'page' : undefined"
            @click="entree.label === 'Offres' && emit('offres')"
          >
            {{ entree.label }}
            <CspIcon
              v-if="entree.depliant"
              name="ri:arrow-down-s-line"
            />
          </button>
        </li>
      </ul>
    </nav>
  </header>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.en-tete {
  background-color: var(--background-default-grey);
}

.en-tete__mobile {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--csp-space-3);
  padding: var(--csp-space-3) var(--csp-space-4);
  border-bottom: 1px solid var(--border-default-grey);
  font-weight: var(--csp-font-weight-bold);
}

.en-tete__mobile-actions {
  display: flex;
  flex-shrink: 0;
  gap: var(--csp-space-1);
  align-items: center;
}

.en-tete__mobile-marque {
  display: flex;
  gap: var(--csp-space-2);
  align-items: center;
}

.en-tete__mobile-textes {
  display: flex;
  flex-direction: column;
}

.en-tete__mobile-titre {
  font-size: var(--csp-font-size-md);
  line-height: 1.5rem;
  color: var(--text-title-grey);
}

.en-tete__mobile-sous-titre {
  font-size: var(--csp-font-size-xs);
  line-height: 1.25rem;
  text-transform: uppercase;
  color: var(--text-mention-grey);
}

.en-tete__bandeau,
.en-tete__nav {
  display: none;
}

.en-tete__marque {
  display: flex;
  align-items: center;
  gap: var(--csp-space-4);
}

.en-tete__etat {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--csp-space-1);
  padding: var(--csp-space-4) 0;
}

.en-tete__etat-nom {
  font-size: var(--csp-font-size-xs);
  font-weight: var(--csp-font-weight-bold);
  line-height: 1;
  text-transform: uppercase;
  color: var(--text-title-grey);
}

.en-tete__site {
  display: flex;
  align-items: center;
  gap: var(--csp-space-3);
  margin: 0;
  font-size: 1.25rem;
  font-weight: var(--csp-font-weight-bold);
  line-height: 1.75rem;
  color: var(--text-title-grey);
}

.en-tete__espace {
  margin: 0;
  font-size: var(--csp-font-size-base);
  line-height: 1.5rem;
  color: var(--text-default-grey);
}

.en-tete__acces {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  margin-left: auto;
}

.en-tete__entrees {
  display: flex;
  width: 100%;
  max-width: 75rem;
  margin: 0 auto;
  padding: 0;
  list-style: none;
}

.en-tete__entree {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  height: 3.5rem;
  padding: 0 var(--csp-space-3) 0 var(--csp-space-4);
  border: none;
  background: none;
  font: inherit;
  font-size: var(--csp-font-size-base);
  white-space: nowrap;
  color: var(--text-action-high-grey);
  cursor: pointer;

  &:hover {
    background-color: var(--background-default-grey-hover);
  }

  &:focus-visible {
    outline: var(--focus-ring);
    outline-offset: calc(-1 * var(--csp-focus-ring-width));
  }
}

.en-tete__entree--active {
  padding: 0 var(--csp-space-4);
  color: var(--text-active-blue-france);
  box-shadow: inset 0 -2px 0 var(--border-active-blue-france);
}

@include bp.from(bp.$md) {
  .en-tete {
    // Au-dessus du contenu, pour que son ombre reste visible.
    position: relative;
    z-index: 1;
    filter: drop-shadow(0 2px 3px rgb(0 0 18 / 16%));
  }

  .en-tete__mobile {
    display: none;
  }

  .en-tete__bandeau {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0 var(--csp-space-6);
    max-width: 79rem;
    margin: 0 auto;
    padding: var(--csp-space-3) var(--csp-space-8);
  }

  .en-tete__nav {
    display: block;
    padding: 0 var(--csp-space-4);
    border-top: 1px solid var(--border-default-grey);
  }

  .en-tete__entrees {
    max-width: 77rem;
  }
}
</style>
