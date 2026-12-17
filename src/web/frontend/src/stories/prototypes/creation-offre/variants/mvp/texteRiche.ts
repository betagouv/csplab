// Balisage léger des champs longs (Alice, 10/12/2026) : une ligne « - … » est une puce, « 1. … » un numéro,
// **gras** et *italique* dans le texte. Conversion dans les deux sens pour l'éditeur (`EditeurTexte.vue`) et rendu
// pour l'aperçu candidat.

const echapper = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')

/** Texte d'une ligne, avec gras et italique, en HTML sûr. */
export function enLigne(s: string): string {
  return echapper(s)
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
}

const PUCE = /^- (.*)$/
const NUMERO = /^\d+\. (.*)$/

/** Blocs du texte : paragraphes, listes à puces, listes numérotées. */
export function blocsTexte(texte: string): { type: 'p' | 'ul' | 'ol', lignes: string[] }[] {
  const out: { type: 'p' | 'ul' | 'ol', lignes: string[] }[] = []
  for (const ligne of texte.split('\n')) {
    const puce = PUCE.exec(ligne)
    const numero = NUMERO.exec(ligne)
    const type = puce ? 'ul' : numero ? 'ol' : 'p'
    const contenu = puce?.[1] ?? numero?.[1] ?? ligne
    const precedent = out.at(-1)
    if (type !== 'p' && precedent?.type === type) {
      precedent.lignes.push(contenu)
    }
    else {
      out.push({ type, lignes: [contenu] })
    }
  }
  return out
}

/** Texte balisé → HTML de l'éditeur. */
export function versHtml(texte: string): string {
  if (!texte) {
    return '<p><br></p>'
  }
  return blocsTexte(texte).map(b => (b.type === 'p'
    ? `<p>${enLigne(b.lignes[0]!) || '<br>'}</p>`
    : `<${b.type}>${b.lignes.map(l => `<li>${enLigne(l) || '<br>'}</li>`).join('')}</${b.type}>`)).join('')
}

function texteEnLigne(n: Node): string {
  if (n.nodeType === Node.TEXT_NODE) {
    return (n.textContent ?? '').replace(/\xA0/g, ' ')
  }
  if (!(n instanceof HTMLElement)) {
    return ''
  }
  if (n.tagName === 'BR') {
    return '\n'
  }
  const dedans = [...n.childNodes].map(texteEnLigne).join('')
  if (!dedans.trim()) {
    return dedans
  }
  if (n.tagName === 'B' || n.tagName === 'STRONG') {
    return `**${dedans}**`
  }
  if (n.tagName === 'I' || n.tagName === 'EM') {
    return `*${dedans}*`
  }
  return dedans
}

const BLOCS = ['P', 'DIV', 'UL', 'OL']

/** HTML de l'éditeur → texte balisé. Les listes peuvent être rangées dans un paragraphe (Chrome) : on descend. */
export function versTexte(racine: HTMLElement): string {
  const lignes: string[] = []
  const parcourir = (parent: Node) => {
    let enCours = ''
    const finir = () => {
      if (enCours) {
        lignes.push(...enCours.replace(/\n$/, '').split('\n'))
        enCours = ''
      }
    }
    for (const n of parent.childNodes) {
      if (n instanceof HTMLElement && (n.tagName === 'UL' || n.tagName === 'OL')) {
        finir()
        ;[...n.children].forEach((li, i) => lignes.push(`${n.tagName === 'UL' ? '-' : `${i + 1}.`} ${texteEnLigne(li).replace(/\n/g, ' ').trim()}`))
      }
      else if (n instanceof HTMLElement && BLOCS.includes(n.tagName)) {
        finir()
        if (!n.childNodes.length) {
          continue
        }
        if ([...n.children].some(c => BLOCS.includes(c.tagName))) {
          parcourir(n)
        }
        else {
          lignes.push(...texteEnLigne(n).replace(/\n$/, '').split('\n'))
        }
      }
      else {
        enCours += texteEnLigne(n)
      }
    }
    finir()
  }
  parcourir(racine)
  return lignes.join('\n').replace(/\s+$/, '')
}
