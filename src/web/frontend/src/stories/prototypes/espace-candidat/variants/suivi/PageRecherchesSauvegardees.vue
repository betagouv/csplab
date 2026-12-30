<script setup lang="ts">
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspTag from '@/components/base/CspTag/CspTag.vue'
import EnTetePage from '../../shared/EnTetePage.vue'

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
    <EnTetePage
      titre="Recherches sauvegardées"
      introduction="Retrouvez vos recherches et recevez une alerte quand de nouvelles offres correspondent."
      action="Créer une recherche"
    />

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
        </div>
        <div class="recherches__actions">
          <!-- Près du bouton « Voir les offres » (Alice, 30/12/2026). -->
          <CspTag
            v-if="recherche.nouvelles"
            :label="`${recherche.nouvelles} nouvelles offres`"
            size="sm"
          />
          <div class="recherches__boutons">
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
        </div>
      </li>
    </ul>
  </div>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.recherches {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
}

.recherches__liste {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
  margin: var(--csp-space-4) 0 0;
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
  flex-direction: column;
  align-items: flex-start;
  gap: var(--csp-space-2);
}

// L'étiquette « nouvelles offres » est juste avant « Voir les offres » (Alice, 30/12/2026) :
// au-dessus des boutons sur téléphone, à leur gauche sur ordinateur.
.recherches__boutons {
  display: flex;
  flex-wrap: wrap;
  gap: var(--csp-space-2);
}

@include bp.from(bp.$md) {
  .recherches__actions {
    flex-direction: row;
    align-items: center;
  }

  .recherches__carte {
    flex-direction: row;
    align-items: center;
    justify-content: space-between;
  }
}
</style>
