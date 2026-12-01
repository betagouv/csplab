<script setup lang="ts">
import type { PointPreparation } from './pont'
import { computed } from 'vue'
import CspBadge from '@/components/base/CspBadge/CspBadge.vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { useNav } from './nav'
import PageAts from './PageAts.vue'
import { points } from './pont'
import { CANAUX_DIFFUSION, dateLongue, db, SITES_PARTENAIRES, SUPPORT_MAITRE } from './store'

// Page « Votre offre est en ligne » (variante « pont », 30/11/2026) : remplace la fenêtre de succès. Elle confirme la
// publication puis ouvre la suite, la préparation du recrutement, en deux points déjà pré-remplis à vérifier (responsable et équipe réunis : retour PO, 01/12/2026).
// Rien n'est obligatoire : « Plus tard » ramène aux offres, le bouton compact du recrutement prend le relais.
const props = defineProps<{ id: string }>()
const { aller } = useNav()
const o = computed(() => db.offres.find(x => x.id === props.id)!)

const horsAts = computed(() => o.value.modeCandidature !== 'ats')
const multidiffusee = computed(() => o.value.canaux.some(c => c !== SUPPORT_MAITRE.id))
const differes = computed(() => SITES_PARTENAIRES.filter(x => x.delaiHeures && o.value.canaux.includes(x.id)))
const sites = computed(() => CANAUX_DIFFUSION
  .filter(c => o.value.canaux.includes(c.id) && !differes.value.some(d => d.id === c.id))
  .map(c => c.nom)
  .join(', '))
const liste = computed(() => points(o.value))
const faits = computed(() => liste.value.filter(p => p.fait).length)

function ouvrir(id: PointPreparation) {
  aller({ nom: 'recrutement', id: o.value.id, vue: id === 'etapes' ? 'etapes' : 'equipe' })
}
</script>

<template>
  <PageAts
    actif="offres"
    titre="Votre offre est en ligne"
    :fil="[{ label: 'Mes offres d\'emploi', to: '/offres' }, { label: o.titre || o.id, to: `/offre/${o.id}` }, { label: 'Publiée' }]"
  >
    <div class="page">
      <section class="confirmation">
        <CspIcon
          name="ri:checkbox-circle-fill"
          :size="32"
          class="confirmation__icone"
        />
        <div class="confirmation__texte">
          <p>
            « {{ o.titre }} » est en ligne sur {{ sites }} jusqu'au {{ dateLongue(o.dateFin) }}.
          </p>
          <p
            v-for="d in differes"
            :key="d.id"
          >
            Publication demandée sur {{ d.nom }} : l'offre y sera en ligne sous {{ d.delaiHeures }} heures.
          </p>
          <p v-if="horsAts">
            Les candidatures sont gérées hors de l'ATS : les candidats postulent {{ o.modeCandidature === 'courriel' ? `par courriel (${o.courrielCandidature})` : 'sur le lien indiqué' }}.
          </p>
        </div>
      </section>

      <!-- Incitation à multidiffuser, reprise telle quelle de la fenêtre de succès (Alice, 30/11/2026) -->
      <div
        v-if="!multidiffusee"
        class="incitation"
      >
        <CspIcon
          name="ri:megaphone-line"
          :size="20"
          class="incitation__icone"
        />
        <div class="incitation__corps">
          <p class="incitation__titre">
            Vous n'avez pas multidiffusé votre offre
          </p>
          <p>
            Il n'est pas trop tard : diffusez-la aussi sur d'autres sites pour toucher plus de candidats.
          </p>
          <CspButton
            label="Multidiffuser l'offre"
            variant="secondary"
            size="sm"
            icon="ri:arrow-right-line"
            @click="aller({ nom: 'offre', id: o.id, section: 'diffusion' })"
          />
        </div>
      </div>

      <section
        v-if="!horsAts"
        class="preparation"
        aria-labelledby="titre-preparation"
      >
        <header class="preparation__entete">
          <div>
            <h2
              id="titre-preparation"
              class="preparation__titre"
            >
              Préparez votre recrutement
            </h2>
            <p class="preparation__intro">
              Un recrutement a été créé : les candidatures y arriveront. Il est déjà prêt à les recevoir ; ajustez-le
              maintenant ou plus tard.
            </p>
          </div>
          <span class="preparation__compte">{{ faits }} sur {{ liste.length }}</span>
        </header>

        <ul class="cartes">
          <li
            v-for="p in liste"
            :key="p.id"
            class="carte"
            :class="{ 'carte--faite': p.fait }"
          >
            <div class="carte__haut">
              <CspIcon
                :name="p.icone"
                :size="20"
                class="carte__icone"
              />
              <CspBadge
                v-if="p.fait"
                label="Fait"
                type="success"
                size="sm"
              />
            </div>
            <h3 class="carte__titre">
              {{ p.titre }}
            </h3>
            <p class="carte__etat">
              {{ p.etat }}
            </p>
            <p class="carte__invitation">
              {{ p.invitation }}
            </p>
            <CspButton
              class="carte__action"
              :label="p.action"
              variant="secondary"
              size="sm"
              icon="ri:arrow-right-line"
              @click="ouvrir(p.id)"
            />
          </li>
        </ul>
      </section>

      <div class="actions">
        <CspButton
          v-if="!horsAts"
          label="Afficher le recrutement"
          icon="ri:arrow-right-line"
          @click="aller({ nom: 'recrutement', id: o.id })"
        />
        <CspButton
          :label="horsAts ? 'Retourner aux offres' : 'Plus tard, retourner aux offres'"
          :variant="horsAts ? 'primary' : 'tertiary-no-outline'"
          @click="aller({ nom: 'offres' })"
        />
      </div>
    </div>
  </PageAts>
</template>

<style scoped lang="scss">
.page {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-6);
  max-width: 60rem;

  p {
    margin: 0;
  }
}

.confirmation {
  display: flex;
  gap: var(--csp-space-3);
  align-items: flex-start;
}

.confirmation__icone {
  flex-shrink: 0;
  color: var(--text-default-success);
}

.confirmation__texte {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--csp-space-2);
  padding-top: var(--csp-space-1);
}

.incitation {
  display: flex;
  gap: var(--csp-space-3);
  padding: var(--csp-space-4);
  border-left: 3px solid var(--border-plain-blue-france);
  background: var(--background-alt-blue-france);
}

.incitation__icone {
  flex-shrink: 0;
  color: var(--text-action-high-blue-france);
}

.incitation__corps {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--csp-space-2);
  font-size: var(--csp-font-size-sm);
}

.incitation__titre {
  font-weight: 700;
}

.preparation {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
  padding: var(--csp-space-6);
  border: 1px solid var(--border-default-grey);
}

.preparation__entete {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: var(--csp-space-4);
}

.preparation__titre {
  margin: 0 0 var(--csp-space-1);
  font-size: 1.25rem;
}

.preparation__intro {
  color: var(--text-mention-grey);
}

.preparation__compte {
  flex-shrink: 0;
  color: var(--text-mention-grey);
  font-size: var(--csp-font-size-sm);
  font-weight: 700;
}

.cartes {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--csp-space-4);
  margin: 0;
  padding: 0;
  list-style: none;

  @media (max-width: 62rem) {
    grid-template-columns: minmax(0, 1fr);
  }
}

.carte {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  padding: var(--csp-space-4);
  background: var(--background-alt-grey);
}

.carte__haut {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.carte__icone {
  color: var(--text-action-high-blue-france);
}

.carte--faite .carte__icone {
  color: var(--text-default-success);
}

.carte__titre {
  margin: 0;
  font-size: 1rem;
}

.carte__etat {
  font-weight: 500;
}

.carte__invitation {
  flex: 1;
  color: var(--text-mention-grey);
  font-size: var(--csp-font-size-sm);
}

.carte__action {
  align-self: flex-start;
  margin-top: var(--csp-space-2);
}

.actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--csp-space-4);
}
</style>
