// Deux niveaux de rôle (Alice et Marion, 03/12/2026) : « Rôle dans l'organisme » (superviseur, agent avec ou sans droits
// sur les offres) et « Rôle dans le recrutement » (responsable, recruteur, contributeur). Textes de l'application
// remplacés à l'affichage, le temps que le proto est ouvert ; son code n'est pas modifié (consigné dans NOTES.md).
// « Historique d'activité » partout (Alice, 03/12/2026) : ici, le panneau d'une candidature et la page à venir du
// recrutement ; le nom de l'onglet est dans `parametres-recrutement.ts`.

const TEXTES: Record<string, string> = {
  'Modifier les droits d\'accès': 'Modifier le rôle',
  'Participent aux recrutements auxquels ils sont rattachés, selon les droits qui leur sont attribués.':
    'Participent aux recrutements auxquels ils sont rattachés, selon le rôle qui leur est attribué.',
  // Champ des panneaux « Ajouter un membre » et « Modifier le rôle » : nom du type d'étiquette dans l'application
  // (`TAG_CATEGORY_TEXTS`), pour ne pas le confondre avec les étiquettes des candidatures (Alice, 17/12/2026).
  'Étiquette': 'Étiquette membre recrutement',
  'Dernières activités': 'Historique d\'activité',
  'Activités et tâches (à venir)': 'Historique d\'activité (à venir)',
}
const CIBLES = '[role="menuitem"], [role="menuitem"] *, .csp-drawer__title, .csp-drawer .csp-select-group__label, .organisme-agents-section__description, .candidature-activites__header *, .activites-taches'

function renommer() {
  for (const el of document.querySelectorAll(CIBLES)) {
    for (const n of el.childNodes) {
      const texte = n.nodeType === Node.TEXT_NODE && TEXTES[(n.nodeValue ?? '').replace(/\s+/g, ' ').trim()]
      if (texte) {
        n.nodeValue = texte
      }
    }
  }
}

export function appliquerVocabulaire(): () => void {
  const observateur = new MutationObserver(renommer)
  observateur.observe(document.body, { childList: true, subtree: true })
  renommer()
  return () => observateur.disconnect()
}
