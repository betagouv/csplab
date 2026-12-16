<script setup lang="ts">
import type { PartieOffre } from './etapes'
import type { Offre } from './store'
import { computed } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { useDemande } from './demande'
import { peutCreer } from './store'

// « Ce que les valideurs examinent » : les informations du socle, remplies ou non, avec leur valeur et un lien vers le
// champ. La même liste dans le panneau du formulaire et dans l'onglet « Autorisation de recrutement » (Alice, 16/12/2026).
const props = defineProps<{ offre: Offre, titre?: string }>()
const emit = defineEmits<{ aller: [partie: PartieOffre, label: string] }>()
const o = computed(() => props.offre)
const { aDemander, champs, remplis, complet } = useDemande(o)
const avecAgent = computed(() => ['Remplacement', 'Renouvellement'].includes(o.value.motifRecrutement))
const action = (c: { corriger: boolean, ok: boolean }) => (c.corriger ? 'Corriger' : c.ok ? 'Modifier' : 'Remplir')
</script>

<template>
  <section aria-labelledby="champs-demande">
    <div class="tete">
      <h3
        id="champs-demande"
        class="titre"
      >
        {{ titre ?? 'Ce que les valideurs examinent' }}
      </h3>
      <span
        v-if="aDemander"
        class="compte"
        :class="{ 'compte--ok': complet }"
      >{{ remplis }} / {{ champs.length }} remplis</span>
    </div>
    <div
      v-if="aDemander"
      class="jauge"
      aria-hidden="true"
    >
      <span
        class="jauge__plein"
        :class="{ 'jauge__plein--ok': complet }"
        :style="{ width: `${(remplis / champs.length) * 100}%` }"
      />
    </div>
    <ul class="champs">
      <li
        v-for="c in champs"
        :key="c.label"
        class="champ-demande"
      >
        <CspIcon
          v-if="aDemander"
          class="icone"
          :class="c.corriger ? 'icone--corriger' : c.ok ? 'icone--ok' : 'icone--manque'"
          :name="c.corriger ? 'ri:error-warning-fill' : c.ok ? 'ri:checkbox-circle-fill' : 'ri:checkbox-blank-circle-line'"
          :size="16"
        />
        <span class="texte">
          <span class="label">{{ c.label }}</span>
          <span
            class="valeur"
            :class="{ 'valeur--vide': !c.valeur }"
          >{{ c.valeur || `À remplir · étape « ${c.etape} »` }}</span>
          <span
            v-if="c.correction"
            class="correction"
            :class="{ 'correction--faite': c.correction.fait }"
          >{{ c.correction.fait ? 'Corrigé' : 'À corriger' }}<template v-if="c.correction.commentaire"> : « {{ c.correction.commentaire }} »</template></span>
        </span>
        <button
          v-if="aDemander && peutCreer()"
          type="button"
          class="lien"
          :aria-label="`${action(c)} : ${c.label}`"
          @click="emit('aller', c.partie, c.label)"
        >
          {{ action(c) }}
        </button>
      </li>
      <li
        v-if="avecAgent"
        class="champ-demande"
        :class="{ 'champ-demande--retrait': aDemander }"
      >
        <span class="texte">
          <span class="label">Agent remplacé · motif de départ</span>
          <span class="valeur">{{ [o.agentRemplace, o.motifDepart].filter(Boolean).join(' · ') || 'Facultatif, non renseigné' }}</span>
        </span>
        <button
          v-if="aDemander && peutCreer()"
          type="button"
          class="lien"
          aria-label="Agent remplacé et motif de départ"
          @click="emit('aller', 'cadre', 'Agent remplacé ou renouvelé')"
        >
          {{ o.agentRemplace ? 'Modifier' : 'Remplir' }}
        </button>
      </li>
    </ul>
  </section>
</template>

<style scoped lang="scss">
.tete {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: var(--csp-space-3);
}

.titre {
  margin: 0 0 var(--csp-space-3);
  font-size: 1rem;
}

.compte {
  font-size: var(--csp-font-size-xs);
  font-weight: 700;
  color: var(--text-mention-grey);

  &--ok {
    color: var(--text-default-success);
  }
}

.jauge {
  height: 4px;
  margin-bottom: var(--csp-space-2);
  background: var(--background-contrast-grey);
}

.jauge__plein {
  display: block;
  height: 100%;
  background: var(--background-action-high-blue-france);

  &--ok {
    background: var(--border-plain-success);
  }
}

.champs {
  display: flex;
  flex-direction: column;
  margin: 0;
  padding: 0;
  list-style: none;
}

.champ-demande {
  display: flex;
  align-items: flex-start;
  gap: var(--csp-space-2);
  padding: var(--csp-space-3) 0;
  border-top: 1px solid var(--border-default-grey);
  font-size: var(--csp-font-size-sm);

  &--retrait {
    padding-left: var(--csp-space-6);
  }
}

.icone {
  flex-shrink: 0;
  margin-top: 2px;

  &--ok {
    color: var(--text-default-success);
  }

  &--manque {
    color: var(--text-mention-grey);
  }

  &--corriger {
    color: var(--text-default-error);
  }
}

.texte {
  display: flex;
  flex: 1;
  flex-direction: column;
  min-width: 0;
}

.label {
  font-weight: 700;
}

.valeur {
  overflow-wrap: anywhere;

  &--vide {
    font-style: italic;
    color: var(--text-mention-grey);
  }
}

.correction {
  color: var(--text-default-error);

  &--faite {
    color: var(--text-default-success);
  }
}

.lien {
  flex-shrink: 0;
  padding: 0;
  border: 0;
  background: none;
  font: inherit;
  color: var(--text-action-high-blue-france);
  text-decoration: underline;
  cursor: pointer;

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 2px;
  }
}
</style>
