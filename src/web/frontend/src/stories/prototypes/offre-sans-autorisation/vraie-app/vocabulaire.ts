// Deux niveaux de rôle (Alice et Marion, 03/12/2026) : « Rôle dans l'organisme » (superviseur, agent avec ou sans droits
// sur les offres) et « Rôle dans le recrutement » (responsable, recruteur, contributeur). Textes de l'application
// remplacés à l'affichage, le temps que le proto est ouvert ; son code n'est pas modifié (consigné dans NOTES.md).

const TEXTES: Record<string, string> = {
  'Modifier les droits d\'accès': 'Modifier le rôle',
  'Participent aux recrutements auxquels ils sont rattachés, selon les droits qui leur sont attribués.':
    'Participent aux recrutements auxquels ils sont rattachés, selon le rôle qui leur est attribué.',
}
const CIBLES = '[role="menuitem"], [role="menuitem"] *, .csp-drawer__title, .organisme-agents-section__description'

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
