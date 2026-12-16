<script setup lang="ts">
import type { GroupeOffre, PartieOffre } from './etapes'
import type { Offre } from './store'
import { computed, inject } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { avancementEtape, champsObligatoires } from './aide'
import { ETAPES_OFFRE, GROUPES } from './etapes'
import { NAV_ALLEGEE } from './nav'
import TexteEtoile from './TexteEtoile.vue'

// Les étapes de l'offre, regroupées par partie, avec ce qui reste à remplir dans chacune. Sert au formulaire de création
// et à la page d'une offre en préparation (retour PO, 27/11/2026 : le même avancement que dans le formulaire).
// `seule` : n'afficher qu'une partie, sans « Partie N » (page de l'offre, Alice, 27/11/2026).
// `apercu` : dernière étape « Aperçu et publication », hors des parties (formulaire de création, Alice, 10/12/2026).
const props = defineProps<{ offre: Offre, active?: PartieOffre, groupe?: GroupeOffre, seule?: GroupeOffre, apercu?: { n: number, actif: boolean } }>()
const emit = defineEmits<{ choisir: [id: PartieOffre, n: number], apercu: [] }>()

// Version allégée, à tester (Alice, 10/12/2026) : sans « Partie N », une ligne par étape ; l'état passe à droite
// (coche verte, nombre de champs obligatoires restants, alerte), « Facultatif » n'est plus écrit.
const allegee = inject(NAV_ALLEGEE, false)
const champs = computed(() => champsObligatoires(props.offre))
// Candidatures hors ATS : ni documents ni questions à demander (Alice, 16/12/2026).
function avancement(e: { id: PartieOffre, total: number, reste: number, invalides: number }) {
  return props.offre.modeCandidature !== 'ats' && ['documents', 'formulaire'].includes(e.id) ? 'Rien à remplir' : avancementEtape(e.total, e.reste, e.invalides)
}
function etat(id: string) {
  const c = champs.value.filter(x => x.partie === id)
  return { total: c.length, reste: c.filter(x => !x.ok).length, invalides: c.filter(x => x.invalide).length }
}
const groupes = computed(() => GROUPES.map((g, gi) => ({
  ...g,
  n: gi + 1,
  etapes: ETAPES_OFFRE.map((e, i) => ({ ...e, n: i + 1, ...etat(e.id) })).filter(e => e.groupe === g.id),
})).filter(g => !props.seule || g.id === props.seule))
</script>

<template>
  <nav
    class="etapes"
    :class="{ 'etapes--allegee': allegee }"
    aria-label="Étapes du formulaire"
  >
    <div
      v-for="g in groupes"
      :key="g.id"
      class="partie"
      :class="{ 'partie--active': g.id === groupe }"
    >
      <p class="partie__titre">
        <span
          v-if="!seule && !allegee"
          class="partie__num"
        >Partie {{ g.n }}</span>
        {{ g.titre }}
      </p>
      <ol>
        <li
          v-for="e in g.etapes"
          :key="e.id"
        >
          <button
            type="button"
            class="etape"
            :class="{ 'etape--active': active === e.id }"
            :aria-current="active === e.id ? 'step' : undefined"
            @click="emit('choisir', e.id, e.n)"
          >
            <template v-if="allegee">
              <span class="etape__num">{{ e.n }}</span>
              <span class="etape__titre">{{ e.titre }}</span>
              <span class="sr-only">, {{ avancement(e).replace('*', '') }}</span>
              <CspIcon
                v-if="e.invalides"
                class="etape__etat etape__etat--erreur"
                name="ri:error-warning-fill"
                :size="16"
              />
              <CspIcon
                v-else-if="e.total && !e.reste"
                class="etape__etat etape__etat--ok"
                name="ri:checkbox-circle-fill"
                :size="16"
              />
              <span
                v-else-if="e.reste"
                class="etape__compte"
                aria-hidden="true"
                :title="`${e.reste} champ${e.reste > 1 ? 's' : ''} obligatoire${e.reste > 1 ? 's' : ''} à remplir`"
              >{{ e.reste }}</span>
            </template>
            <template v-else>
              <span class="etape__num">{{ e.n }}</span>
              <span class="etape__corps">
                <span class="etape__titre">{{ e.titre }}</span>
                <span
                  class="etape__reste"
                  :class="{ 'etape__reste--ok': e.total && !e.reste, 'etape__reste--erreur': e.invalides }"
                >
                  <CspIcon
                    v-if="e.total && !e.reste"
                    name="ri:checkbox-circle-fill"
                    :size="14"
                  />
                  <CspIcon
                    v-else-if="e.invalides"
                    name="ri:error-warning-fill"
                    :size="14"
                  />
                  <TexteEtoile :texte="avancement(e)" />
                </span>
              </span>
            </template>
          </button>
        </li>
      </ol>
    </div>
    <div
      v-if="apercu"
      class="partie partie--fin"
      :class="{ 'partie--active': apercu.actif }"
    >
      <!-- Même présentation que les autres parties (Alice, 10/12/2026) -->
      <p
        v-if="!allegee"
        class="partie__titre"
      >
        <span class="partie__num">Partie {{ GROUPES.length + 1 }}</span>
        Vérification avant publication
      </p>
      <ol>
        <li>
          <button
            type="button"
            class="etape"
            :class="{ 'etape--active': apercu.actif }"
            :aria-current="apercu.actif ? 'step' : undefined"
            @click="emit('apercu')"
          >
            <span class="etape__num">{{ apercu.n }}</span>
            <span
              v-if="allegee"
              class="etape__titre"
            >Aperçu et publication</span>
            <span
              v-else
              class="etape__corps"
            >
              <span class="etape__titre">Aperçu et publication</span>
              <span class="etape__reste">Relire l'offre avant de la publier</span>
            </span>
          </button>
        </li>
      </ol>
    </div>
  </nav>
</template>

<style scoped lang="scss">
.etapes {
  position: sticky;
  top: var(--csp-space-4);
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-5);

  // Écran étroit (retour Alice) : les parties côte à côte, au-dessus du formulaire, sans rester collées en haut.
  @media (width <= 64rem) {
    position: static;
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: var(--csp-space-6);
  }
}

.partie {
  ol {
    display: flex;
    flex-direction: column;
    gap: 2px;
    margin: var(--csp-space-2) 0 0;
    padding: 0 0 0 var(--csp-space-3);
    border-left: 2px solid var(--border-default-grey);
    list-style: none;
  }

  &--active ol {
    border-left-color: var(--border-plain-blue-france);
  }
}

.partie__titre {
  margin: 0;
  font-weight: 700;
  font-size: var(--csp-font-size-sm);
  line-height: 1.3;
  color: var(--text-title-grey);
}

.partie__num {
  display: block;
  font-weight: 400;
  font-size: var(--csp-font-size-xs);
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--text-mention-grey);
}

.etape {
  display: flex;
  align-items: center;
  gap: var(--csp-space-2);
  width: 100%;
  padding: var(--csp-space-2);
  border: 0;
  background: none;
  font: inherit;
  font-size: var(--csp-font-size-sm);
  color: var(--text-default-grey);
  text-align: left;
  cursor: pointer;

  &:hover {
    background: var(--background-default-grey-hover);
  }

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 2px;
  }
}

.etape--active {
  background: var(--background-alt-blue-france);
  font-weight: 700;
  color: var(--text-action-high-blue-france);
}

.etape__num {
  display: inline-grid;
  flex-shrink: 0;
  place-items: center;
  width: 1.5rem;
  height: 1.5rem;
  border-radius: 50%;
  background: var(--background-contrast-grey);
  font-size: var(--csp-font-size-xs);
  font-weight: 700;
}

.etape--active .etape__num {
  background: var(--background-action-high-blue-france);
  color: var(--text-inverted-blue-france);
}

.etape__corps {
  display: flex;
  flex: 1;
  flex-direction: column;
  min-width: 0;
}

.etape__reste {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-weight: 400;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);

  &--ok {
    color: var(--text-default-success);
  }

  &--erreur {
    color: var(--text-default-error);
  }
}
.etapes--allegee {
  gap: var(--csp-space-4);

  .partie ol {
    gap: 0;
    margin-top: var(--csp-space-1);
  }

  // La dernière étape, seule : un trait au-dessus au lieu d'un titre de partie.
  .partie--fin {
    padding-top: var(--csp-space-3);
    border-top: 1px solid var(--border-default-grey);
  }

  .etape {
    padding: 6px var(--csp-space-2);
  }

  .etape__num {
    width: auto;
    height: auto;
    min-width: 1rem;
    background: none;
    font-weight: 400;
    color: var(--text-mention-grey);
  }

  .etape--active .etape__num {
    background: none;
    font-weight: 700;
    color: var(--text-action-high-blue-france);
  }

  .etape__titre {
    flex: 1;
    min-width: 0;
  }
}

.etape__etat {
  flex-shrink: 0;

  &--ok {
    color: var(--text-default-success);
  }

  &--erreur {
    color: var(--text-default-error);
  }
}

.etape__compte {
  flex-shrink: 0;
  min-width: 1.25rem;
  padding: 0 var(--csp-space-1);
  border-radius: 1rem;
  background: var(--background-contrast-grey);
  font-size: var(--csp-font-size-xs);
  font-weight: 700;
  line-height: 1.25rem;
  text-align: center;
  color: var(--text-default-grey);
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
}
</style>
