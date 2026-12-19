<script setup lang="ts">
import type { Opportunite } from '../../data/suiviMock'
import { computed } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { detailOffre } from '../../data/suiviMock'

// Onglet Offre : l'offre telle qu'elle est publiée sur Choisir le service public (mêmes rubriques
// que variants/offre/PageOffre.vue), avec le lien vers l'annonce en ligne.
const props = defineProps<{ opportunite: Opportunite }>()
const offre = computed(() => detailOffre(props.opportunite))
</script>

<template>
  <article class="offre">
    <div class="offre__entete">
      <ul class="offre__meta">
        <li>
          <CspIcon
            name="ri:map-pin-line"
            :size="16"
          />
          {{ offre.localisation }}
        </li>
        <li>
          <CspIcon
            name="ri:briefcase-line"
            :size="16"
          />
          {{ offre.contrat }}
        </li>
        <li>
          <CspIcon
            name="ri:money-euro-circle-line"
            :size="16"
          />
          {{ offre.remuneration }}
        </li>
      </ul>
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

    <section class="offre__section">
      <h2>Description du poste</h2>
      <p>{{ offre.description }}</p>
    </section>

    <section class="offre__section">
      <h2>Vos missions</h2>
      <ul class="offre__liste">
        <li
          v-for="mission in offre.missions"
          :key="mission"
        >
          {{ mission }}
        </li>
      </ul>
    </section>

    <section class="offre__section">
      <h2>Profil recherché</h2>
      <ul class="offre__liste">
        <li
          v-for="profil in offre.profil"
          :key="profil"
        >
          {{ profil }}
        </li>
      </ul>
    </section>

    <section class="offre__section">
      <h2>Informations pratiques</h2>
      <dl class="offre__infos">
        <div
          v-for="info in offre.infos"
          :key="info.label"
        >
          <dt>{{ info.label }}</dt>
          <dd>{{ info.valeur }}</dd>
        </div>
      </dl>
    </section>
  </article>
</template>

<style scoped lang="scss">
@use '@/styles/breakpoints' as bp;

.offre {
  max-width: 48rem;
}

.offre__entete {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: var(--csp-space-3);
  padding-bottom: var(--csp-space-6);
  margin-bottom: var(--csp-space-6);
  border-bottom: 1px solid var(--border-default-grey);
}

.offre__meta {
  display: flex;
  flex-wrap: wrap;
  gap: var(--csp-space-2) var(--csp-space-4);
  margin: 0;
  padding: 0;
  list-style: none;

  li {
    display: flex;
    align-items: center;
    gap: var(--csp-space-1);
    font-size: var(--csp-font-size-sm);
    color: var(--text-mention-grey);
  }
}

.offre__section {
  margin-bottom: var(--csp-space-6);

  h2 {
    margin: 0 0 var(--csp-space-3);
    font-size: 1.125rem;
    font-weight: var(--csp-font-weight-bold);
    color: var(--text-title-grey);
  }

  p {
    margin: 0;
    line-height: 1.6;
  }
}

.offre__liste {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  margin: 0;
  padding-left: 1.25rem;
  line-height: 1.5;
}

.offre__infos {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: var(--csp-space-4);
  margin: 0;

  @include bp.from(bp.$md) {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  dt {
    margin: 0 0 0.125rem;
    font-size: var(--csp-font-size-xs);
    color: var(--text-mention-grey);
  }

  dd {
    margin: 0;
    font-weight: var(--csp-font-weight-medium);
  }
}
</style>
