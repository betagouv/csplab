export type Personne
  = | { compte: true, prenom: string, nom: string }
    | { compte: false, email: string }

export function personneDe(texte: string): Personne {
  if (texte.includes('@')) {
    return { compte: false, email: texte }
  }
  const [prenom = '', ...nom] = texte.split(' ')
  return { compte: true, prenom, nom: nom.join(' ') }
}
