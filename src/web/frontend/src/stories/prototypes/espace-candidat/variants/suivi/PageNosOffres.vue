<script setup lang="ts">
import { ref } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspInput from '@/components/base/CspInput/CspInput.vue'
import CspSelect from '@/components/base/CspSelect/CspSelect.vue'
import { offrePrincipale } from '../../data/candidatMock'
import EnTetePage from '../../shared/EnTetePage.vue'

// « Nos offres » (Alice, 30/12/2026) : l'onglet Offres n'est qu'un moteur de recherche, sur le
// modèle de la page « Nos offres » du site : recherche, filtres, nombre d'offres, résultats.
// Seule la première offre s'ouvre dans le prototype.
const emit = defineEmits<{ ouvrir: [] }>()

const motCle = ref('')
const lieu = ref<string>()
const lieux = [
  { label: 'Toute la France', value: 'france' },
  { label: 'Paris', value: 'paris' },
  { label: 'Gironde', value: 'gironde' },
]

const OFFRES = [
  { id: offrePrincipale.id, titre: offrePrincipale.intitule, domaine: 'Numérique', lieu: 'Paris (75)', fonction: 'Fonction publique de l’État', employeur: 'Direction interministérielle du numérique', date: 'En ligne depuis le 30 décembre 2026' },
  { id: 'greffe', titre: 'Greffier ou greffière d’audience', domaine: 'Justice', lieu: 'Gironde (33)', fonction: 'Fonction publique de l’État', employeur: 'Tribunal judiciaire de Bordeaux', date: 'En ligne depuis le 29 décembre 2026' },
  { id: 'infirmier', titre: 'Infirmier ou infirmière en psychiatrie', domaine: 'Médical et paramédical', lieu: 'Nord (59)', fonction: 'Fonction publique hospitalière', employeur: 'Centre hospitalier de Lille', date: 'En ligne depuis le 28 décembre 2026' },
  { id: 'technicien', titre: 'Technicien ou technicienne des systèmes d’information', domaine: 'Numérique', lieu: 'Haute-Garonne (31)', fonction: 'Fonction publique territoriale', employeur: 'Ville de Toulouse', date: 'En ligne depuis le 27 décembre 2026' },
]
</script>

<template>
  <div class="offres">
    <EnTetePage titre="Nos offres" />

    <form
      class="offres__recherche"
      role="search"
      @submit.prevent
    >
      <CspInput
        v-model="motCle"
        type="search"
        label="Taper un métier, mot-clé ou référence"
      />
      <CspSelect
        v-model="lieu"
        label="Localisation"
        placeholder="Localisation"
        :options="lieux"
      />
      <div class="offres__boutons">
        <CspButton
          type="submit"
          variant="primary"
          icon="ri:search-line"
          is-icon-left
          label="Rechercher"
        />
        <CspButton
          variant="tertiary"
          size="sm"
          label="Plus de filtres"
        />
      </div>
    </form>

    <div class="offres__ligne">
      <p
        class="offres__total"
        aria-live="polite"
      >
        51 236 offres trouvées
      </p>
      <CspButton
        variant="tertiary"
        size="sm"
        label="Sauvegarder la recherche"
      />
    </div>

    <ul class="offres__liste">
      <li
        v-for="offre in OFFRES"
        :key="offre.id"
      >
        <button
          type="button"
          class="offres__carte"
          @click="offre.id === offrePrincipale.id && emit('ouvrir')"
        >
          <span class="offres__textes">
            <CspBadge
              :label="offre.domaine"
              type="info"
              size="sm"
              :with-icon="false"
            />
            <span class="offres__titre">{{ offre.titre }}</span>
            <span class="offres__employeur">{{ offre.employeur }}</span>
            <span class="offres__meta">{{ offre.lieu }} · {{ offre.fonction }}</span>
            <span class="offres__date">{{ offre.date }}</span>
          </span>
          <CspIcon
            name="ri:arrow-right-s-line"
            :size="24"
            class="offres__fleche"
          />
        </button>
      </li>
    </ul>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.offres {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
}

.offres__recherche {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--csp-space-3);
  margin-top: var(--csp-space-4);
}

.offres__boutons {
  display: flex;
  flex-wrap: wrap;
  gap: var(--csp-space-3);
  align-items: center;
}

.offres__ligne {
  display: flex;
  flex-wrap: wrap;
  gap: var(--csp-space-2);
  align-items: center;
  justify-content: space-between;
  margin: var(--csp-space-4) 0 var(--csp-space-1);
}

.offres__total {
  margin: 0;
  font-size: var(--csp-font-size-base);
  line-height: 1.5rem;
  color: var(--text-default-grey);
}

.offres__liste {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
  margin: 0;
  padding: 0;
  list-style: none;
}

.offres__carte {
  display: flex;
  gap: var(--csp-space-3);
  align-items: center;
  width: 100%;
  padding: var(--csp-space-4);
  border: 1px solid var(--border-default-grey);
  background: var(--background-default-grey);
  font: inherit;
  text-align: left;
  cursor: pointer;

  &:hover {
    background-color: var(--background-default-grey-hover);
  }

  &:focus-visible {
    outline: var(--focus-ring);
    outline-offset: var(--csp-focus-ring-offset);
  }
}

.offres__textes {
  display: flex;
  flex: 1;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--csp-space-1);
}

.offres__titre {
  font-size: var(--csp-font-size-md);
  font-weight: var(--csp-font-weight-bold);
  line-height: 1.5rem;
  color: var(--text-title-grey);
}

.offres__employeur {
  font-size: var(--csp-font-size-base);
  color: var(--text-default-grey);
}

.offres__meta,
.offres__date {
  font-size: var(--csp-font-size-xs);
  line-height: 1.25rem;
  color: var(--text-mention-grey);
}

.offres__fleche {
  flex-shrink: 0;
  color: var(--text-action-high-blue-france);
}

@include bp.from(bp.$md) {
  .offres__recherche {
    grid-template-columns: minmax(0, 2fr) minmax(0, 1fr) auto;
    align-items: end;
  }
}
</style>
