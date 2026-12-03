import type { Courriel } from '../data/courriels'
import { URL_DONNEES_PERSONNELLES } from '../data/courriels'
import { DESIGN } from '../data/design'
import { illustration } from './illustrations'

// HTML de courriel : tableaux et styles en ligne, seuls compris par toutes les messageries.

const POLICE = 'font-family:Marianne,Arial,sans-serif;'
const TEXTE = `${POLICE}font-size:16px;line-height:24px;color:#161616;`
const PIED_AUTOMATIQUE = 'Ce courriel a été envoyé automatiquement par CSPLab. Les réponses ne sont pas transmises : utilisez le lien ci-dessus.'

// Emplacement de la Marianne officielle, absente du dépôt.
const MARIANNE_PROVISOIRE = `data:image/svg+xml,${encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="82" height="30"><rect x="1" y="1" width="80" height="28" fill="#eee" stroke="#777" stroke-dasharray="4 3"/></svg>')}`

export function marianne(largeur: number, hauteur: number) {
  return `<img src="${MARIANNE_PROVISOIRE}" width="${largeur}" height="${hauteur}" alt="" style="display:block;border:0;">`
}

function echapper(texte: string) {
  return texte
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
}

function gras(texte: string) {
  return texte.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
}

function sansGras(texte: string) {
  return texte.replaceAll('**', '')
}

function salutation(nom: string) {
  return nom.trim() ? `Bonjour ${nom.trim()},` : 'Bonjour,'
}

function paragraphes(textes: string[]) {
  return textes.map(t => `<p class="texte" style="margin:0 0 16px;${TEXTE}">${gras(echapper(t))}</p>`).join('\n')
}

// Mode design : lisere, bandeau illustré, coins arrondis, pied teinté.
function lisere() {
  return `<tr><td style="font-size:0;line-height:0;"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
<td width="60%" height="6" bgcolor="#000091" style="font-size:0;line-height:0;">&nbsp;</td>
<td width="25%" height="6" bgcolor="#ff8d7e" style="font-size:0;line-height:0;">&nbsp;</td>
<td width="15%" height="6" bgcolor="#6fe4cb" style="font-size:0;line-height:0;">&nbsp;</td>
</tr></table></td></tr>`
}

function bandeau(courriel: Courriel) {
  const { etiquette, titre } = DESIGN[courriel.id]
  return `<tr><td class="marge" style="padding:16px 16px 0;">
<table role="presentation" class="heros" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#ececfe" style="border-radius:8px;">
<tr>
<td class="heros-texte" valign="middle" style="padding:20px 8px 20px 24px;">
<p style="margin:0 0 8px;"><span class="etiquette" style="display:inline-block;padding:2px 8px;border-radius:4px;background-color:#000091;${POLICE}font-size:12px;line-height:20px;font-weight:bold;text-transform:uppercase;letter-spacing:1px;color:#ffffff;">${echapper(etiquette)}</span></p>
<h1 class="titre" style="margin:0;${POLICE}font-size:22px;line-height:28px;font-weight:bold;color:#000091;">${echapper(titre)}</h1>
</td>
<td class="heros-image" width="120" valign="bottom" align="right" style="padding:12px 16px 12px 0;">
<img class="illu" src="${illustration(courriel.id)}" width="120" height="96" alt="" style="display:block;border:0;">
</td>
</tr>
</table>
</td></tr>`
}

const STYLES_DESIGN = `
.carte { border-radius: 12px; overflow: hidden; }
@media (max-width: 620px) {
  .carte { border-radius: 0; }
  .illu { width: 80px !important; height: 64px !important; }
  .heros-image { width: 80px !important; padding-right: 8px !important; }
  .heros-texte { padding-left: 16px !important; }
  .titre { font-size: 20px !important; line-height: 26px !important; }
}
@media (prefers-color-scheme: dark) {
  .heros { background-color: #26264a !important; }
  .titre { color: #ffffff !important; }
  .etiquette { background-color: #cacafb !important; color: #000091 !important; }
  .pied { background-color: #2a2a2a !important; }
}`

export function courrielHtml(courriel: Courriel, entete: string, nom: string, design = false) {
  const lien = echapper(courriel.lien)
  return `<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="supported-color-schemes" content="light dark">
<title>${echapper(courriel.objet)}</title>
<style>
:root { color-scheme: light dark; }
@media (max-width: 620px) {
  .fond { padding: 0 !important; }
  .marge { padding-left: 20px !important; padding-right: 20px !important; }
}
@media (prefers-color-scheme: dark) {
  .fond, .fond-page { background-color: #161616 !important; }
  .carte { background-color: #1e1e1e !important; }
  .texte { color: #ffffff !important; }
  .mention { color: #cecece !important; }
  .lien { color: #8585f6 !important; }
  .bouton { background-color: #8585f6 !important; }
  .bouton a { color: #000091 !important; }
  .trait { border-color: #666666 !important; }
}${design ? STYLES_DESIGN : ''}
</style>
</head>
<body class="fond-page" bgcolor="#f6f6f6" style="margin:0;padding:0;background-color:#f6f6f6;">
<div style="display:none;max-height:0;overflow:hidden;mso-hide:all;">${echapper(courriel.apercu)}${'&#847;&zwnj;&nbsp;'.repeat(60)}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
<tr><td class="fond" align="center" bgcolor="#f6f6f6" style="padding:24px 0;">
<!--[if mso]><table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0"><tr><td><![endif]-->
<table role="presentation" class="carte" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#ffffff" style="max-width:600px;">
${design ? lisere() : ''}<tr><td class="marge trait" align="left" style="padding:16px 32px;${design ? '' : 'border-bottom:1px solid #dddddd;'}">
${entete}
</td></tr>
${design ? bandeau(courriel) : ''}<tr><td class="marge" align="left" style="padding:24px 32px 8px;">
<p class="texte" style="margin:0 0 16px;${TEXTE}">${echapper(salutation(nom))}</p>
${paragraphes(courriel.avant)}
<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:8px 0 16px;">
<tr><td class="bouton" align="center" bgcolor="#000091" style="mso-padding-alt:12px 24px;${design ? 'border-radius:8px;' : ''}">
<a href="${lien}" style="display:inline-block;padding:12px 24px;${design ? 'border-radius:8px;' : ''}${POLICE}font-size:16px;line-height:24px;font-weight:bold;color:#ffffff;text-decoration:none;">${echapper(courriel.bouton)}</a>
</td></tr>
</table>
<p class="mention" style="margin:0 0 24px;${POLICE}font-size:14px;line-height:21px;color:#3a3a3a;">Si le bouton ne fonctionne pas, copiez ce lien dans votre navigateur :<br>
<a class="lien" href="${lien}" style="color:#000091;word-break:break-all;">${lien}</a></p>
${paragraphes(courriel.apres)}
<p class="texte" style="margin:0 0 16px;${TEXTE}">${echapper(courriel.signature)}</p>
</td></tr>
<tr><td class="marge trait${design ? ' pied' : ''}" align="left" ${design ? 'bgcolor="#f6f6f6" ' : ''}style="padding:16px 32px 24px;border-top:1px solid #dddddd;">
<p class="mention" style="margin:0 0 8px;${POLICE}font-size:14px;line-height:21px;color:#3a3a3a;">${PIED_AUTOMATIQUE}</p>
<p style="margin:0;${POLICE}font-size:14px;line-height:21px;"><a class="lien" href="${URL_DONNEES_PERSONNELLES}" style="color:#000091;">Données personnelles</a></p>
</td></tr>
</table>
<!--[if mso]></td></tr></table><![endif]-->
</td></tr>
</table>
</body>
</html>`
}

export function courrielTexte(courriel: Courriel, nom: string, design = false) {
  return [
    'République Française - CSPLab',
    ...(design ? [DESIGN[courriel.id].titre.toUpperCase()] : []),
    salutation(nom),
    ...courriel.avant.map(sansGras),
    `${courriel.bouton} :\n${courriel.lien}`,
    ...courriel.apres.map(sansGras),
    courriel.signature,
    '---',
    PIED_AUTOMATIQUE,
    `Données personnelles : ${URL_DONNEES_PERSONNELLES}`,
  ].join('\n\n')
}
