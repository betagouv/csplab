<script setup lang="ts">
import { ref } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspInput from '@/components/base/CspInput/CspInput.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'
import CspTag from '@/components/base/CspTag/CspTag.vue'
import ListeLiens from '../../shared/suivi/ListeLiens.vue'

// `rubriques` (Alice, 30/12/2026) : sur téléphone, connecté ou non, les rubriques du site sont
// listées sous la recherche, comme le menu principal sur ordinateur.
defineProps<{ rubriques?: boolean }>()

// Accueil de Choisir le service public, déconnecté : point de départ du proto complet
// (demande d'Alice, 19/12/2026). Reprend la structure de l'accueil en ligne : accroche,
// recherche d'offres, actualités, encart étudiants. Les images sont remplacées par des aplats.
// « Rechercher » mène à la page offre du proto.
const emit = defineEmits<{ rechercher: [] }>()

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
]

const motCle = ref('')
const lieu = ref<string>()
const lieux = [
  { label: 'Toute la France', value: 'france' },
  { label: 'Paris', value: 'paris' },
  { label: 'Gironde', value: 'gironde' },
]

const actualites = [
  { categorie: 'Concours', titre: 'Inspecteur ou inspectrice de l’action sanitaire et sociale : un métier au cœur des politiques publiques' },
  { categorie: 'Concours', titre: 'La filière santé-environnement recrute pour protéger la population' },
  { categorie: 'Métier', titre: 'Les carrières européennes dans l’administration française' },
  { categorie: 'Concours', titre: 'Cadre de direction dans l’administration pénitentiaire' },
]
</script>

<template>
  <div class="accueil">
    <section class="accueil__accroche">
      <div class="accueil__conteneur accueil__accroche-grille">
        <h1 class="accueil__titre">
          Le service public : plus de 1000 métiers à découvrir
        </h1>
        <div
          class="accueil__visuel"
          aria-hidden="true"
        >
          <CspIcon
            name="ri:team-line"
            :size="64"
          />
        </div>
      </div>

      <form
        class="accueil__conteneur accueil__recherche"
        role="search"
        @submit.prevent="emit('rechercher')"
      >
        <CspInput
          v-model="motCle"
          class="accueil__mot-cle"
          type="search"
          label="Rechercher par métier, mot-clé ou référence"
        />
        <CspSelect
          v-model="lieu"
          class="accueil__lieu"
          label="Localisation"
          placeholder="Localisation"
          :options="lieux"
        />
        <CspButton
          class="accueil__rechercher"
          type="submit"
          variant="primary"
          icon="ri:search-line"
          is-icon-left
          label="Rechercher"
        />
      </form>
      <div class="accueil__conteneur accueil__liens">
        <CspButton
          variant="tertiary-no-outline"
          size="sm"
          icon="ri:external-link-line"
          label="Vous cherchez un apprentissage ou un stage ?"
        />
        <CspButton
          variant="tertiary-no-outline"
          size="sm"
          icon="ri:arrow-right-line"
          label="Recherche avancée"
        />
      </div>
    </section>

    <div
      v-if="rubriques"
      class="accueil__conteneur accueil__rubriques"
    >
      <ListeLiens
        titre="Explorer le site"
        :liens="RUBRIQUES"
      />
    </div>

    <section class="accueil__actualites">
      <div class="accueil__conteneur">
        <h2 class="accueil__titre-section">
          Nos actualités
        </h2>
        <ul class="accueil__cartes">
          <li
            v-for="actualite in actualites"
            :key="actualite.titre"
            class="accueil__carte"
          >
            <div
              class="accueil__carte-image"
              aria-hidden="true"
            />
            <div class="accueil__carte-corps">
              <CspTag
                size="sm"
                :label="actualite.categorie"
              />
              <p class="accueil__carte-titre">
                {{ actualite.titre }}
              </p>
            </div>
          </li>
        </ul>
        <CspButton
          class="accueil__tout"
          variant="tertiary-no-outline"
          icon="ri:arrow-right-line"
          label="Lire toutes nos actualités"
        />
      </div>
    </section>

    <section class="accueil__conteneur accueil__etudiants">
      <h2 class="accueil__titre-section">
        Vous êtes étudiant ou étudiante ?
      </h2>
      <div class="accueil__tuiles">
        <div class="accueil__tuile">
          <p class="accueil__tuile-titre">
            Vous recherchez un apprentissage ou un stage
          </p>
          <p class="accueil__tuile-texte">
            Trouvez un apprentissage ou un stage dans la fonction publique.
          </p>
        </div>
        <div class="accueil__tuile">
          <p class="accueil__tuile-titre">
            Vous êtes boursier de l’enseignement supérieur
          </p>
          <p class="accueil__tuile-texte">
            Préparez les grands concours de la haute fonction publique avec Prépa Talents.
          </p>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.accueil__rubriques {
  padding-top: var(--csp-space-6);
  padding-bottom: var(--csp-space-2);
}

.accueil {
  display: flex;
  flex-direction: column;
  padding-bottom: var(--csp-space-12);
}

.accueil__conteneur {
  width: 100%;
  max-width: 78rem;
  margin: 0 auto;
  padding: 0 var(--csp-space-4);
}

.accueil__accroche {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
  padding: var(--csp-space-8) 0 var(--csp-space-6);
}

.accueil__accroche-grille {
  display: grid;
  gap: var(--csp-space-6);
  align-items: center;
}

.accueil__titre {
  margin: 0;
  font-size: 2rem;
  font-weight: var(--csp-font-weight-bold);
  line-height: 1.2;
  color: var(--text-title-blue-france);
}

.accueil__visuel {
  display: none;
}

.accueil__recherche {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--csp-space-3);
  align-items: end;
}

.accueil__liens {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: var(--csp-space-2);
}

.accueil__actualites {
  padding: var(--csp-space-8) 0;
  background-color: var(--background-alt-blue-france);
}

.accueil__titre-section {
  margin: 0 0 var(--csp-space-6);
  font-size: var(--csp-font-size-xl);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-title-grey);
}

.accueil__cartes {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--csp-space-4);
  margin: 0;
  padding: 0;
  list-style: none;
}

.accueil__carte {
  display: grid;
  grid-template-columns: 7rem minmax(0, 1fr);
  background-color: var(--background-default-grey);
  border: 1px solid var(--border-default-grey);
}

.accueil__carte-image {
  min-height: 7rem;
  background-color: var(--background-contrast-grey);
}

.accueil__carte-corps {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--csp-space-2);
  padding: var(--csp-space-4);
}

.accueil__carte-titre {
  margin: 0;
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-action-high-blue-france);
}

.accueil__tout {
  margin-top: var(--csp-space-4);
}

.accueil__etudiants {
  padding-top: var(--csp-space-8);
}

.accueil__tuiles {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--csp-space-4);
}

.accueil__tuile {
  padding: var(--csp-space-6);
  border: 1px solid var(--border-default-grey);
  border-bottom: 3px solid var(--border-active-blue-france);
}

.accueil__tuile-titre {
  margin: 0 0 var(--csp-space-2);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-action-high-blue-france);
}

.accueil__tuile-texte {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

@include bp.from(bp.$md) {
  .accueil__recherche {
    grid-template-columns: minmax(0, 2fr) minmax(0, 1.4fr) auto;
  }

  .accueil__cartes,
  .accueil__tuiles {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .accueil__carte {
    grid-template-columns: 10rem minmax(0, 1fr);
  }
}

@include bp.from(bp.$lg) {
  .accueil__accroche-grille {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  }

  .accueil__titre {
    font-size: 2.5rem;
  }

  .accueil__visuel {
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 16rem;
    background-color: var(--background-alt-blue-france);
    color: var(--text-action-high-blue-france);
  }
}
</style>
