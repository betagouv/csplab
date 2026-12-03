<script setup lang="ts">
import type { Offre } from './store'
import { computed, ref, useId } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspCheckbox from '@/components/base/CspCheckbox/CspCheckbox.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import ChampsPublication from './ChampsPublication.vue'
import { aujourdhui, dateLongue, dateTri, siteDesactive, SITES_PARTENAIRES, SUPPORT_MAITRE } from './store'

// Partie 3 « Diffusion » (Alice, 27/11/2026 ; renommée et séparée en deux encarts le 03/12/2026) : l'offre est publiée par défaut sur Choisir le Service Public ; on coche
// directement les sites partenaires en plus, sans question oui / non. Les candidatures sont toujours gérées dans l'ATS
// (retour PO, 27/11/2026) ; seules les offres téléversées sont gérées hors ATS : on le rappelle, en lecture seule.
// En lecture (page de l'offre, revue Alice du 27/11/2026) : les mêmes cartes, sans case, avec l'état de publication de chaque site.
const props = defineProps<{ offre: Offre, lecture?: boolean }>()
const o = computed(() => props.offre)
const horsAts = computed(() => o.value.modeCandidature !== 'ats')

function coche(id: string) {
  return o.value.canaux.includes(id)
}
function publication(id: string) {
  return o.value.publications[id]
}
// État affiché d'un site : un site avec un délai (France Travail : 24 h) est « En cours de publication » le jour où la
// publication est demandée, puis « En ligne » (Alice, 30/11/2026).
function etatSite(id: string): { label: string, type: 'success' | 'info' | 'new', note: string } | null {
  const p = publication(id)
  if (!p) {
    return null
  }
  if (p.etat !== 'publiee') {
    return { label: 'Arrêtée', type: 'info', note: `Depuis le ${p.debut} · jusqu'au ${dateLongue(p.fin)}` }
  }
  const delai = SITES_PARTENAIRES.find(s => s.id === id)?.delaiHeures
  if (delai && dateTri(p.debut) >= aujourdhui()) {
    return { label: 'En cours de publication', type: 'new', note: `Publication demandée le ${p.debut} · en ligne sous ${delai} heures` }
  }
  return { label: 'En ligne', type: 'success', note: `Depuis le ${p.debut} · jusqu'au ${dateLongue(p.fin)}` }
}
function basculer(id: string, v: boolean) {
  if (props.lecture) {
    return
  }
  const autres = o.value.canaux.filter(c => c !== id && c !== SUPPORT_MAITRE.id)
  const partenaires = [...autres, ...(v ? [id] : [])]
  o.value.canaux = [SUPPORT_MAITRE.id, ...partenaires]
  o.value.diffusion = partenaires.length ? 'multi' : 'simple'
}
const NOM_MAITRE = SUPPORT_MAITRE.nom

// Sites en accordéon (Alice, 30/11/2026) : case à cocher et nom sur la ligne ; on déplie pour lire le public visé et
// les modalités. Accordéon propre au proto (le kit n'en a pas).
const ouverts = ref<string[]>([])
function deplier(id: string) {
  ouverts.value = ouverts.value.includes(id) ? ouverts.value.filter(x => x !== id) : [...ouverts.value, id]
}
const uid = useId()
// « Tous les sites » retiré (Alice, 01/12/2026) : on coche chaque site.
</script>

<template>
  <div
    v-if="horsAts"
    class="groupe"
  >
    <h3 class="groupe__titre">
      Gestion des candidatures
    </h3>
    <p class="valeur">
      Candidatures gérées hors de l'ATS
      <span class="valeur__note">
        Les candidats postulent {{ o.modeCandidature === 'courriel' ? `par courriel (${o.courrielCandidature})` : `sur ${o.urlCandidature}` }}.
      </span>
    </p>
  </div>

  <!-- Deux encarts (Alice, 03/12/2026) : la publication sur Choisir le Service Public, avec sa date de fin, puis la
       multidiffusion sur les sites partenaires. -->
  <section class="encart">
    <div class="encart__tete">
      <h3 class="groupe__titre">
        {{ NOM_MAITRE }}
      </h3>
      <CspBadge
        v-if="publication('csp')"
        :label="publication('csp')!.etat === 'publiee' ? 'En ligne' : 'Arrêtée'"
        :type="publication('csp')!.etat === 'publiee' ? 'success' : 'info'"
        size="sm"
      />
    </div>
    <p
      v-if="publication('csp')"
      class="intro"
    >
      Depuis le {{ publication('csp')!.debut }} · jusqu'au {{ dateLongue(publication('csp')!.fin) }}
    </p>
    <template v-else>
      <p class="intro">
        L'offre est publiée par défaut sur {{ NOM_MAITRE }}, dès que vous cliquez sur «&nbsp;Publier&nbsp;».
      </p>
      <p
        v-if="lecture"
        class="valeur"
      >
        <span class="valeur__note">Date de fin de publication</span>
        {{ o.dateFin ? dateLongue(o.dateFin) : 'À renseigner' }}
      </p>
      <!-- Une fois l'offre en ligne, la date se change avec « Prolonger ». -->
      <ChampsPublication
        v-else-if="o.etat === 'brouillon'"
        :offre="o"
      />
    </template>
  </section>

  <section class="encart">
    <h3 class="groupe__titre">
      Multidiffusion
    </h3>
    <p
      v-if="!lecture"
      class="intro"
    >
      Facultatif : diffusez aussi l'offre sur d'autres sites.
    </p>
    <fieldset class="sites">
      <legend class="sites__legende">
        Sites partenaires (liste indicative)
      </legend>
      <ul class="accordeon">
        <li
          v-for="s in SITES_PARTENAIRES"
          :key="s.id"
          class="accordeon__item"
          :class="{ 'accordeon__item--coche': coche(s.id) && !siteDesactive(s.id), 'accordeon__item--desactive': siteDesactive(s.id) }"
        >
          <div class="accordeon__ligne">
            <CspCheckbox
              v-if="!lecture"
              :model-value="coche(s.id) && !siteDesactive(s.id)"
              :label="s.nom"
              :disabled="siteDesactive(s.id)"
              @update:model-value="(v?: boolean) => basculer(s.id, Boolean(v))"
            />
            <span
              v-else
              class="accordeon__nom"
            >{{ s.nom }}</span>
            <img
              v-if="s.logo"
              :src="s.logo"
              alt=""
              class="accordeon__logo"
              :class="[`accordeon__logo--${s.id}`, { 'accordeon__logo--desactive': siteDesactive(s.id) }]"
            >
            <!-- Site désactivé par l'organisme (retour PO, 01/12/2026) : la ligne reste, la case est grisée. -->
            <span
              v-if="siteDesactive(s.id)"
              class="accordeon__desactive"
            >
              <CspIcon
                name="ri:lock-line"
                :size="14"
              />
              Désactivé par votre organisme
            </span>
            <span class="accordeon__espace" />
            <span
              v-if="lecture && !siteDesactive(s.id)"
              class="accordeon__etat"
            >
              <CspBadge
                v-if="etatSite(s.id)"
                :label="etatSite(s.id)!.label"
                :type="etatSite(s.id)!.type"
                size="sm"
              />
              <span
                v-else
                class="accordeon__date"
              >{{ coche(s.id) ? 'Publiée à la mise en ligne de l\'offre' : 'Non diffusée' }}</span>
            </span>
            <button
              type="button"
              class="accordeon__bouton"
              :aria-expanded="ouverts.includes(s.id)"
              :aria-controls="`${uid}-${s.id}`"
              :aria-label="`Informations sur ${s.nom}`"
              @click="deplier(s.id)"
            >
              <CspIcon
                :name="ouverts.includes(s.id) ? 'ri:arrow-up-s-line' : 'ri:arrow-down-s-line'"
                :size="20"
              />
            </button>
          </div>
          <div
            v-show="ouverts.includes(s.id)"
            :id="`${uid}-${s.id}`"
            class="accordeon__detail"
          >
            <span class="site__public">
              <CspIcon
                name="ri:group-line"
                :size="14"
              />
              {{ s.detail }}
            </span>
            <span class="site__modalite">
              <CspIcon
                name="ri:information-line"
                :size="14"
              />
              {{ s.modalite }}
            </span>
            <span
              v-if="lecture && etatSite(s.id)"
              class="accordeon__date"
            >{{ etatSite(s.id)!.note }}</span>
          </div>
        </li>
      </ul>
    </fieldset>
  </section>
</template>

<style scoped lang="scss">
.groupe {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
  max-width: 60rem;

  & + & {
    margin-top: var(--csp-space-3);
    padding-top: var(--csp-space-6);
    border-top: 1px solid var(--border-default-grey);
  }
}

.groupe__titre {
  margin: 0;
  font-size: 1.125rem;
  font-weight: var(--csp-font-weight-bold);
  line-height: 1.4;
  color: var(--text-title-grey);
}

.groupe__desc {
  margin: calc(-1 * var(--csp-space-2)) 0 0;
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.valeur {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-1);
  margin: 0;
  font-size: var(--csp-font-size-sm);
}

.valeur__note {
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.sites {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-3);
  margin: 0;
  padding: 0;
  border: 0;
}

.sites__legende {
  margin-bottom: var(--csp-space-2);
  font-size: var(--csp-font-size-sm);
  font-weight: var(--csp-font-weight-bold);
}

.accordeon {
  margin: 0;
  padding: 0;
  border: 1px solid var(--border-default-grey);
  list-style: none;
}

.accordeon__item {
  & + & {
    border-top: 1px solid var(--border-default-grey);
  }

  &--coche {
    background: var(--background-alt-blue-france);
  }
}

.accordeon__ligne {
  display: flex;
  align-items: center;
  gap: var(--csp-space-3);
  min-height: 3rem;
  padding: var(--csp-space-1) var(--csp-space-2) var(--csp-space-1) var(--csp-space-4);
}

.accordeon__nom {
  font-weight: 700;
}

.accordeon__espace {
  flex: 1;
}

.accordeon__bouton {
  display: inline-grid;
  place-items: center;
  width: 2.25rem;
  height: 2.25rem;
  border: 0;
  border-radius: 0.25rem;
  background: none;
  color: var(--text-action-high-blue-france);
  cursor: pointer;

  &:hover {
    background: var(--background-default-grey-hover);
  }

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 2px;
  }
}

.accordeon__detail {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--csp-space-2);
  padding: 0 var(--csp-space-4) var(--csp-space-4) calc(var(--csp-space-4) + 1.75rem);
}

.accordeon__date {
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.accordeon__logo {
  height: 1.5rem;
  width: auto;
}

// Le logo LinkedIn, tout en largeur, est réduit pour avoir le même poids visuel que celui de France Travail (Alice).
.accordeon__logo--linkedin {
  height: 0.875rem;
}

.accordeon__logo--desactive {
  opacity: 0.4;
  filter: grayscale(1);
}

.accordeon__desactive {
  display: inline-flex;
  align-items: center;
  gap: var(--csp-space-1);
  font-size: var(--csp-font-size-xs);
  color: var(--text-mention-grey);
}

.accordeon__item--desactive .accordeon__nom {
  color: var(--text-disabled-grey);
}

.site__public,
.site__modalite {
  display: flex;
  align-items: flex-start;
  gap: 4px;

  :deep(svg),
  .csp-icon {
    flex-shrink: 0;
    margin-top: 2px;
  }
}

.site__public {
  font-size: var(--csp-font-size-sm);
  color: var(--text-default-grey);
}

.site__modalite {
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.encart {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
  padding: var(--csp-space-6);
  border: 1px solid var(--border-default-grey);
  background: var(--background-default-grey);
}

.encart__tete {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-3);
}

.intro {
  margin: 0;
  font-size: var(--csp-font-size-sm);
}
</style>
