import type { CourrielId } from '../data/courriels'

// Illustrations décoratives du mode design, sans aucun texte.
// En production : à exporter en PNG hébergé, car Gmail et Outlook n'affichent pas le SVG.

const BLEU = '#000091'
const LAVANDE = '#cacafb'
const CORAIL = '#ff8d7e'
const MENTHE = '#6fe4cb'
const SOLEIL = '#ffd23f'

function coche(x: number, y: number, fond: string) {
  return `<circle cx="${x}" cy="${y}" r="14" fill="${fond}"/><path d="M${x - 6} ${y}l4 4 8-9" fill="none" stroke="${BLEU}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>`
}

function personne(x: number, y: number, couleur: string, echelle = 1) {
  return `<g transform="translate(${x} ${y}) scale(${echelle})"><circle cx="0" cy="-14" r="9" fill="${couleur}"/><path d="M-16 14a16 16 0 0 1 32 0z" fill="${couleur}"/></g>`
}

const DESSINS: Record<CourrielId, string> = {
  organisme: `
    <rect x="20" y="22" width="60" height="64" rx="4" fill="${LAVANDE}"/>
    <path d="M14 26 50 8l36 18z" fill="${BLEU}"/>
    ${[32, 50, 68].map(x => [38, 54].map(y => `<rect x="${x - 6}" y="${y}" width="12" height="10" rx="2" fill="#fff"/>`).join('')).join('')}
    <rect x="42" y="68" width="16" height="18" rx="2" fill="${BLEU}"/>
    ${coche(92, 74, MENTHE)}`,
  recrutement: `
    <path d="M60 10l4 8 9 1-7 6 2 9-8-5-8 5 2-9-7-6 9-1z" fill="${SOLEIL}"/>
    ${personne(34, 70, CORAIL, 0.9)}
    ${personne(86, 70, MENTHE, 0.9)}
    ${personne(60, 74, BLEU, 1.15)}`,
  accuse: `
    <rect x="28" y="10" width="54" height="72" rx="4" fill="#fff" stroke="${BLEU}" stroke-width="3"/>
    ${[26, 36, 46, 56].map((y, i) => `<rect x="38" y="${y}" width="${i % 2 ? 24 : 34}" height="4" rx="2" fill="${LAVANDE}"/>`).join('')}
    ${coche(84, 74, MENTHE)}`,
  message: `
    <rect x="14" y="34" width="70" height="48" rx="4" fill="${LAVANDE}"/>
    <path d="M14 38l35 24 35-24" fill="none" stroke="${BLEU}" stroke-width="3" stroke-linejoin="round"/>
    <path d="M70 10h36a6 6 0 0 1 6 6v20a6 6 0 0 1-6 6H86l-10 8v-8h-6a6 6 0 0 1-6-6V16a6 6 0 0 1 6-6z" fill="${CORAIL}"/>
    ${[78, 88, 98].map(x => `<circle cx="${x}" cy="26" r="3" fill="#fff"/>`).join('')}`,
  reponse: `
    <path d="M14 14h52a6 6 0 0 1 6 6v24a6 6 0 0 1-6 6H34l-12 10V50h-8a6 6 0 0 1-6-6V20a6 6 0 0 1 6-6z" fill="${LAVANDE}"/>
    ${[22, 32].map((y, i) => `<rect x="20" y="${y}" width="${i ? 28 : 40}" height="4" rx="2" fill="${BLEU}"/>`).join('')}
    <path d="M54 42h52a6 6 0 0 1 6 6v22a6 6 0 0 1-6 6h-8v10L86 76H54a6 6 0 0 1-6-6V48a6 6 0 0 1 6-6z" fill="${CORAIL}"/>
    ${[62, 74, 86].map(x => `<circle cx="${x}" cy="59" r="3" fill="#fff"/>`).join('')}`,
}

export function illustration(id: CourrielId) {
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="120" height="96" viewBox="0 0 120 96">${DESSINS[id]}</svg>`
  return `data:image/svg+xml,${encodeURIComponent(svg)}`
}
