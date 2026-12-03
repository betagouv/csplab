// Publier (Alice, 03/12/2026) : sans page récapitulative. L'offre est mise en ligne au clic, puis sa page s'ouvre sur
// l'onglet « Recrutement », avec une notification de succès.
import type { Ecran } from './nav'
import type { Offre } from './store'
import { useToast } from '@/composables/ui/useToast'
import { manquesAnnonce } from './aide'
import { db, publier, sauvegarder, SUPPORT_MAITRE, UTILISATEUR } from './store'

/** Met l'offre en ligne et renvoie l'écran à ouvrir ; s'il manque quelque chose, ramène au formulaire. */
export function mettreEnLigne(o: Offre): Ecran {
  if (o.etat !== 'brouillon') {
    return { nom: 'offre', id: o.id }
  }
  if (manquesAnnonce(o).length || !db.organisme.agents.find(a => a.nom === UTILISATEUR)?.publier) {
    return { nom: 'rediger', id: o.id }
  }
  const partenaires = o.canaux.filter(c => c !== SUPPORT_MAITRE.id)
  publier(o, o.diffusion === 'multi' && partenaires.length ? 'multi' : 'simple', partenaires)
  const avecRecrutement = o.modeCandidature === 'ats'
  if (avecRecrutement) {
    o.preparation = {}
    o.premiereVisiteRecrutement = true
  }
  sauvegarder()
  useToast().addToast({
    variant: 'success',
    title: 'Votre offre a été créée et publiée',
    description: avecRecrutement ? 'Le recrutement est ouvert, vous recevrez bientôt des candidatures.' : undefined,
    duration: 8000,
  })
  return { nom: 'offre', id: o.id, section: avecRecrutement ? 'recrutement' : undefined }
}
