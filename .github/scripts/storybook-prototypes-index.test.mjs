import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { describe, it } from 'node:test'
import {
  collectPrototypes,
  disambiguateFallbackTitles,
  escapeHtml,
  extractTickets,
  normalizeStatus,
  parseNotes,
  readStorybookProtoTitle,
  renderHtml,
  sanitizeBranch,
} from './storybook-prototypes-index.mjs'

describe('normalizeStatus', () => {
  it('maps accepted French labels, inline markdown and variants to column keys', () => {
    assert.equal(normalizeStatus('En exploration'), 'en-exploration')
    assert.equal(normalizeStatus('**À arbitrer**.'), 'a-arbitrer')
    assert.equal(normalizeStatus('Validé pour le dev (lot janvier)'), 'valide-dev')
    assert.equal(normalizeStatus('Référence'), 'reference')
    assert.equal(normalizeStatus('inconnu'), null)
  })
})

describe('extractTickets', () => {
  it('ignores PR numbers, code spans, hex colors, foreign repos and only the Archives section', () => {
    const md = [
      'Périmètre actif : voir #2455, ticket #713, https://github.com/betagouv/csplab/issues/2824, PR #2924, couleur #666, (#666), [#333], #000, autre/depot#1234, code `#7777`.',
      '```css\ncolor: #333;\n```',
      '## Archives',
      'Ancien ticket #9999.',
      '## Retours PO',
      'Suivi du ticket #3012.',
    ].join('\n')
    assert.deepEqual(extractTickets(md), [713, 2455, 2824, 3012])
  })
})

describe('parseNotes', () => {
  it('reads plain multi-word headers with or without space before colon', () => {
    const md = [
      '# Proto « Clôture d\'un recrutement »',
      '',
      'Statut: À arbitrer',
      'Périmètre actif : parcours de clôture (desktop, mobile).',
      'Options ouvertes : réouverture d\'un recrutement clos.',
    ].join('\n')
    const parsed = parseNotes(md, 'proto/cloture-recrutement')
    assert.equal(parsed.title, 'Clôture d\'un recrutement')
    assert.equal(parsed.status, 'a-arbitrer')
    assert.equal(parsed.summary, 'Parcours de clôture (desktop, mobile).')
    assert.equal(parsed.openOptions, 'Réouverture d\'un recrutement clos.')
  })

  it('reads bold headers including Périmètre without actif', () => {
    const md = [
      '# Notes \u2014 Prototype espace candidat',
      '- **Statut :** En exploration',
      '- **Périmètre :** suivi des candidatures.',
      '- **Options ouvertes :** tri des conversations.',
    ].join('\n')
    const parsed = parseNotes(md, 'proto/espace-candidat')
    assert.equal(parsed.title, 'Espace candidat')
    assert.equal(parsed.status, 'en-exploration')
    assert.equal(parsed.summary, 'Suivi des candidatures.')
    assert.equal(parsed.openOptions, 'Tri des conversations.')
  })

  it('clears open options when NOTES declares none and stops Variante retenue fallback at next heading', () => {
    const md = [
      '# Proto « Gabarit »',
      'Statut : **Validé pour le dev**',
      'Options ouvertes : aucune.',
      '## Variante retenue',
      'Compacte sur une ligne.',
      '## Autre section',
      'Texte hors résumé.',
    ].join('\n')
    const parsed = parseNotes(md, 'proto/gabarit')
    assert.equal(parsed.status, 'valide-dev')
    assert.equal(parsed.openOptions, '')
    assert.equal(parsed.summary, 'Compacte sur une ligne.')
  })
})

describe('readStorybookProtoTitle', () => {
  it('returns the unique Prototypes root title and null on multiple titles or invalid JSON', () => {
    const single = JSON.stringify({
      entries: {
        a: { title: 'Prototypes/Sélection en lot/Écrans' },
        b: { title: 'Prototypes/Sélection en lot/Compositions' },
      },
    })
    const multiple = JSON.stringify({
      entries: {
        a: { title: 'Prototypes/Offres' },
        b: { title: 'Prototypes/Étiquettes' },
      },
    })
    assert.equal(readStorybookProtoTitle(single), 'Sélection en lot')
    assert.equal(readStorybookProtoTitle(multiple), null)
    assert.equal(readStorybookProtoTitle('not-json'), null)
  })
})

describe('disambiguateFallbackTitles', () => {
  it('appends the distinguishing branch suffix when fallback titles collide', () => {
    const result = disambiguateFallbackTitles([
      { branch: 'proto/selection-en-lot', title: 'Sélection en lot', fromNotes: false },
      { branch: 'proto/selection-en-lot-avant', title: 'Sélection en lot', fromNotes: false },
      { branch: 'proto/selection-kanban', title: 'Sélection en lot', fromNotes: false },
    ])
    assert.deepEqual(
      result.map(item => item.title),
      ['Sélection en lot', 'Sélection en lot (avant)', 'Sélection en lot (selection kanban)'],
    )
  })
})

describe('renderHtml', () => {
  it('escapes untrusted text, restricts open options to À arbitrer, omits aria-label on spans and marks external links', () => {
    const html = renderHtml([
      {
        branch: 'proto/test',
        title: 'Proto <script>alert(1)</script>',
        status: 'a-arbitrer',
        summary: 'Résumé court.',
        openOptions: 'Point à trancher.',
        tickets: [2455],
        updatedIso: '2026-12-17',
        previewUrl: 'https://pages.csplab.beta.gouv.fr/storybook/branch/proto-test/',
        repoSlug: 'betagouv/csplab',
      },
      {
        branch: 'proto/valide',
        title: 'Proto validé',
        status: 'valide-dev',
        summary: 'Prêt pour le sprint.',
        openOptions: 'Option masquée hors arbitrage.',
        tickets: [],
        updatedIso: '2026-12-16',
        previewUrl: 'https://pages.csplab.beta.gouv.fr/storybook/branch/proto-valide/',
        repoSlug: 'betagouv/csplab',
      },
    ], 'https://pages.csplab.beta.gouv.fr', '2026-12-17', false)

    assert.equal(escapeHtml('<&>"\''), '&lt;&amp;&gt;&quot;&#39;')
    assert.equal(sanitizeBranch('proto/creation-offre'), 'proto-creation-offre')
    assert.ok(html.includes('Proto &lt;script&gt;alert(1)&lt;/script&gt;'))
    assert.ok(html.includes('Point à trancher.'))
    assert.ok(!html.includes('Option masquée hors arbitrage.'))
    assert.ok(html.includes('Aucun prototype'))
    assert.ok(!html.includes('<span class="kanban-column__count" aria-label='))
    assert.ok(html.includes('title="Ticket #2455 - nouvelle fenêtre"'))
    assert.ok(html.includes('title="Kit UI (main) - nouvelle fenêtre"'))
  })
})

describe('collectPrototypes', () => {
  it('maps missing NOTES to reference, NOTES without Statut to en-exploration and ignores branches without preview', () => {
    const root = mkdtempSync(join(tmpdir(), 'proto-index-test-'))
    const origin = join(root, 'origin.git')
    const work = join(root, 'work')
    const git = (cwd, ...args) => execFileSync('git', ['-C', cwd, ...args], { stdio: 'pipe' })

    try {
      execFileSync('git', ['init', '--bare', '-b', 'main', origin], { stdio: 'pipe' })
      execFileSync('git', ['clone', origin, work], { stdio: 'pipe' })
      git(work, 'config', 'user.name', 'Test')
      git(work, 'config', 'user.email', 'test@example.gouv.fr')

      writeFileSync(join(work, 'README.md'), 'init\n')
      git(work, 'add', '.')
      git(work, 'commit', '-m', 'init')
      git(work, 'push', '-u', 'origin', 'main')

      git(work, 'checkout', '-b', 'proto/avec-notes', 'main')
      const notesDir = join(work, 'src/web/frontend/src/stories/prototypes/avec-notes')
      mkdirSync(notesDir, { recursive: true })
      writeFileSync(join(notesDir, 'NOTES.md'), '# Proto « Espace candidat »\n\nPérimètre actif : suivi.\n')
      git(work, 'add', '.')
      git(work, 'commit', '-m', 'add notes')
      git(work, 'push', '-u', 'origin', 'proto/avec-notes')

      git(work, 'checkout', '-b', 'proto/sans-notes', 'main')
      writeFileSync(join(work, 'touch.txt'), 'ok\n')
      git(work, 'add', '.')
      git(work, 'commit', '-m', 'no notes')
      git(work, 'push', '-u', 'origin', 'proto/sans-notes')

      git(work, 'checkout', '-b', 'proto/sans-preview', 'main')
      writeFileSync(join(work, 'draft.txt'), 'draft\n')
      git(work, 'add', '.')
      git(work, 'commit', '-m', 'no preview')
      git(work, 'push', '-u', 'origin', 'proto/sans-preview')

      git(work, 'checkout', '--orphan', 'gh-pages')
      git(work, 'rm', '-rf', '.')
      for (const [slug, title] of [['proto-avec-notes', 'Espace candidat'], ['proto-sans-notes', 'Ancienne démo']]) {
        const dir = join(work, 'storybook/branch', slug)
        mkdirSync(dir, { recursive: true })
        writeFileSync(join(dir, 'index.json'), JSON.stringify({ entries: { a: { title: `Prototypes/${title}` } } }))
      }
      git(work, 'add', '.')
      git(work, 'commit', '-m', 'publish previews')
      git(work, 'push', '-u', 'origin', 'gh-pages')
      git(work, 'fetch', 'origin')

      const items = collectPrototypes({
        repo: work,
        pagesUrl: 'https://pages.example.gouv.fr',
        repoSlug: 'betagouv/csplab',
      })

      assert.equal(items.length, 2)
      const byBranch = new Map(items.map(item => [item.branch, item]))
      assert.equal(byBranch.get('proto/avec-notes')?.status, 'en-exploration')
      assert.equal(byBranch.get('proto/avec-notes')?.title, 'Espace candidat')
      assert.equal(byBranch.get('proto/avec-notes')?.summary, 'Suivi.')
      assert.equal(byBranch.get('proto/sans-notes')?.status, 'reference')
      assert.equal(byBranch.get('proto/sans-notes')?.title, 'Ancienne démo')
      assert.equal(byBranch.has('proto/sans-preview'), false)
    }
    finally {
      rmSync(root, { recursive: true, force: true })
    }
  })
})
