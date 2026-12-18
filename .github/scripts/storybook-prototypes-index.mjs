#!/usr/bin/env node
import { execFileSync } from 'node:child_process'
import { copyFileSync, mkdirSync, writeFileSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

export const STATUSES = [
  { key: 'en-exploration', label: 'En exploration' },
  { key: 'a-arbitrer', label: 'À arbitrer' },
  { key: 'valide-dev', label: 'Validé pour le dev' },
  { key: 'reference', label: 'Référence' },
]

const STATUS_ALIASES = new Map([
  ['en exploration', 'en-exploration'],
  ['exploration', 'en-exploration'],
  ['a arbitrer', 'a-arbitrer'],
  ['à arbitrer', 'a-arbitrer'],
  ['arbitrage', 'a-arbitrer'],
  ['valide pour le dev', 'valide-dev'],
  ['validé pour le dev', 'valide-dev'],
  ['valide', 'valide-dev'],
  ['validé', 'valide-dev'],
  ['pret pour le dev', 'valide-dev'],
  ['prêt pour le dev', 'valide-dev'],
  ['reference', 'reference'],
  ['référence', 'reference'],
])

const PROTOTYPES_DIR = 'src/web/frontend/src/stories/prototypes'
const FONT_FILES = ['Marianne-Regular.woff2', 'Marianne-Medium.woff2', 'Marianne-Bold.woff2']
const HEADER_FIELD_RE = /^\s*(?:[-*]\s*)?(?:\*\*([^*:]+?)\s*(?::\*\*|\*\*\s*:)|([^:*]+?)\s*:)\s*(.+?)\s*$/

function parseArgs(argv) {
  const args = {
    repo: process.cwd(),
    out: null,
    pagesUrl: 'https://pages.csplab.beta.gouv.fr',
    repoSlug: 'betagouv/csplab',
    fontsDir: null,
  }
  for (let i = 0; i < argv.length; i += 1) {
    const flag = argv[i]
    const next = argv[i + 1]
    if (flag === '--out' && next) {
      args.out = next
      i += 1
    }
    else if (flag === '--repo' && next) {
      args.repo = next
      i += 1
    }
    else if (flag === '--pages-url' && next) {
      args.pagesUrl = next.replace(/\/$/, '')
      i += 1
    }
    else if (flag === '--repo-slug' && next) {
      args.repoSlug = next
      i += 1
    }
    else if (flag === '--fonts-dir' && next) {
      args.fontsDir = next
      i += 1
    }
  }
  if (!args.out) {
    throw new Error('Missing required flag --out <dir>')
  }
  return args
}

function git(repo, gitArgs, { allowFail = false } = {}) {
  try {
    return execFileSync('git', ['-C', repo, ...gitArgs], {
      encoding: 'utf8',
      stdio: ['ignore', 'pipe', 'pipe'],
    })
  }
  catch (error) {
    if (allowFail) return null
    throw error
  }
}

export function sanitizeBranch(branchName) {
  return branchName
    .replace(/[^a-zA-Z0-9._-]/g, '-')
    .replace(/--+/g, '-')
    .replace(/^-/, '')
    .replace(/-$/, '')
    .slice(0, 50)
}

export function normalizeStatus(raw) {
  if (!raw) return null
  const cleaned = cleanMarkdownInline(raw)
    .toLowerCase()
    .replace(/\.$/, '')
    .replace(/\s*\(.*\)$/, '')
  return STATUS_ALIASES.get(cleaned) ?? null
}

function cleanMarkdownInline(text) {
  return text
    .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
    .replace(/`([^`]+)`/g, '$1')
    .replace(/\*\*([^*]+)\*\*/g, '$1')
    .replace(/\s+/g, ' ')
    .trim()
}

function capitalizeFirst(text) {
  if (!text) return ''
  return text.charAt(0).toUpperCase() + text.slice(1)
}

function slugToTitle(branchName) {
  const words = branchName.replace(/^proto\//, '').replace(/-/g, ' ').trim()
  return capitalizeFirst(words)
}

function cleanHeading(raw) {
  let title = raw.replace(/^#+\s*/, '').trim()
  title = title.replace(/^Notes\s*[\u2014\u2013-]\s*Prototype\s+/i, '')
  title = title.replace(/^Proto\s*«\s*(.+?)\s*»$/i, '$1')
  title = title.replace(/^Proto\s+/i, '')
  return capitalizeFirst(title.trim())
}

function trimSentence(text, maxLen) {
  if (!text || text.length <= maxLen) return text
  const cut = text.slice(0, maxLen)
  const lastSpace = cut.lastIndexOf(' ')
  return `${(lastSpace > 40 ? cut.slice(0, lastSpace) : cut).replace(/[,;:\s]+$/, '')}…`
}

function stripArchiveSections(markdown) {
  const kept = []
  let skipping = false
  for (const line of markdown.split(/\r?\n/)) {
    if (/^##\s+/.test(line)) {
      skipping = /^##\s+Archives\b/i.test(line)
    }
    if (!skipping) kept.push(line)
  }
  return kept.join('\n')
}

export function extractTickets(markdown, repoSlug = 'betagouv/csplab') {
  const withoutArchives = stripArchiveSections(markdown)
  const withoutCode = withoutArchives
    .replace(/```[\s\S]*?```/g, ' ')
    .replace(/`[^`]*`/g, ' ')
  const withoutPrs = withoutCode.replace(/\bPR\s+#\d+/gi, '')
  const ids = new Set()
  const escapedSlug = repoSlug.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
  const shortRef = new RegExp(`(?:^|[\\s([«])(?:${escapedSlug})?#([1-9]\\d{2,4})\\b`, 'g')
  const urlRef = new RegExp(`https://github\\.com/${escapedSlug}/issues/([1-9]\\d{2,4})\\b`, 'g')

  for (const match of withoutPrs.matchAll(shortRef)) {
    const hashIndex = match.index + match[0].indexOf('#')
    if (match[1].length === 3 && !match[0].includes('/') && !/\b(?:tickets?|issues?|us)\s*$/i.test(withoutPrs.slice(0, hashIndex))) {
      continue
    }
    ids.add(Number(match[1]))
  }
  for (const match of withoutPrs.matchAll(urlRef)) {
    ids.add(Number(match[1]))
  }
  return [...ids].sort((a, b) => a - b)
}

function parseHeaderField(line) {
  const match = line.match(HEADER_FIELD_RE)
  if (!match) return null
  return {
    key: (match[1] ?? match[2]).trim().toLowerCase(),
    value: match[3].trim(),
  }
}

export function parseNotes(markdown, branchName, repoSlug = 'betagouv/csplab') {
  const lines = markdown.split(/\r?\n/)
  let title = slugToTitle(branchName)
  let status = null
  let summary = ''
  let openOptions = ''

  for (const line of lines) {
    if (line.startsWith('# ')) {
      title = cleanHeading(line)
      break
    }
  }

  for (const line of lines.slice(0, 30)) {
    const field = parseHeaderField(line)
    if (!field) continue

    if (field.key === 'statut') {
      status = normalizeStatus(field.value)
    }
    else if (field.key === 'périmètre actif' || field.key === 'perimetre actif' || field.key === 'périmètre' || field.key === 'perimetre') {
      summary = capitalizeFirst(cleanMarkdownInline(field.value))
    }
    else if (field.key === 'options ouvertes') {
      const value = cleanMarkdownInline(field.value)
      if (!/^(?:aucune|aucun|ras|none|-)\.?$/i.test(value)) {
        openOptions = capitalizeFirst(value)
      }
    }
  }

  if (!summary) {
    const variantIdx = lines.findIndex(line => /^##\s+Variante retenue/i.test(line))
    if (variantIdx !== -1) {
      const bodyLines = []
      for (const line of lines.slice(variantIdx + 1)) {
        if (line.startsWith('#')) break
        if (line.trim()) bodyLines.push(line.trim())
        if (bodyLines.length >= 2) break
      }
      if (bodyLines.length) {
        summary = capitalizeFirst(cleanMarkdownInline(bodyLines.join(' ')))
      }
    }
  }

  return {
    title,
    status,
    summary: trimSentence(summary, 155),
    openOptions: trimSentence(openOptions, 130),
    tickets: extractTickets(markdown, repoSlug),
  }
}

export function readStorybookProtoTitle(indexJsonRaw) {
  try {
    const data = JSON.parse(indexJsonRaw)
    const entries = Object.values(data.entries || {})
    const titles = [...new Set(
      entries
        .map(entry => entry.title || '')
        .filter(title => title.startsWith('Prototypes/'))
        .map(title => title.slice('Prototypes/'.length).split('/')[0].trim())
        .filter(Boolean),
    )]
    return titles.length === 1 ? titles[0] : null
  }
  catch {
    return null
  }
}

export function disambiguateFallbackTitles(items) {
  const counts = new Map()
  for (const item of items) {
    if (!item.fromNotes) {
      counts.set(item.title, (counts.get(item.title) ?? 0) + 1)
    }
  }

  return items.map((item) => {
    if (item.fromNotes || (counts.get(item.title) ?? 0) <= 1) return item
    const slug = item.branch.replace(/^proto\//, '')
    const normalizedTitle = item.title
      .normalize('NFD')
      .replace(/\p{Diacritic}/gu, '')
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, '-')
      .replace(/^-|-$/g, '')
    if (slug === normalizedTitle) return item
    const suffix = slug.startsWith(`${normalizedTitle}-`)
      ? slug.slice(normalizedTitle.length + 1).replace(/-/g, ' ')
      : slug.replace(/-/g, ' ')
    return { ...item, title: `${item.title} (${suffix})` }
  })
}

function findNotesForBranch(repo, ref, branchName) {
  const slug = branchName.replace(/^proto\//, '')
  const exactPath = `${PROTOTYPES_DIR}/${slug}/NOTES.md`
  const exact = git(repo, ['show', `${ref}:${exactPath}`], { allowFail: true })
  if (exact !== null) return exact

  const tree = git(repo, ['ls-tree', '-r', '--name-only', ref, `${PROTOTYPES_DIR}/`], { allowFail: true })
  if (!tree) return null
  const notePath = tree
    .split('\n')
    .map(line => line.trim())
    .find(path => path.endsWith('/NOTES.md'))
  if (!notePath) return null
  return git(repo, ['show', `${ref}:${notePath}`], { allowFail: true })
}

export function collectPrototypes(args) {
  const refsRaw = git(args.repo, ['for-each-ref', '--format=%(refname:short)', 'refs/remotes/origin/proto/'])
  const refs = refsRaw.split('\n').map(line => line.trim()).filter(Boolean)

  const items = []
  for (const ref of refs) {
    const branchName = ref.replace(/^origin\//, '')
    const sanitized = sanitizeBranch(branchName)
    const indexJsonRaw = git(
      args.repo,
      ['show', `origin/gh-pages:storybook/branch/${sanitized}/index.json`],
      { allowFail: true },
    )
    if (indexJsonRaw === null) continue

    const updatedIso = git(args.repo, ['show', '-s', '--format=%cs', ref]).trim()
    const notesMd = findNotesForBranch(args.repo, ref, branchName)
    const parsed = notesMd ? parseNotes(notesMd, branchName, args.repoSlug) : null
    const fallbackTitle = readStorybookProtoTitle(indexJsonRaw) ?? slugToTitle(branchName)

    items.push({
      branch: branchName,
      title: parsed?.title ?? fallbackTitle,
      fromNotes: Boolean(notesMd),
      status: parsed?.status ?? (notesMd ? 'en-exploration' : 'reference'),
      summary: parsed?.summary ?? '',
      openOptions: parsed?.openOptions ?? '',
      tickets: parsed?.tickets ?? [],
      updatedIso,
      previewUrl: `${args.pagesUrl}/storybook/branch/${sanitized}/`,
      repoSlug: args.repoSlug,
    })
  }

  const disambiguated = disambiguateFallbackTitles(items)
  disambiguated.sort((a, b) => b.updatedIso.localeCompare(a.updatedIso) || a.title.localeCompare(b.title, 'fr'))
  return disambiguated
}

function formatDateFr(isoDate) {
  const [year, month, day] = isoDate.split('-').map(Number)
  const date = new Date(Date.UTC(year, month - 1, day))
  return new Intl.DateTimeFormat('fr-FR', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
    timeZone: 'UTC',
  }).format(date)
}

export function escapeHtml(value) {
  return String(value)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll('\'', '&#39;')
}

function renderCard(item) {
  const showOpenOptions = item.status === 'a-arbitrer' && item.openOptions
  const ticketsToShow = item.tickets.slice(0, 4)
  const extraTickets = item.tickets.length - ticketsToShow.length

  const summaryHtml = item.summary
    ? `<p class="proto-card__summary">${escapeHtml(item.summary)}</p>`
    : ''

  const openOptionsHtml = showOpenOptions
    ? `<div class="proto-card__open">
            <span class="proto-card__open-label">À trancher</span>
            <p class="proto-card__open-text">${escapeHtml(item.openOptions)}</p>
          </div>`
    : ''

  const ticketsHtml = ticketsToShow.length
    ? `<ul class="proto-card__tickets" aria-label="Tickets GitHub liés">
            ${ticketsToShow.map(num => `<li><a class="proto-card__ticket" href="https://github.com/${escapeHtml(item.repoSlug)}/issues/${num}" target="_blank" rel="noopener noreferrer" title="Ticket #${num} - nouvelle fenêtre">#${num}</a></li>`).join('')}
            ${extraTickets > 0 ? `<li class="proto-card__ticket-more">+${extraTickets}</li>` : ''}
          </ul>`
    : ''

  return `<li class="kanban-column__item">
        <article class="proto-card">
          <header class="proto-card__header">
            <h3 class="proto-card__title">
              <a class="proto-card__link" href="${escapeHtml(item.previewUrl)}" target="_blank" rel="noopener noreferrer" title="${escapeHtml(item.title)} - nouvelle fenêtre">${escapeHtml(item.title)}</a>
            </h3>
            <svg class="proto-card__arrow" width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
              <path d="M16.1716 10.9999L10.8076 5.63589L12.2218 4.22168L20 11.9999L12.2218 19.778L10.8076 18.3638L16.1716 12.9999H4V10.9999H16.1716Z"/>
            </svg>
          </header>
          ${summaryHtml}
          ${openOptionsHtml}
          <footer class="proto-card__footer">
            <time class="proto-card__date" datetime="${escapeHtml(item.updatedIso)}">${escapeHtml(formatDateFr(item.updatedIso))}</time>
            ${ticketsHtml}
          </footer>
        </article>
      </li>`
}

function renderColumn(statusDef, items) {
  const cardsHtml = items.length
    ? `<ul class="kanban-column__cards">
      ${items.map(renderCard).join('\n      ')}
    </ul>`
    : '<p class="kanban-column__empty">Aucun prototype</p>'

  return `<section class="kanban-column kanban-column--${statusDef.key}" aria-labelledby="col-${statusDef.key}">
      <header class="kanban-column__header">
        <h2 id="col-${statusDef.key}" class="kanban-column__title">
          <span>${escapeHtml(statusDef.label)}</span>
          <span class="kanban-column__count" aria-hidden="true">${items.length}</span>
          <span class="sr-only"> (${items.length} prototype${items.length > 1 ? 's' : ''})</span>
        </h2>
      </header>
      ${cardsHtml}
    </section>`
}

export function renderHtml(items, pagesUrl, generatedDateIso, hasFonts = false) {
  const byStatus = new Map(STATUSES.map(status => [status.key, []]))
  for (const item of items) {
    const bucket = byStatus.get(item.status) ?? byStatus.get('reference')
    bucket.push(item)
  }

  const fontPreloads = hasFonts
    ? FONT_FILES.map(file => `<link rel="preload" href="./fonts/${file}" as="font" type="font/woff2" crossorigin>`).join('\n  ')
    : ''

  const fontFaces = hasFonts
    ? `@font-face {
      font-family: 'Marianne';
      font-style: normal;
      font-weight: 400;
      font-display: fallback;
      src: url('./fonts/Marianne-Regular.woff2') format('woff2');
    }
    @font-face {
      font-family: 'Marianne';
      font-style: normal;
      font-weight: 500;
      font-display: fallback;
      src: url('./fonts/Marianne-Medium.woff2') format('woff2');
    }
    @font-face {
      font-family: 'Marianne';
      font-style: normal;
      font-weight: 700;
      font-display: fallback;
      src: url('./fonts/Marianne-Bold.woff2') format('woff2');
    }`
    : ''

  const countLabel = `${items.length} prototype${items.length > 1 ? 's' : ''} en ligne`

  return `<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Prototypes · CSPLab</title>
  ${fontPreloads}
  <style>
    ${fontFaces}

    :root {
      color-scheme: light dark;
      --background-default-grey: #fff;
      --background-default-grey-active: #ededed;
      --background-alt-grey: #f6f6f6;
      --background-contrast-grey: #eee;
      --border-default-grey: #ddd;
      --text-title-grey: #161616;
      --text-default-grey: #3a3a3a;
      --text-mention-grey: #666;
      --text-action-high-blue-france: #000091;
      --text-action-high-blue-france-active: #2323ff;
      --border-plain-info: #0063cb;
      --border-plain-warning: #b34000;
      --border-plain-success: #18753c;
      --text-default-warning: #b34000;
      --csp-focus-ring-color: #0a76f6;

      --csp-font-family: 'Marianne', system-ui, -apple-system, 'Segoe UI', arial, sans-serif;
      --csp-space-1: 0.25rem;
      --csp-space-2: 0.5rem;
      --csp-space-3: 0.75rem;
      --csp-space-4: 1rem;
      --csp-space-5: 1.25rem;
      --csp-space-6: 1.5rem;
      --csp-space-8: 2rem;

      --csp-region-background: var(--background-alt-grey);
      --csp-region-border-color: var(--border-default-grey);
      --csp-surface-background: var(--background-default-grey);
      --csp-surface-border-color: var(--border-default-grey);
      --csp-divider-color: var(--border-default-grey);
      --csp-badge-radius: 0.25rem;
      --csp-kanban-column-accent-width: 3px;
      --csp-raised-shadow: 0 1px 2px rgba(0, 0, 18, 0.04);
      --csp-raised-shadow-hover: 0 0 6px 0 rgba(0, 0, 145, 0.1), 0 4px 12px rgba(0, 0, 18, 0.08);
      --csp-motion-duration-state: 0ms;
      --csp-motion-easing-enter: cubic-bezier(0.33, 1, 0.68, 1);
    }

    @media (prefers-color-scheme: dark) {
      :root {
        --background-default-grey: #161616;
        --background-default-grey-active: #474747;
        --background-alt-grey: #1e1e1e;
        --background-contrast-grey: #242424;
        --border-default-grey: #353535;
        --text-title-grey: #fff;
        --text-default-grey: #cecece;
        --text-mention-grey: #929292;
        --text-action-high-blue-france: #8585f6;
        --text-action-high-blue-france-active: #c6c6fb;
        --border-plain-info: #518fff;
        --border-plain-warning: #fc5d00;
        --border-plain-success: #27a658;
        --text-default-warning: #fc5d00;
        --csp-raised-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
        --csp-raised-shadow-hover: 0 4px 12px rgba(0, 0, 0, 0.5);
      }
    }

    @media (prefers-reduced-motion: no-preference) {
      :root {
        --csp-motion-duration-state: 150ms;
      }
    }

    *,
    *::before,
    *::after {
      box-sizing: border-box;
    }

    .sr-only {
      position: absolute;
      width: 1px;
      height: 1px;
      padding: 0;
      margin: -1px;
      overflow: hidden;
      clip-path: inset(50%);
      white-space: nowrap;
      border: 0;
    }

    body {
      margin: 0;
      min-height: 100vh;
      background-color: var(--background-default-grey);
      color: var(--text-default-grey);
      font-family: var(--csp-font-family);
      font-size: 0.875rem;
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }

    .page-header {
      background-color: var(--background-default-grey);
      border-bottom: 1px solid var(--border-default-grey);
    }

    .page-header__inner {
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      justify-content: space-between;
      gap: var(--csp-space-3) var(--csp-space-6);
      max-width: 90rem;
      margin: 0 auto;
      padding: var(--csp-space-5) clamp(1rem, 1rem + 2vw, 3rem);
    }

    .page-header__heading {
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      gap: var(--csp-space-1) var(--csp-space-4);
    }

    .page-header__title {
      margin: 0;
      color: var(--text-title-grey);
      font-size: 1.5rem;
      font-weight: 700;
      line-height: 1.25;
    }

    .page-header__meta {
      margin: 0;
      color: var(--text-mention-grey);
      font-size: 0.8125rem;
      font-variant-numeric: tabular-nums;
    }

    .page-header__link {
      display: inline-flex;
      align-items: center;
      gap: var(--csp-space-1);
      color: var(--text-action-high-blue-france);
      font-size: 0.875rem;
      font-weight: 500;
      text-decoration: none;
    }

    .page-header__link:hover {
      text-decoration: underline;
      text-underline-offset: 3px;
    }

    .page-header__link:active {
      color: var(--text-action-high-blue-france-active);
    }

    .page-header__link:focus-visible {
      outline: 2px solid var(--csp-focus-ring-color);
      outline-offset: 2px;
    }

    .page-main {
      max-width: 90rem;
      margin: 0 auto;
      padding: var(--csp-space-6) clamp(1rem, 1rem + 2vw, 3rem) var(--csp-space-8);
    }

    .kanban-board {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: var(--csp-space-3);
      align-items: stretch;
    }

    @media (max-width: 63.99rem) {
      .kanban-board {
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }
    }

    @media (max-width: 39.99rem) {
      .kanban-board {
        grid-template-columns: 1fr;
        align-items: start;
      }
    }

    .kanban-column {
      display: flex;
      flex-direction: column;
      gap: var(--csp-space-3);
      min-height: 16rem;
      padding: var(--csp-space-3);
      background-color: var(--csp-region-background);
      border: 1px solid var(--csp-region-border-color);
      border-top: var(--csp-kanban-column-accent-width) solid var(--border-default-grey);
      border-radius: 0;
    }

    @media (max-width: 39.99rem) {
      .kanban-column {
        min-height: 0;
      }
    }

    .kanban-column--en-exploration {
      border-top-color: var(--border-plain-info);
    }

    .kanban-column--a-arbitrer {
      border-top-color: var(--border-plain-warning);
    }

    .kanban-column--valide-dev {
      border-top-color: var(--border-plain-success);
    }

    .kanban-column--reference {
      border-top-color: var(--text-mention-grey);
    }

    .kanban-column__header {
      padding: 0 var(--csp-space-1);
    }

    .kanban-column__title {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: var(--csp-space-2);
      margin: 0;
      color: var(--text-title-grey);
      font-size: 0.9375rem;
      font-weight: 700;
      line-height: 1.3;
    }

    .kanban-column__count {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-width: 1.5rem;
      padding: 0.125rem var(--csp-space-2);
      background-color: var(--background-contrast-grey);
      color: var(--text-default-grey);
      font-size: 0.75rem;
      font-weight: 700;
      line-height: 1.25;
      font-variant-numeric: tabular-nums;
      border-radius: var(--csp-badge-radius);
    }

    .kanban-column__cards {
      display: flex;
      flex-direction: column;
      gap: var(--csp-space-3);
      margin: 0;
      padding: 0;
      list-style: none;
    }

    .kanban-column__item {
      margin: 0;
    }

    .kanban-column__empty {
      margin: 0;
      padding: var(--csp-space-2) var(--csp-space-1);
      color: var(--text-mention-grey);
      font-size: 0.8125rem;
    }

    .proto-card {
      position: relative;
      display: flex;
      flex-direction: column;
      gap: var(--csp-space-2);
      padding: var(--csp-space-3);
      background-color: var(--csp-surface-background);
      box-shadow: var(--csp-raised-shadow), inset 0 0 0 1px var(--csp-surface-border-color);
      border-radius: 0;
      transition:
        background-color var(--csp-motion-duration-state) var(--csp-motion-easing-enter),
        box-shadow var(--csp-motion-duration-state) var(--csp-motion-easing-enter);
    }

    .proto-card:hover:not(:has(.proto-card__ticket:hover)) {
      box-shadow: var(--csp-raised-shadow-hover), inset 0 0 0 1px var(--csp-surface-border-color);
    }

    .proto-card:active:not(:has(.proto-card__ticket:active)) {
      background-color: var(--background-default-grey-active);
    }

    .proto-card:has(.proto-card__link:focus-visible) {
      outline: 2px solid var(--csp-focus-ring-color);
      outline-offset: -2px;
    }

    .proto-card__header {
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: var(--csp-space-2);
    }

    .proto-card__title {
      margin: 0;
      font-size: 0.9375rem;
      font-weight: 700;
      line-height: 1.3;
      min-width: 0;
    }

    .proto-card__link {
      color: var(--text-action-high-blue-france);
      text-decoration: none;
      outline: none;
    }

    .proto-card__link::after {
      content: '';
      position: absolute;
      inset: 0;
    }

    .proto-card:hover:not(:has(.proto-card__ticket:hover)) .proto-card__link {
      text-decoration: underline;
      text-underline-offset: 2px;
    }

    .proto-card:active:not(:has(.proto-card__ticket:active)) .proto-card__link {
      color: var(--text-action-high-blue-france-active);
    }

    .proto-card__arrow {
      flex-shrink: 0;
      margin-top: 0.125rem;
      color: var(--text-action-high-blue-france);
      transition: transform var(--csp-motion-duration-state) var(--csp-motion-easing-enter);
    }

    .proto-card:hover:not(:has(.proto-card__ticket:hover)) .proto-card__arrow {
      transform: translateX(2px);
    }

    .proto-card__summary {
      margin: 0;
      color: var(--text-default-grey);
      font-size: 0.8125rem;
      line-height: 1.45;
      display: -webkit-box;
      -webkit-box-orient: vertical;
      -webkit-line-clamp: 3;
      overflow: hidden;
    }

    .proto-card__open {
      display: flex;
      flex-direction: column;
      gap: 0.125rem;
      padding-top: var(--csp-space-2);
      border-top: 1px solid var(--csp-divider-color);
    }

    .proto-card__open-label {
      color: var(--text-default-warning);
      font-size: 0.75rem;
      font-weight: 700;
      line-height: 1.25;
    }

    .proto-card__open-text {
      margin: 0;
      color: var(--text-default-grey);
      font-size: 0.8125rem;
      line-height: 1.4;
      display: -webkit-box;
      -webkit-box-orient: vertical;
      -webkit-line-clamp: 3;
      overflow: hidden;
    }

    .proto-card__footer {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: var(--csp-space-1) var(--csp-space-2);
      margin-top: var(--csp-space-1);
    }

    .proto-card__date {
      color: var(--text-mention-grey);
      font-size: 0.75rem;
      font-variant-numeric: tabular-nums;
    }

    .proto-card__tickets {
      position: relative;
      z-index: 1;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: var(--csp-space-2);
      margin: 0;
      padding: 0;
      list-style: none;
    }

    .proto-card__ticket {
      color: var(--text-mention-grey);
      font-size: 0.75rem;
      font-weight: 500;
      font-variant-numeric: tabular-nums;
      text-decoration: underline;
      text-underline-offset: 2px;
    }

    .proto-card__ticket:hover {
      color: var(--text-action-high-blue-france);
    }

    .proto-card__ticket:active {
      color: var(--text-action-high-blue-france-active);
    }

    .proto-card__ticket:focus-visible {
      outline: 2px solid var(--csp-focus-ring-color);
      outline-offset: 2px;
    }

    .proto-card__ticket-more {
      color: var(--text-mention-grey);
      font-size: 0.75rem;
      font-variant-numeric: tabular-nums;
    }
  </style>
</head>
<body>
  <header class="page-header">
    <div class="page-header__inner">
      <div class="page-header__heading">
        <h1 class="page-header__title">Prototypes</h1>
        <p class="page-header__meta">${escapeHtml(countLabel)} · mis à jour le ${escapeHtml(formatDateFr(generatedDateIso))}</p>
      </div>
      <a class="page-header__link" href="${escapeHtml(pagesUrl)}/storybook/main/" target="_blank" rel="noopener noreferrer" title="Kit UI (main) - nouvelle fenêtre">
        <span>Kit UI (main)</span>
        <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
          <path d="M10 6V8H5V19H16V14H18V20C18 20.5523 17.5523 21 17 21H4C3.44772 21 3 20.5523 3 20V7C3 6.44772 3.44772 6 4 6H10ZM21 3V11H19L18.9999 6.413L11.2071 14.2071L9.79289 12.7929L17.5849 5H13V3H21Z"/>
        </svg>
      </a>
    </div>
  </header>

  <main class="page-main">
    <div class="kanban-board">
      ${STATUSES.map(status => renderColumn(status, byStatus.get(status.key))).join('\n      ')}
    </div>
  </main>
</body>
</html>
`
}

function main() {
  const args = parseArgs(process.argv.slice(2))
  const outDir = resolve(args.out)
  mkdirSync(outDir, { recursive: true })

  let hasFonts = false
  if (args.fontsDir) {
    const fontsOut = join(outDir, 'fonts')
    mkdirSync(fontsOut, { recursive: true })
    for (const file of FONT_FILES) {
      copyFileSync(join(resolve(args.fontsDir), file), join(fontsOut, file))
    }
    hasFonts = true
  }

  const items = collectPrototypes(args)
  const generatedDateIso = new Date().toISOString().slice(0, 10)
  const html = renderHtml(items, args.pagesUrl, generatedDateIso, hasFonts)
  writeFileSync(join(outDir, 'index.html'), html, 'utf8')
  process.stdout.write(`Generated ${items.length} prototype card(s) in ${join(outDir, 'index.html')}\n`)
}

if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  main()
}
