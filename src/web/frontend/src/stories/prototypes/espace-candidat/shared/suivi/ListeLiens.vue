<script setup lang="ts">
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'

// Liste de liens en lignes, sur téléphone (Alice, 30/12/2026) : un seul menu, celui du bas ; le
// reste du site est rangé dans « Rechercher des offres » (rubriques) et dans « Profil » (liens de
// service). Les liens ne mènent nulle part dans le prototype, sauf ceux qui émettent `choisir`.
export interface LienListe {
  id: string
  label: string
  icon: string
  externe?: boolean
}

defineProps<{ titre: string, liens: LienListe[] }>()
const emit = defineEmits<{ choisir: [id: string] }>()
</script>

<template>
  <nav
    class="liste-liens"
    :aria-label="titre"
  >
    <h2 class="liste-liens__titre">
      {{ titre }}
    </h2>
    <ul class="liste-liens__liste">
      <li
        v-for="lien in liens"
        :key="lien.id"
      >
        <button
          type="button"
          class="liste-liens__lien"
          @click="emit('choisir', lien.id)"
        >
          <CspIcon
            :name="lien.icon"
            :size="20"
            class="liste-liens__icone"
          />
          <span class="liste-liens__libelle">{{ lien.label }}</span>
          <CspIcon
            :name="lien.externe ? 'ri:external-link-line' : 'ri:arrow-right-s-line'"
            :size="20"
          />
        </button>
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

.liste-liens__icone {
  color: var(--text-action-high-blue-france);
}

.liste-liens__libelle {
  flex: 1;
}
</style>
