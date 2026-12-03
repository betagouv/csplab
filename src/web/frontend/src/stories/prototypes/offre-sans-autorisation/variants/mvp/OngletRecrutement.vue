<script setup lang="ts">
import type { Offre } from './store'
import { computed } from 'vue'
import CspButton from '@/components/base/CspButton/CspButton.vue'
import CspCallout from '@/components/base/CspCallout/CspCallout.vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { candidaturesDe, ETAPES } from '../../vraie-app/candidatures'
import { uuidDe } from '../../vraie-app/donnees'
import { useNav } from './nav'
import { aProposer, points } from './pont'
import { candidatures } from './recrutement'
import { sauvegarder } from './store'
import { responsables } from './suivi'

// Onglet « Recrutement » de la page d'une offre (retour PO, 01/12/2026, piste à tester) : explique qu'un recrutement
// est associé à l'offre, rappelle ses chiffres (candidatures, équipe, étapes) et donne des accès rapides à ses écrans.
const props = defineProps<{ offre: Offre }>()
const { aller } = useNav()
const o = computed(() => props.offre)

// Bandeau affiché une seule fois, à la première visite qui suit la création de l'offre (Alice, 03/12/2026).
const premiereVisite = Boolean(props.offre.premiereVisiteRecrutement)
if (premiereVisite) {
  o.value.premiereVisiteRecrutement = false
  sauvegarder()
}

const compte = computed(() => candidatures(o.value))
// Candidatures par étape, d'après les mêmes candidatures fictives que le vrai kanban.
const parEtape = computed(() => {
  const liste = candidaturesDe(uuidDe(o.value.id), o.value)
  return ETAPES.map(e => ({ nom: e.nom, n: liste.filter(c => c.etape.uuid === e.uuid).length }))
})
const equipe = computed(() => {
  const resp = responsables(o.value)
  const autres = o.value.equipe.map(m => m.nom).filter(n => !resp.includes(n))
  return { responsables: resp, autres }
})
const nbEquipe = computed(() => equipe.value.responsables.length + equipe.value.autres.length)
const pluriel = (n: number, mot: string) => `${n} ${mot}${n > 1 ? 's' : ''}`
const reste = computed(() => (aProposer(o.value) ? points(o.value).filter(p => !p.fait) : []))

function ouvrir(vue?: 'etapes' | 'equipe') {
  aller({ nom: 'recrutement', id: o.value.id, vue })
}
</script>

<template>
  <section
    class="recrutement"
    aria-labelledby="titre-recrutement"
  >
    <CspCallout
      v-if="premiereVisite"
      variant="info"
      title="Paramétrez votre recrutement"
      description="Ajustez les étapes et composez l'équipe dès maintenant : le suivi des candidatures sera plus facile."
    >
      <CspButton
        label="Paramétrer le recrutement"
        variant="secondary"
        size="sm"
        @click="ouvrir('etapes')"
      />
    </CspCallout>

    <header class="recrutement__tete">
      <div>
        <h2
          id="titre-recrutement"
          class="recrutement__titre"
        >
          <CspIcon
            name="ri:team-line"
            :size="20"
          />
          Recrutement associé à cette offre
        </h2>
        <p class="recrutement__aide">
          Quand l'offre a été publiée, un recrutement a été créé. Les candidatures y arrivent : c'est là que votre équipe
          les évalue, étape par étape. L'offre et le recrutement sont liés, mais se gèrent séparément.
        </p>
      </div>
      <CspButton
        label="Ouvrir le recrutement"
        icon="ri:arrow-right-line"
        @click="ouvrir()"
      />
    </header>

    <!-- Ce qui reste à préparer (pont après publication) -->
    <p
      v-if="reste.length && !premiereVisite"
      class="reste"
    >
      <CspIcon
        name="ri:list-check-3"
        :size="16"
      />
      Reste à préparer : {{ reste.map(p => p.titre.toLowerCase()).join(', ') }}.
    </p>

    <ul class="chiffres">
      <li class="chiffre">
        <p class="chiffre__titre">
          <CspIcon
            name="ri:file-user-line"
            :size="18"
          />
          Candidatures
        </p>
        <p class="chiffre__valeur">
          {{ compte.total }}
        </p>
        <p class="chiffre__detail">
          {{ compte.nouvelles ? `dont ${pluriel(compte.nouvelles, 'nouvelle')} à traiter` : 'Aucune nouvelle à traiter' }}
        </p>
        <CspButton
          label="Voir les candidatures"
          variant="tertiary"
          size="sm"
          icon="ri:arrow-right-line"
          @click="ouvrir()"
        />
      </li>
      <li class="chiffre">
        <p class="chiffre__titre">
          <CspIcon
            name="ri:route-line"
            :size="18"
          />
          Étapes de recrutement
        </p>
        <p class="chiffre__valeur">
          {{ parEtape.length }}
        </p>
        <ul class="chiffre__liste">
          <li
            v-for="e in parEtape"
            :key="e.nom"
          >
            <span>{{ e.nom }}</span>
            <span class="chiffre__nombre">{{ pluriel(e.n, 'candidature') }}</span>
          </li>
        </ul>
        <CspButton
          label="Modifier les étapes"
          variant="tertiary"
          size="sm"
          icon="ri:arrow-right-line"
          @click="ouvrir('etapes')"
        />
      </li>
      <li class="chiffre">
        <p class="chiffre__titre">
          <CspIcon
            name="ri:group-line"
            :size="18"
          />
          Équipe de recrutement
        </p>
        <p class="chiffre__valeur">
          {{ nbEquipe }}
        </p>
        <p class="chiffre__detail">
          {{ equipe.responsables.length > 1 ? 'Responsables' : 'Responsable' }} : {{ equipe.responsables.join(', ') || '—' }}
        </p>
        <p class="chiffre__detail">
          {{ equipe.autres.length ? `Membres : ${equipe.autres.join(', ')}` : 'Pas d\'autre membre pour l\'instant' }}
        </p>
        <CspButton
          label="Gérer l'équipe"
          variant="tertiary"
          size="sm"
          icon="ri:arrow-right-line"
          @click="ouvrir('equipe')"
        />
      </li>
    </ul>
  </section>
</template>

<style scoped lang="scss">
.recrutement {
  display: flex;
  flex-direction: column;
  gap: var(--csp-space-5);
  max-width: 60rem;
}

.recrutement__tete {
  display: flex;
  gap: var(--csp-space-6);
  align-items: flex-start;
  justify-content: space-between;
}

.recrutement__titre {
  display: flex;
  gap: var(--csp-space-2);
  align-items: center;
  margin: 0;
  font-size: 1.25rem;
  font-weight: var(--csp-font-weight-bold);
  color: var(--text-title-grey);
}

.recrutement__aide {
  margin: var(--csp-space-2) 0 0;
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.reste {
  display: flex;
  gap: var(--csp-space-2);
  align-items: center;
  margin: 0;
  padding: var(--csp-space-2) var(--csp-space-3);
  background: var(--background-alt-blue-france);
  font-size: var(--csp-font-size-sm);
  color: var(--text-action-high-blue-france);
}

.chiffres {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: var(--csp-space-4);
  margin: 0;
  padding: 0;
  list-style: none;
}

.chiffre {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: var(--csp-space-1);
  padding: var(--csp-space-4);
  border: 1px solid var(--border-default-grey);

  p {
    margin: 0;
  }

  > :last-child {
    margin-top: auto;
  }
}

.chiffre__titre {
  display: flex;
  gap: var(--csp-space-2);
  align-items: center;
  font-weight: 700;
}

.chiffre__valeur {
  font-size: 2rem;
  font-weight: 700;
  line-height: 1.2;
  color: var(--text-title-grey);
}

.chiffre__detail {
  font-size: var(--csp-font-size-sm);
  color: var(--text-mention-grey);
}

.chiffre__liste {
  display: flex;
  flex-direction: column;
  gap: 2px;
  align-self: stretch;
  margin: 0 0 var(--csp-space-2);
  padding: 0;
  list-style: none;
  font-size: var(--csp-font-size-sm);

  li {
    display: flex;
    justify-content: space-between;
    gap: var(--csp-space-2);
  }
}

.chiffre__nombre {
  color: var(--text-mention-grey);
  white-space: nowrap;
}
</style>
