<script setup lang="ts">
import type { Opportunite } from '../../data/suiviMock'
import type { CspMetaItem } from '@/components/base/CspMeta/types'
import { computed } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspMetaList from '@/components/base/CspMeta/CspMetaList.vue'
import CspSeparator from '@/components/base/CspSeparator/CspSeparator.vue'
import { useMediaQuery } from '@/composables/ui/useMediaQuery'
import { detailOffre } from '../../data/suiviMock'
import SectionRepliable from './SectionRepliable.vue'

// Onglet Offre (demande d'Alice, 19/12/2026) : titre « Détail de l'offre » avec le lien vers
// l'offre publiée à droite, métadonnées, séparateur, puis les rubriques de l'aperçu candidat du
// proto création d'offre. Sans « Pour candidater » ni bouton « Je candidate » : la candidature est faite.
// Téléphone, « mobile first » (Alice, 30/12/2026) : sans titre répété, employeur, lieu et date
// limite, rubriques en accordéons fermés, lien vers l'offre publiée à la fin.
const props = defineProps<{ opportunite: Opportunite }>()
const ordinateur = useMediaQuery('(width >= 48em)')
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
      <div
        v-if="ordinateur"
        class="offre__ligne-titre"
      >
        <h2 class="offre__titre">
          Détail de l’offre
        </h2>
        <CspButton
          as="a"
          :href="offre.lien"
          target="_blank"
          rel="noopener"
          variant="tertiary"
          size="sm"
          icon="ri:external-link-line"
          label="Voir l’offre sur Choisir le service public"
        />
      </div>
      <!-- Téléphone : une donnée par ligne (Alice, 30/12/2026). -->
      <CspMetaList
        :items="meta"
        :layout="ordinateur ? 'inline' : 'stacked'"
      />
    </header>

    <CspSeparator v-if="ordinateur" />

    <div class="offre__detail">
      <p class="offre__intro">
        {{ offre.presentation }}
      </p>

      <SectionRepliable
        titre="Vos missions"
        :repliable="!ordinateur"
      >
        <ul>
          <li
            v-for="mission in offre.missions"
            :key="mission"
          >
            {{ mission }}
          </li>
        </ul>
      </SectionRepliable>

      <SectionRepliable
        titre="Votre profil"
        :repliable="!ordinateur"
      >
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
      </SectionRepliable>

      <SectionRepliable
        titre="Conditions"
        :repliable="!ordinateur"
      >
        <p
          v-for="condition in offre.conditions"
          :key="condition"
        >
          {{ condition }}
        </p>
      </SectionRepliable>
    </div>

    <CspButton
      v-if="!ordinateur"
      class="offre__lien-bas"
      as="a"
      :href="offre.lien"
      target="_blank"
      rel="noopener"
      variant="tertiary-no-outline"
      size="sm"
      icon="ri:external-link-line"
      label="Voir l’offre sur Choisir le service public"
    />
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

.offre__ligne-titre {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--csp-space-2) var(--csp-space-4);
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

.offre__detail :deep(.section-repliable ul) {
  margin-bottom: 0;
}

.offre__lien-bas {
  align-self: flex-start;
}

.offre__intro {
  margin-top: 0;
  font-size: var(--csp-font-size-md);
}

.offre__petit-titre {
  font-size: var(--csp-font-size-sm);
  font-weight: var(--csp-font-weight-bold);
}
</style>
