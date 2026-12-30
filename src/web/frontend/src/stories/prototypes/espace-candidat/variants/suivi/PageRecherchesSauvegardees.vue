<script setup lang="ts">
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspTag from '@/components/base/CspTag/CspTag.vue'

// Recherches sauvegardées (Alice, 30/12/2026) : rubrique de l'accueil connecté sur ordinateur,
// onglet du menu du bas sur téléphone. Contenu fictif ; la création et la modification des
// recherches restent à concevoir (retour de Marion, D12).
const RECHERCHES = [
  { id: 'designer', titre: 'Designer', criteres: 'Bordeaux · Télétravail partiel', alerte: 'Alerte chaque semaine', nouvelles: 3 },
  { id: 'numerique', titre: 'Chargé de mission numérique', criteres: 'Paris · Fonction publique de l’État', alerte: 'Alerte chaque jour', nouvelles: 0 },
]
</script>

<template>
  <div class="recherches">
    <div class="recherches__titre-ligne">
      <h1 class="recherches__titre">
        Recherches sauvegardées
      </h1>
      <CspButton
        variant="secondary"
        icon="ri:add-line"
        is-icon-left
        label="Créer une recherche"
      />
    </div>
    <p class="recherches__intro">
      Retrouvez vos recherches et recevez une alerte quand de nouvelles offres correspondent.
    </p>

    <ul class="recherches__liste">
      <li
        v-for="recherche in RECHERCHES"
        :key="recherche.id"
        class="recherches__carte"
      >
        <div class="recherches__textes">
          <p class="recherches__nom">
            {{ recherche.titre }}
          </p>
          <p class="recherches__criteres">
            {{ recherche.criteres }}
          </p>
          <p class="recherches__alerte">
            {{ recherche.alerte }}
          </p>
          <CspTag
            v-if="recherche.nouvelles"
            :label="`${recherche.nouvelles} nouvelles offres`"
            size="sm"
          />
        </div>
        <div class="recherches__actions">
          <CspButton
            variant="primary"
            size="sm"
            label="Voir les offres"
          />
          <CspButton
            variant="tertiary"
            size="sm"
            icon="ri:pencil-line"
            is-icon-left
            label="Modifier"
          />
        </div>
      </li>
    </ul>
  </div>
</template>

<style scoped lang="scss">
// Titres et introductions alignés sur « Suivi des opportunités » (Alice, 30/12/2026).
@use '@/styles/breakpoints' as bp;

.recherches {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
}

.recherches__titre-ligne {
  display: flex;
  flex-wrap: wrap;
  gap: var(--csp-space-4);
  align-items: flex-start;
  justify-content: space-between;
  margin-top: var(--csp-space-4);
}

.recherches__titre {
  margin: 0;
  font-size: var(--csp-font-size-2xl);
  font-weight: var(--csp-font-weight-bold);
  line-height: 2.25rem;
  color: var(--text-title-grey);
}

.recherches__intro {
  margin: 0 0 var(--csp-space-4);
  font-size: var(--csp-font-size-md);
  line-height: 1.5rem;
  color: var(--text-mention-grey);
}

.recherches__liste {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
  margin: 0;
  padding: 0;
  list-style: none;
}

.recherches__carte {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
  padding: var(--csp-space-4);
  border: 1px solid var(--border-default-grey);
}

.recherches__textes {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--csp-space-1);
}

.recherches__nom {
  margin: 0;
  font-size: var(--csp-font-size-lg);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-title-grey);
}

.recherches__criteres,
.recherches__alerte {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.recherches__actions {
  display: flex;
  flex-wrap: wrap;
  gap: var(--csp-space-2);
}

@include bp.from(bp.$md) {
  .recherches__titre-ligne {
    margin-top: var(--csp-space-1);
  }

  .recherches__titre {
    font-size: 2rem;
    line-height: 2.5rem;
  }

  .recherches__intro {
    font-size: var(--csp-font-size-base);
  }

  .recherches__carte {
    flex-direction: row;
    align-items: center;
    justify-content: space-between;
  }
}
</style>
