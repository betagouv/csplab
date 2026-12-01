import { resolve } from 'node:path'
import { parserPlain } from '@antfu/eslint-config'
import { ESLint, RuleTester } from 'eslint'
import { describe, expect, it } from 'vitest'
import noRawStyleValue from '../../../../eslint/no-raw-style-value.mjs'

RuleTester.describe = describe
RuleTester.it = it

const OPTIONS = [{ '^font-(size|weight)$': [], 'radius$': ['0', '50%'] }]

new RuleTester({ languageOptions: { parser: parserPlain } }).run('no-raw-style-value', noRawStyleValue, {
  valid: [
    { code: '.a { font-size: var(--csp-font-size-sm); }', options: OPTIONS },
    { code: '.a { border-radius: 50%; border-start-start-radius: 0; }', options: OPTIONS },
    { code: '.a { font-weight: inherit; }', options: OPTIONS },
    { code: '.a { --csp-badge-radius: 0.25rem; }', options: OPTIONS },
    { code: '.a { padding: 4px; }', options: OPTIONS },
    { code: '/* font-size: 12px; */', options: OPTIONS },
    { code: '.a { font-size: $size; }', options: OPTIONS },
    { code: '.a { border-radius: #{$radius}; }', options: OPTIONS },
  ],
  invalid: [
    { code: '.a { font-size: 0.75rem; }', options: OPTIONS, errors: [{ messageId: 'raw', data: { property: 'font-size', value: '0.75rem' } }] },
    { code: '.a {\n  font-weight: 600 !important;\n}', options: OPTIONS, errors: [{ messageId: 'raw', line: 2 }] },
    { code: '.a { border-top-left-radius: 2px }', options: OPTIONS, errors: [{ messageId: 'raw' }] },
  ],
})

describe('eslint configuration', () => {
  it('warns on a raw value in the style block of a component', async () => {
    const eslint = new ESLint({ cwd: resolve(import.meta.dirname, '../../../..') })
    const code = '<template><p /></template>\n\n<style scoped lang="scss">\n.a {\n  font-size: 0.75rem;\n}\n</style>\n'
    const results = await eslint.lintText(code, { filePath: 'frontend/src/components/base/Probe/Probe.vue' })
    const messages = results.flatMap(result => result.messages).filter(message => message.ruleId === 'csplab/no-raw-style-value')
    expect(messages).toEqual([expect.objectContaining({ severity: 1, line: 5 })])
  })

  it('leaves the style sheets of styles/ alone', async () => {
    const eslint = new ESLint({ cwd: resolve(import.meta.dirname, '../../../..') })
    const results = await eslint.lintText(':root {\n  font-size: 1rem;\n}\n', { filePath: 'frontend/src/styles/probe.css' })
    const ruleIds = results.flatMap(result => result.messages).map(message => message.ruleId)
    expect(ruleIds).not.toContain('csplab/no-raw-style-value')
  })
})
