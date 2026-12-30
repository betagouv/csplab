<script setup lang="ts">
import { ref } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'

// Liste de liens en lignes, sur téléphone (Alice, 30/12/2026) : un seul menu, celui du bas ; le
// reste du site est rangé dans « Rechercher des offres » (rubriques) et dans « Profil » (liens de
// service). Les liens ne mènent nulle part dans le prototype, sauf ceux qui émettent `choisir`.
export interface LienListe {
  id: string
  label: string
  icon: string
  externe?: boolean
  // Sous-entrées : le lien se déplie au lieu de mener ailleurs (« Découvrir le service public »,
  // Alice 30/12/2026, comme le menu de l'en-tête sur ordinateur).
  enfants?: { id: string, label: string }[]
}

// `titreMasque` : titre lu seulement par les lecteurs d'écran (menu burger, déjà titré).
// `sousMenusOuverts` (Alice, 30/12/2026, menu burger) : les sous-entrées sont toujours visibles
// sous un intitulé de groupe, sans flèche qui se déplie ; seuls les liens ont une flèche.
defineProps<{ titre: string, liens: LienListe[], titreMasque?: boolean, sousMenusOuverts?: boolean }>()
const emit = defineEmits<{ choisir: [id: string] }>()

const ouverts = ref<string[]>([])

function cliquer(lien: LienListe) {
  if (!lien.enfants) {
    emit('choisir', lien.id)
    return
  }
  ouverts.value = ouverts.value.includes(lien.id)
    ? ouverts.value.filter(id => id !== lien.id)
    : [...ouverts.value, lien.id]
}
</script>

<template>
  <nav
    class="liste-liens"
    :aria-label="titre"
  >
    <h2
      class="liste-liens__titre"
      :class="{ 'sr-only': titreMasque }"
    >
      {{ titre }}
    </h2>
    <ul class="liste-liens__liste">
      <li
        v-for="lien in liens"
        :key="lien.id"
      >
        <p
          v-if="lien.enfants && sousMenusOuverts"
          class="liste-liens__groupe"
        >
          <CspIcon
            :name="lien.icon"
            :size="20"
            class="liste-liens__icone"
          />
          {{ lien.label }}
        </p>
        <button
          v-else
          type="button"
          class="liste-liens__lien"
          :aria-expanded="lien.enfants ? ouverts.includes(lien.id) : undefined"
          @click="cliquer(lien)"
        >
          <CspIcon
            :name="lien.icon"
            :size="20"
            class="liste-liens__icone"
          />
          <span class="liste-liens__libelle">{{ lien.label }}</span>
          <CspIcon
            :name="lien.enfants
              ? (ouverts.includes(lien.id) ? 'ri:arrow-up-s-line' : 'ri:arrow-down-s-line')
              : lien.externe ? 'ri:external-link-line' : 'ri:arrow-right-s-line'"
            :size="20"
          />
        </button>
        <ul
          v-if="lien.enfants && (sousMenusOuverts || ouverts.includes(lien.id))"
          class="liste-liens__enfants"
        >
          <li
            v-for="enfant in lien.enfants"
            :key="enfant.id"
          >
            <button
              type="button"
              class="liste-liens__lien liste-liens__enfant"
              @click="emit('choisir', enfant.id)"
            >
              <span class="liste-liens__libelle">{{ enfant.label }}</span>
              <CspIcon
                name="ri:arrow-right-s-line"
                :size="20"
              />
            </button>
          </li>
        </ul>
      </li>
    </ul>
  </nav>
</template>

<style scoped lang="scss">
.liste-liens {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
}

.liste-liens__titre {
  margin: 0;
  font-size: var(--csp-font-size-lg);
  font-weight: var(--csp-font-weight-bold);
  line-height: 1.75rem;
  color: var(--text-title-grey);
}

.liste-liens__liste {
  margin: 0;
  padding: 0;
  list-style: none;

  li + li {
    border-top: 1px solid var(--border-default-grey);
  }
}

.liste-liens__lien {
  display: flex;
  gap: var(--csp-space-3);
  align-items: center;
  width: 100%;
  padding: var(--csp-space-3) 0;
  border: none;
  background: none;
  font: inherit;
  font-size: var(--csp-font-size-md);
  text-align: left;
  color: var(--text-default-grey);
  cursor: pointer;

  &:focus-visible {
    outline: var(--focus-ring);
    outline-offset: var(--csp-focus-ring-offset);
  }
}

.liste-liens__groupe {
  display: flex;
  gap: var(--csp-space-3);
  align-items: center;
  margin: 0;
  padding: var(--csp-space-3) 0 var(--csp-space-1);
  font-size: var(--csp-font-size-md);
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-title-grey);
}

.liste-liens__enfants {
  margin: 0;
  padding: 0 0 var(--csp-space-2) var(--csp-space-8);
  list-style: none;
}

.liste-liens__enfant {
  padding: var(--csp-space-2) 0;
  font-size: var(--csp-font-size-base);
}

.liste-liens__icone {
  color: var(--text-action-high-blue-france);
}

.liste-liens__libelle {
  flex: 1;
}
</style>
