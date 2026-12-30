<script setup lang="ts">
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'

// Outils de carrière (Alice, 30/12/2026) : rubrique de l'accueil connecté. Reprend les deux
// outils de sa maquette « Accueil espace candidat », les uns sous les autres (Alice, 30/12/2026) ;
// ils ne mènent nulle part dans le prototype.
const OUTILS = [
  { id: 'cv', titre: 'Analyse de CV', texte: 'Faites analyser votre CV pour découvrir les métiers du service public qui vous correspondent.', icon: 'ri:file-user-line' },
  { id: 'conseils', titre: 'Conseils aux candidats', texte: 'Retrouvez des conseils pratiques pour préparer votre candidature.', icon: 'ri:lightbulb-line' },
]
</script>

<template>
  <div class="outils">
    <h1 class="outils__titre">
      Outils de carrière
    </h1>
    <p class="outils__intro">
      Des outils pour préparer vos candidatures et votre parcours dans le service public.
    </p>
    <ul class="outils__liste">
      <li
        v-for="outil in OUTILS"
        :key="outil.id"
      >
        <button
          type="button"
          class="outils__carte"
        >
          <CspIcon
            :name="outil.icon"
            :size="24"
            class="outils__icone"
          />
          <span class="outils__textes">
            <span class="outils__nom">{{ outil.titre }}</span>
            <span class="outils__texte">{{ outil.texte }}</span>
          </span>
          <CspIcon
            name="ri:arrow-right-s-line"
            :size="24"
            class="outils__icone"
          />
        </button>
      </li>
    </ul>
  </div>
</template>

<style scoped lang="scss">
// Titres et introductions alignés sur « Suivi des opportunités » (Alice, 30/12/2026).
@use '@/styles/breakpoints' as bp;

.outils {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
}

.outils__titre {
  margin: var(--csp-space-4) 0 0;
  font-size: var(--csp-font-size-2xl);
  font-weight: var(--csp-font-weight-bold);
  line-height: 2.25rem;
  color: var(--text-title-grey);
}

.outils__intro {
  margin: 0 0 var(--csp-space-4);
  font-size: var(--csp-font-size-md);
  line-height: 1.5rem;
  color: var(--text-mention-grey);
}

.outils__liste {
  display: grid;
  gap: var(--csp-space-4);
  margin: 0;
  padding: 0;
  list-style: none;
}

.outils__carte {
  display: flex;
  gap: var(--csp-space-4);
  align-items: center;
  width: 100%;
  height: 100%;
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

.outils__icone {
  flex-shrink: 0;
  color: var(--text-action-high-blue-france);
}

.outils__textes {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: var(--csp-space-1);
}

.outils__nom {
  font-size: var(--csp-font-size-lg);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-title-grey);
}

.outils__texte {
  font-size: var(--csp-font-size-base);
  line-height: 1.5rem;
  color: var(--text-default-grey);
}

@include bp.from(bp.$md) {
  .outils__titre {
    margin-top: var(--csp-space-1);
    font-size: 2rem;
    line-height: 2.5rem;
  }

  .outils__intro {
    font-size: var(--csp-font-size-base);
  }
}
</style>
