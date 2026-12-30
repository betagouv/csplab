<script setup lang="ts">
import type { DonneesCandidature } from '../../data/candidature'
import type { CspMetaItem } from '@/components/base/CspMeta/types'
import { computed, ref } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspDialog from '@/components/base/CspDialog/CspDialog.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import CspMetaList from '@/components/base/CspMeta/CspMetaList.vue'
import { useMediaQuery } from '@/composables/ui/useMediaQuery'
import { useToast } from '@/composables/ui/useToast'
import { offrePrincipale } from '../../data/candidatMock'
import { QUESTIONS } from '../../data/candidature'
import EtapesDsfr from '../../shared/suivi/EtapesDsfr.vue'
import FormulaireCandidature from '../../shared/suivi/FormulaireCandidature.vue'

// Candidature depuis l'offre, en modale (retenu par Alice, 21/12/2026), en pleine page sur
// téléphone. De haut en bas : « Postuler à … », organisme et localisation, indicateur d'étapes
// du DSFR, contenu, boutons. Étapes : coordonnées (Suivant), documents (Suivant), questions
// (Vérifier), récapitulatif (Postuler).
const props = defineProps<{ connecte?: boolean }>()
const emit = defineEmits<{
  connecter: []
  envoyee: [pieces: { nom: string, taille: string }[]]
  fermer: []
  voir: []
}>()

const ordinateur = useMediaQuery('(width >= 48em)')
const offre = offrePrincipale
const titre = `Postuler à ${offre.intitule}`
const meta: CspMetaItem[] = [
  { label: offre.organisme, icon: 'ri:government-line', srLabel: 'Organisme' },
  { label: offre.localisation, icon: 'ri:map-pin-line', srLabel: 'Localisation' },
]

const etapes = ['Coordonnées', 'Documents', 'Questions', 'Récapitulatif']
// « Vérifier » devient « Voir le récapitulatif » (retour de Marion, 30/12/2026).
const boutons = ['Suivant', 'Suivant', 'Voir le récapitulatif', 'Postuler']
const etape = ref(0)
const connecteIci = ref(props.connecte)
const envoyee = ref(false)
// Étape ouverte depuis « Modifier » du récapitulatif : le bouton principal y ramène.
const depuisRecap = ref(false)
const RECAP = 3
const libelleBouton = computed(() => depuisRecap.value ? 'Revenir au récapitulatif' : boutons[etape.value])

const donnees = ref<DonneesCandidature>({
  coordonnees: { nom: 'Dapel', prenom: 'Jean', email: 'jean.dapel@example.com', telephone: '06 12 34 56 78', localisation: '' },
  cv: null,
  lettre: null,
  reponses: Object.fromEntries(QUESTIONS.map(q => [q.cle, ''])),
})

const bloque = computed(() => {
  const d = donnees.value
  if (etape.value === 0) {
    return !d.coordonnees.nom || !d.coordonnees.prenom || !d.coordonnees.email
  }
  if (etape.value === 1) {
    return !d.cv
  }
  if (etape.value === 2) {
    return QUESTIONS.some(q => !d.reponses[q.cle])
  }
  return false
})

const ouvert = computed({
  get: () => !envoyee.value,
  set: (valeur) => {
    if (!valeur) {
      emit('fermer')
    }
  },
})

// Retour visible après la connexion FranceConnect, simulée dans le prototype (Alice, 30/12/2026).
const { addToast } = useToast()

function connecter() {
  connecteIci.value = true
  emit('connecter')
  addToast({
    variant: 'success',
    title: 'Vous êtes connecté',
    description: 'Connexion avec FranceConnect réussie : vos coordonnées sont remplies.',
  })
}

function modifier(cible: number) {
  depuisRecap.value = true
  etape.value = cible
}

function precedent() {
  depuisRecap.value = false
  etape.value -= 1
}

function continuer() {
  if (depuisRecap.value) {
    depuisRecap.value = false
    etape.value = RECAP
    return
  }
  if (etape.value < etapes.length - 1) {
    etape.value += 1
    return
  }
  emit('envoyee', [
    { nom: 'CV', taille: '0,8 Mo' },
    ...(donnees.value.lettre ? [{ nom: 'Lettre de motivation', taille: '0,3 Mo' }] : []),
  ])
  envoyee.value = true
}
</script>

<template>
  <CspDialog
    v-if="ordinateur"
    v-model:open="ouvert"
    class="candidature-modale"
    size="lg"
    :title="titre"
    close-label="Fermer la candidature"
  >
    <template #description>
      <CspMetaList :items="meta" />
    </template>
    <div class="candidature__corps">
      <EtapesDsfr
        :etapes="etapes"
        :etape="etape"
      />
      <FormulaireCandidature
        v-model="donnees"
        :etape="etape"
        :connecte="Boolean(connecteIci)"
        @connecter="connecter"
        @modifier="modifier"
      />
    </div>
    <template
      v-if="etape > 0 || connecteIci"
      #footer
    >
      <div class="candidature__boutons">
        <CspButton
          v-if="etape > 0"
          variant="secondary"
          label="Précédent"
          @click="precedent"
        />
        <CspButton
          variant="primary"
          :label="libelleBouton"
          :disabled="bloque"
          @click="continuer"
        />
      </div>
    </template>
  </CspDialog>

  <div
    v-else-if="!envoyee"
    class="candidature-page"
  >
    <button
      type="button"
      class="candidature-page__retour"
      @click="emit('fermer')"
    >
      <CspIcon
        name="ri:arrow-left-line"
        :size="16"
      />
      Retour à l’offre
    </button>
    <h1 class="candidature-page__titre">
      {{ titre }}
    </h1>
    <CspMetaList :items="meta" />
    <div class="candidature__corps">
      <EtapesDsfr
        :etapes="etapes"
        :etape="etape"
      />
      <FormulaireCandidature
        v-model="donnees"
        :etape="etape"
        :connecte="Boolean(connecteIci)"
        @connecter="connecter"
        @modifier="modifier"
      />
    </div>
    <div
      v-if="etape > 0 || connecteIci"
      class="candidature__boutons candidature-page__boutons"
    >
      <CspButton
        v-if="etape > 0"
        variant="secondary"
        label="Précédent"
        @click="precedent"
      />
      <CspButton
        variant="primary"
        :label="libelleBouton"
        :disabled="bloque"
        @click="continuer"
      />
    </div>
  </div>

  <CspDialog
    :open="envoyee"
    size="sm"
    title="Candidature envoyée"
    close-label="Fermer"
    @update:open="emit('fermer')"
  >
    <p class="candidature-succes">
      Votre candidature pour <strong>{{ offre.intitule }}</strong> a bien été envoyée.
      Vous pouvez la suivre dans votre espace candidat.
    </p>
    <!-- Retour de Marion (30/12/2026) : un bouton mène à la candidature dans l'espace candidat. -->
    <template #footer>
      <div class="candidature__boutons">
        <CspButton
          variant="secondary"
          label="Fermer"
          @click="emit('fermer')"
        />
        <CspButton
          variant="primary"
          label="Voir ma candidature"
          @click="emit('voir')"
        />
      </div>
    </template>
  </CspDialog>
</template>

<style scoped lang="scss">
.candidature__corps {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-6);
  margin-top: var(--csp-space-4);
}

.candidature__boutons {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: var(--csp-space-3);
  width: 100%;
}

.candidature-page {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-2);
  padding: var(--csp-space-6) var(--csp-space-4) var(--csp-space-12);
}

.candidature-page__retour {
  display: inline-flex;
  align-self: flex-start;
  align-items: center;
  gap: var(--csp-space-1);
  padding: 0;
  border: none;
  background: none;
  font: inherit;
  font-size: var(--csp-font-size-sm);
  color: var(--text-action-high-blue-france);
  cursor: pointer;

  &:focus-visible {
    outline: var(--focus-ring);
    outline-offset: var(--csp-focus-ring-offset);
  }
}

.candidature-page__titre {
  margin: var(--csp-space-2) 0 0;
  font-size: var(--csp-font-size-2xl);
  font-weight: var(--csp-font-weight-bold);
  line-height: 2rem;
  color: var(--text-title-grey);
}

.candidature-page__boutons {
  margin-top: var(--csp-space-6);
  padding-top: var(--csp-space-4);
  border-top: 1px solid var(--border-default-grey);
}

.candidature-succes {
  margin: 0;
}
</style>

<style lang="scss">
/* Non scopé : la modale est rendue hors de la page. Les boutons restent visibles en bas de la
   modale, sans avoir à faire défiler (Alice, 30/12/2026). */
.csp-dialog.candidature-modale > .csp-dialog__footer {
  position: sticky;
  bottom: calc(-1 * var(--csp-space-6));
  margin: 0 calc(-1 * var(--csp-space-6)) calc(-1 * var(--csp-space-6));
  padding: var(--csp-space-4) var(--csp-space-6) var(--csp-space-6);
  border-top: 1px solid var(--border-default-grey);
  background-color: var(--background-overlap-grey);
}
</style>
