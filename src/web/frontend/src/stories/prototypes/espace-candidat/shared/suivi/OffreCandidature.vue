<script setup lang="ts">
import type { Opportunite } from '../../data/suiviMock'
import type { CspMetaItem } from '@/components/base/CspMeta/types'
import { computed } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspMetaList from '@/components/base/CspMeta/CspMetaList.vue'
import CspSeparator from '@/components/base/CspSeparator/CspSeparator.vue'
import { detailOffre } from '../../data/suiviMock'

// Onglet Offre (demande d'Alice, 19/12/2026) : titre, métadonnées, lien vers l'offre publiée,
// séparateur, puis « Détail de l'offre » avec les rubriques de l'aperçu candidat du proto
// création d'offre. Sans « Pour candidater » ni bouton « Je candidate » : la candidature est faite.
const props = defineProps<{ opportunite: Opportunite }>()
const offre = computed(() => detailOffre(props.opportunite))
const meta = computed<CspMetaItem[]>(() => [
  { label: props.opportunite.organisme, icon: 'ri:government-line', srLabel: 'Employeur' },
  { label: offre.value.lieu, icon: 'ri:map-pin-line', srLabel: 'Lieu' },
  { label: `Date limite de candidature : ${offre.value.dateLimite}`, icon: 'ri:calendar-line', srLabel: 'Date limite' },
])
</script>

<template>
  <article class="offre">
    <header class="offre__entete">
      <!-- « Offre » plutôt que l'intitulé, déjà dans l'en-tête (Alice, 19/12/2026). -->
      <h2 class="offre__titre">
        Offre
      </h2>
      <CspMetaList :items="meta" />
      <CspButton
        class="offre__lien"
        as="a"
        :href="offre.lien"
        target="_blank"
        rel="noopener"
        variant="tertiary"
        size="sm"
        icon="ri:external-link-line"
        label="Voir l’offre sur Choisir le service public"
      />
    </header>

    <CspSeparator />

    <div class="offre__detail">
      <h2 class="offre__sous-titre">
        Détail de l’offre
      </h2>

      <p class="offre__intro">
        {{ offre.presentation }}
      </p>

      <section>
        <h3>Vos missions</h3>
        <ul>
          <li
            v-for="mission in offre.missions"
            :key="mission"
          >
            {{ mission }}
          </li>
        </ul>
      </section>

      <section>
        <h3>Votre profil</h3>
        <p>{{ offre.profil }}</p>
        <p>{{ offre.criteres }}</p>
        <p class="offre__petit-titre">
          Compétences
        </p>
        <ul>
          <li
            v-for="c in offre.competences"
            :key="c.nom"
          >
            {{ c.nom }} — {{ c.niveau }}
          </li>
        </ul>
      </section>

      <section>
        <h3>Conditions</h3>
        <p
          v-for="condition in offre.conditions"
          :key="condition"
        >
          {{ condition }}
        </p>
      </section>
    </div>
  </article>
</template>

<style scoped lang="scss">
.offre {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-6);
}

.offre__entete {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
}

.offre__titre {
  margin: 0;
  font-size: var(--csp-font-size-xl);
  font-weight: var(--csp-font-weight-bold);
  line-height: var(--csp-line-height-tight);
  color: var(--text-title-grey);
}

.offre__lien {
  align-self: flex-start;
}

.offre__detail {
  max-width: 48rem;
  line-height: var(--csp-line-height-relaxed);

  h3 {
    margin: var(--csp-space-5) 0 var(--csp-space-2);
    font-size: var(--csp-font-size-md);
    font-weight: var(--csp-font-weight-bold);
    color: var(--text-title-grey);
  }

  p,
  ul {
    margin: 0 0 var(--csp-space-2);
  }

  ul {
    padding-left: var(--csp-space-6);
    list-style: disc;
  }
}

.offre__sous-titre {
  margin: 0 0 var(--csp-space-4);
  font-size: var(--csp-font-size-lg);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-title-grey);
}

.offre__intro {
  font-size: var(--csp-font-size-md);
}

.offre__petit-titre {
  font-size: var(--csp-font-size-sm);
  font-weight: var(--csp-font-weight-bold);
}
</style>
