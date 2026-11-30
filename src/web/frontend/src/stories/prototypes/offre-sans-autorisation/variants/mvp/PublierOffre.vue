<script setup lang="ts">
import { computed, ref } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import Panel from '../../shared/Panel.vue'
import { manquesAnnonce, manquesDates } from './aide'
import ApercuCandidat from './ApercuCandidat.vue'
import ChampsPublication from './ChampsPublication.vue'
import { useNav } from './nav'
import PageAts from './PageAts.vue'
import { pontActif } from './pont'
import { CANAUX_DIFFUSION, dateLongue, db, publier, sauvegarder, SITES_PARTENAIRES, SUPPORT_MAITRE, UTILISATEUR } from './store'

// Parcours de publication (retour Alice du 25/11/2026) : l'annonce telle que la verra le candidat, puis
// « Valider la publication ». Une fenêtre annonce le succès et propose d'afficher le recrutement créé par la
// publication, ou de retourner aux offres. Exigé : champs obligatoires remplis et date de fin.
const props = defineProps<{ id: string }>()
const { aller } = useNav()
const o = computed(() => db.offres.find(x => x.id === props.id)!)

const manques = computed(() => manquesAnnonce(o.value))
const tentative = ref(false)
const peutPublier = computed(() => db.organisme.agents.find(a => a.nom === UTILISATEUR)?.publier)
const succes = ref(false)
const horsAts = computed(() => o.value.modeCandidature !== 'ats')
const multidiffusee = computed(() => o.value.canaux.some(c => c !== SUPPORT_MAITRE.id))
const choisis = computed(() => CANAUX_DIFFUSION.filter(c => o.value.canaux.includes(c.id)))
// Sites avec un délai (France Travail : 24 h) : annoncés à part, ils ne sont pas encore en ligne (Alice, 30/11/2026).
const differes = computed(() => SITES_PARTENAIRES.filter(x => x.delaiHeures && o.value.canaux.includes(x.id)))
const sites = computed(() => choisis.value.filter(c => !differes.value.some(d => d.id === c.id)).map(c => c.nom).join(', '))
// Retour au formulaire : la page de création pour un brouillon, la page de l'offre sinon.
const retour = computed(() => (o.value.etat === 'brouillon' && o.value.historique.length < 2
  ? { nom: 'rediger' as const, id: o.value.id }
  : { nom: 'offre' as const, id: o.value.id }))

function valider() {
  tentative.value = true
  if (manques.value.length || manquesDates(o.value).length || !peutPublier.value) {
    return
  }
  // Sites choisis dans la partie 3 « Diffusion » (revue UI équipe, 27/11/2026).
  const partenaires = o.value.canaux.filter(c => c !== SUPPORT_MAITRE.id)
  publier(o.value, o.value.diffusion === 'multi' && partenaires.length ? 'multi' : 'simple', partenaires)
  // Variante « pont » : page de succès qui ouvre la préparation du recrutement, au lieu de la fenêtre.
  if (pontActif.value) {
    o.value.preparation = horsAts.value ? undefined : {}
    sauvegarder()
    aller({ nom: 'succes', id: o.value.id })
    return
  }
  sauvegarder()
  succes.value = true
}
function fermer(v: boolean) {
  if (!v) {
    aller({ nom: 'offre', id: o.value.id })
  }
}
</script>

<template>
  <PageAts
    actif="offres"
    largeur="full"
    titre="Vérifier et publier"
    sous-titre="Voici l'annonce telle que la verront les candidats."
    :fil="[{ label: 'Mes offres d\'emploi', to: '/offres' }, { label: o.titre || o.id, to: `/offre/${o.id}` }, { label: 'Publier' }]"
  >
    <div class="page">
      <div class="apercu">
        <ApercuCandidat
          :offre="o"
          :organisme="db.organisme.nom"
        />
      </div>

      <aside class="panneau">
        <Panel
          v-if="manques.length"
          titre="À compléter avant de publier"
          description="Ces champs obligatoires sont vides."
        >
          <ul class="manques">
            <li
              v-for="m in manques"
              :key="m.label"
            >
              {{ m.label }}
            </li>
          </ul>
        </Panel>

        <Panel titre="Publication">
          <ChampsPublication
            :offre="o"
            :tentative="tentative"
          />
        </Panel>

        <p
          v-if="!peutPublier"
          class="sans-droit"
        >
          Vous n'avez pas le droit « Publier » : un agent qui l'a mettra l'offre en ligne.
        </p>
        <div class="actions">
          <CspButton
            label="Valider la publication"
            icon="ri:send-plane-line"
            is-icon-left
            :disabled="Boolean(manques.length) || !peutPublier"
            @click="valider"
          />
          <CspButton
            label="Modifier l'offre"
            variant="secondary"
            icon="ri:arrow-left-line"
            is-icon-left
            @click="aller(retour)"
          />
        </div>
      </aside>
    </div>

    <CspDialog
      v-model:open="succes"
      title="Votre offre est publiée"
      size="md"
      @update:open="fermer"
    >
      <div class="succes">
        <CspIcon
          name="ri:checkbox-circle-fill"
          :size="32"
          class="succes__icone"
        />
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
        <p v-else>
          Un recrutement a été créé : les candidatures y arriveront.
        </p>
        <!-- Incitation à multidiffuser quand aucun site partenaire n'a été choisi (Alice, 30/11/2026) -->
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
      </div>
      <template #footer>
        <CspButton
          label="Retourner aux offres"
          variant="secondary"
          @click="aller({ nom: 'offres' })"
        />
        <CspButton
          v-if="!horsAts"
          label="Afficher le recrutement"
          icon="ri:arrow-right-line"
          @click="aller({ nom: 'recrutement', id: o.id })"
        />
      </template>
    </CspDialog>
  </PageAts>
</template>

<style scoped lang="scss">
.page {
  display: grid;
  grid-template-columns: minmax(0, 48rem) 22rem;
  justify-content: center;
  gap: var(--csp-space-6);
  align-items: start;

  @media (max-width: 75rem) {
    grid-template-columns: minmax(0, 48rem);
  }
}

.panneau {
  position: sticky;
  top: var(--csp-space-4);
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-4);
}

.manques {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-1);
  margin: 0;
  padding-left: var(--csp-space-5);
  font-size: var(--csp-font-size-sm);
}

.sans-droit {
  margin: 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.actions {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  gap: var(--csp-space-3);
}

.succes {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);

  p {
    margin: 0;
  }
}

.succes__icone {
  color: var(--text-default-success);
}
.incitation {
  display: flex;
  gap: var(--csp-space-3);
  padding: var(--csp-space-4);
  border-left: 3px solid var(--border-plain-blue-france);
  background: var(--background-alt-blue-france);
  text-align: left;

  p {
    margin: 0;
  }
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
</style>
