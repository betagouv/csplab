<script setup lang="ts">
import type { Offre } from './store'
import { computed } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { ordreEtapes } from './etapes'
import { avecDateVacance, niveauCompetence, PIECES, teletravailOuiNon, titreAffiche } from './store'
import TexteRiche from './TexteRiche.vue'

// Aperçu de l'annonce côté candidat. Il n'affiche que le contenu éditorial de l'offre :
// la fiche de poste et les informations administratives n'y apparaissent pas telles quelles.
const props = defineProps<{ offre: Offre, organisme?: string }>()

const dateFr = (iso: string) => (iso ? new Date(iso).toLocaleDateString('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' }) : '')
const pieces = computed(() => PIECES.filter(p => props.offre.pieces[p.id] !== 'non').map(p => `${p.label}${props.offre.pieces[p.id] === 'facultatif' ? ' (facultatif)' : ''}`))
const etiquettes = computed(() => [
  Number(props.offre.nbPostes) > 1 ? `${props.offre.nbPostes} postes à pourvoir` : '',
  props.offre.ouvertA.includes('titulaire') ? props.offre.remuneration : '',
].filter(Boolean))
</script>

<template>
  <article
    class="apercu"
    aria-label="Aperçu candidat"
  >
    <p class="apercu__flag">
      <CspIcon
        name="ri:eye-line"
        :size="12"
      />
      Aperçu candidat — mise en page indicative
    </p>
    <p class="apercu__org">
      {{ organisme ?? 'DREAL Occitanie' }}
    </p>
    <h2 class="apercu__titre">
      {{ titreAffiche(offre.titre) || 'Titre de l\'offre' }}
    </h2>
    <p class="apercu__meta">
      <span v-if="offre.lieu"><CspIcon
        name="ri:map-pin-line"
        :size="14"
      />{{ offre.lieu }}{{ offre.sansLieuFixe ? ' · Poste itinérant' : '' }}</span>
      <!-- Date limite de candidature = date de fin de publication (Alice, 30/11/2026) -->
      <span><CspIcon
        name="ri:calendar-line"
        :size="14"
      />Date limite de candidature : {{ offre.dateFin ? dateFr(offre.dateFin) : 'à renseigner' }}</span>
    </p>
    <ul
      v-if="etiquettes.length"
      class="apercu__tags"
    >
      <li
        v-for="e in etiquettes"
        :key="e"
      >
        {{ e }}
      </li>
    </ul>

    <!-- Parcours 2 : descriptif du service retiré, il n'est plus affiché (Alice, 10/12/2026) -->
    <div
      v-if="offre.presentation && ordreEtapes.valeur === 'entonnoir'"
      class="apercu__intro"
    >
      <TexteRiche :texte="offre.presentation" />
    </div>

    <section v-if="offre.missions">
      <h3>Vos missions</h3>
      <TexteRiche :texte="offre.missions" />
    </section>
    <p
      v-else
      class="apercu__manque"
    >
      Missions — à rédiger
    </p>

    <section v-if="offre.profil || offre.competences.length">
      <h3>Votre profil</h3>
      <TexteRiche
        v-if="offre.profil"
        :texte="offre.profil"
      />
      <p>
        {{ [offre.niveauExperience, offre.niveauEtudes, offre.diplomeEtat ? `Diplôme d'État requis : ${offre.diplomeEtat}` : 'Pas de diplôme d\'État requis', offre.specialisation && `Spécialisation : ${offre.specialisation}`, offre.langues && `Langues : ${offre.langues}`].filter(Boolean).join(' · ') }}
      </p>
      <template v-if="offre.competences.length">
        <p class="apercu__sous">
          Compétences
        </p>
        <ul>
          <li
            v-for="c in offre.competences"
            :key="c"
          >
            {{ c }}<template v-if="offre.niveauxCompetences?.[c]">
              — {{ niveauCompetence(offre.niveauxCompetences[c])?.toLowerCase() }}
            </template>
          </li>
        </ul>
      </template>
    </section>

    <section>
      <h3>Conditions</h3>
      <p>
        Poste {{ offre.categorie ? `de catégorie ${offre.categorie} ` : '' }}ouvert aux {{ offre.ouvertA.map(x => (x === 'titulaire' ? 'fonctionnaires' : 'contractuels')).join(' et ') || '-' }}<template v-if="offre.statutPoste">
          · {{ offre.statutPoste.toLowerCase() }}
        </template><template v-if="offre.tempsTravail">
          · {{ { complet: 'temps complet', non_complet: 'temps non complet', incomplet: 'temps incomplet' }[offre.tempsTravail] }}
        </template>
      </p>
      <!-- Date de vacance, utile au candidat (retours tests, 09/12/2026) -->
      <p v-if="avecDateVacance(offre) && (offre.dateVacance || offre.dateVacanceInconnue)">
        Date de prise de poste : {{ offre.dateVacance ? `à partir du ${dateFr(offre.dateVacance)}` : 'à définir' }}
      </p>
      <!-- Oui, Non ou Non renseigné, affichés tels quels (Alice, 16/12/2026, ticket 2961) -->
      <p>Télétravail : {{ teletravailOuiNon(offre.teletravail) || 'Non renseigné' }}</p>
      <p>Management : {{ offre.management || 'Non renseigné' }}</p>
      <TexteRiche
        v-if="offre.conditions"
        :texte="offre.conditions"
      />
      <!-- Corps et grade vides : rien n'est affiché (retours tests, 09/12/2026) -->
      <p v-if="offre.corps || offre.grade">
        {{ [offre.corps && `Corps : ${offre.corps}`, offre.grade && `Grade : ${offre.grade}`].filter(Boolean).join(' · ') }}
      </p>
      <p v-if="offre.remuneration && offre.ouvertA.includes('titulaire')">
        Rémunération des fonctionnaires : {{ offre.remuneration }}
      </p>
      <p v-if="offre.remunerationContractuels && offre.ouvertA.includes('contractuel')">
        Rémunération des contractuels : {{ offre.remunerationContractuels }}<template v-if="offre.natureContrat">
          ({{ offre.natureContrat }})
        </template>
      </p>
      <TexteRiche
        v-if="offre.infosComplementaires"
        :texte="offre.infosComplementaires"
      />
    </section>

    <section>
      <h3>Pour candidater</h3>
      <!-- Rappel de la date limite, au moment de postuler (Alice, 30/11/2026) -->
      <p>
        Date limite de candidature : <strong>{{ offre.dateFin ? dateFr(offre.dateFin) : 'à renseigner' }}</strong>.
      </p>
      <!-- Selon le mode de candidature (Alice, 16/12/2026) -->
      <p v-if="offre.modeCandidature === 'courriel'">
        Envoyez votre candidature par courriel à : <strong>{{ offre.courrielCandidature || 'adresse à renseigner' }}</strong>.
      </p>
      <p v-else-if="offre.modeCandidature === 'externe'">
        Déposez votre candidature sur : <strong>{{ offre.urlCandidature || 'lien à renseigner' }}</strong>
      </p>
      <p v-else-if="pieces.length">
        Pièces demandées : {{ pieces.join(', ') }}.
      </p>
    </section>

    <div class="apercu__cta">
      <span class="apercu__btn">Je candidate</span>
      <small>Bouton inactif dans l'aperçu</small>
    </div>
  </article>
</template>

<style scoped lang="scss">
.apercu {
  padding: var(--csp-space-6);
  border: 1px solid var(--border-default-grey);
  background: var(--background-default-grey);
  line-height: var(--csp-line-height-relaxed);

  h3 {
    margin: var(--csp-space-5) 0 var(--csp-space-2);
    font-size: var(--csp-font-size-md);
  }

  p,
  ul,
  :deep(p),
  :deep(ul),
  :deep(ol) {
    margin: 0 0 var(--csp-space-2);
  }

  ul,
  :deep(ul) {
    padding-left: var(--csp-space-6);
    list-style: disc;
  }

  // Listes numérotées des champs longs (éditeur de texte, Alice, 10/12/2026).
  :deep(ol) {
    padding-left: var(--csp-space-6);
    list-style: decimal;
  }
}

.apercu__flag {
  display: inline-flex;
  align-items: center;
  gap: var(--csp-space-1);
  margin-bottom: var(--csp-space-4) !important;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.apercu__org {
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
  margin: 0 !important;
}

.apercu__titre {
  margin: var(--csp-space-1) 0 var(--csp-space-2);
  font-size: var(--csp-font-size-xl);
  line-height: var(--csp-line-height-tight);
}

.apercu__meta {
  display: flex;
  flex-wrap: wrap;
  gap: var(--csp-space-4);
  font-size: var(--csp-font-size-sm);

  span {
    display: inline-flex;
    align-items: center;
    gap: var(--csp-space-1);
  }
}

.apercu__tags {
  display: flex;
  flex-wrap: wrap;
  gap: var(--csp-space-2);
  padding: 0 !important;
  list-style: none !important;

  li {
    padding: 0 var(--csp-space-2);
    border-radius: 1rem;
    background: var(--background-contrast-grey);
    font-size: var(--csp-font-size-xs);
  }
}

.apercu__intro {
  margin-top: var(--csp-space-4) !important;
  font-size: var(--csp-font-size-md);
}

.apercu__sous {
  font-size: var(--csp-font-size-sm);
  font-weight: var(--csp-font-weight-bold);
}

.apercu__manque {
  margin-top: var(--csp-space-4) !important;
  padding: var(--csp-space-3);
  border: 1px dashed var(--border-default-grey);
  font-style: italic;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.apercu__cta {
  display: flex;
  align-items: center;
  gap: var(--csp-space-3);
  margin-top: var(--csp-space-6);

  small {
    font-size: var(--csp-font-size-xs);
    color: var(--text-mention-grey);
  }
}

.apercu__btn {
  padding: var(--csp-space-2) var(--csp-space-4);
  background: var(--background-action-high-blue-france);
  color: var(--text-inverted-blue-france);
  opacity: 0.6;
}
</style>
