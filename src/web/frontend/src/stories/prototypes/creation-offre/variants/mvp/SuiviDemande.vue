<script setup lang="ts">
import type { Offre, ValidationOffre } from './store'
import { computed } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { compte, db, leComplet } from './store'

// Suivi de la demande (Alice, 16/12/2026) : l'envoi, avec sa date et son heure, puis la réponse de chaque service.
// Avant l'envoi, la même liste dit qui va se prononcer.
const props = defineProps<{ offre: Offre }>()
const o = computed(() => props.offre)
const envoyee = computed(() => Boolean(o.value.validationDemandeeLe) && Boolean(o.value.validations?.length) && (o.value.validationEtat !== 'non_demandee' || Boolean(o.value.correction)))

interface Ligne { icone: string, type: 'ok' | 'attente' | 'erreur', titre: string, etat: string, detail: string, commentaire?: string }
function ligne(v: ValidationOffre): Ligne {
  const base = { titre: v.nom, detail: v.valideurs.join(', '), commentaire: v.commentaire }
  if (v.decision === 'accord') {
    return { ...base, icone: 'ri:checkbox-circle-fill', type: 'ok', etat: v.forcee ? `Autorisation forcée ${leComplet(v.le)}` : `Autorisé ${leComplet(v.le)}`, detail: `par ${v.par}` }
  }
  if (v.decision === 'refus') {
    return { ...base, icone: 'ri:close-circle-fill', type: 'erreur', etat: `Refusé ${leComplet(v.le)}`, detail: `par ${v.par}` }
  }
  const c = o.value.correction
  if (c?.nom === v.nom) {
    return { ...base, icone: 'ri:error-warning-fill', type: 'erreur', etat: `Correction demandée ${leComplet(c.le)}`, detail: `par ${c.par}` }
  }
  const attente = o.value.validationEtat === 'en_attente'
  return { ...base, icone: 'ri:time-line', type: 'attente', etat: !attente ? 'N\'a pas répondu' : v.valideurs.includes(compte.nom) ? 'En attente de votre réponse' : 'En attente de réponse' }
}
const lignes = computed<Ligne[]>(() => (envoyee.value
  ? [
      { icone: 'ri:send-plane-fill', type: 'ok', titre: 'Demande envoyée', etat: leComplet(o.value.validationDemandeeLe).replace(/^l/, 'L'), detail: `par ${o.value.validationDemandeePar || o.value.creePar}` },
      ...o.value.validations!.map(ligne),
    ]
  : db.organisme.groupes.map(g => ({ icone: 'ri:user-line', type: 'attente' as const, titre: g.nom, etat: g.valideurs.join(', '), detail: g.valideurs.length > 1 ? 'L\'accord d\'une seule personne suffit' : '' }))))
</script>

<template>
  <section aria-labelledby="suivi-demande">
    <h3
      id="suivi-demande"
      class="titre"
    >
      {{ envoyee ? 'Suivi de la demande' : 'Qui autorise' }}
    </h3>
    <ol class="suivi">
      <li
        v-for="l in lignes"
        :key="l.titre"
        class="ligne"
      >
        <CspIcon
          class="icone"
          :class="`icone--${l.type}`"
          :name="l.icone"
          :size="20"
        />
        <div class="texte">
          <span class="nom">{{ l.titre }}</span>
          <span :class="`etat--${l.type}`">{{ l.etat }}</span>
          <span class="detail">{{ l.detail }}</span>
          <q
            v-if="l.commentaire"
            class="commentaire"
          >{{ l.commentaire }}</q>
        </div>
      </li>
    </ol>
  </section>
</template>

<style scoped lang="scss">
.titre {
  margin: 0 0 var(--csp-space-3);
  font-size: 1rem;
}

.suivi {
  display: flex;
  flex-direction: column;
  margin: 0;
  padding: 0;
  list-style: none;
}

.ligne {
  display: flex;
  gap: var(--csp-space-3);
  padding: var(--csp-space-3) 0;
  border-top: 1px solid var(--border-default-grey);
  font-size: var(--csp-font-size-sm);
}

.icone {
  flex-shrink: 0;

  &--ok {
    color: var(--text-default-success);
  }

  &--attente {
    color: var(--text-mention-grey);
  }

  &--erreur {
    color: var(--text-default-error);
  }
}

.texte {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.nom {
  font-weight: 700;
}

.etat--erreur {
  color: var(--text-default-error);
}

.detail {
  color: var(--text-mention-grey);
}

.commentaire {
  font-style: italic;
}
</style>
