// Style blocks reach ESLint as plain text through the Vue blocks processor of @antfu/eslint-config, so declarations are read with a regular expression.
const CSS_WIDE_KEYWORDS = ['inherit', 'initial', 'unset', 'revert', 'revert-layer']
const DECLARATION = /(?<![\w-])([a-z][a-z-]*)\s*:([^;{}]+)(?=[;}])/g
const COMMENT = /\/\*[\s\S]*?\*\//g

export default {
  meta: {
    type: 'suggestion',
    schema: [{ type: 'object', additionalProperties: { type: 'array', items: { type: 'string' } } }],
    messages: { raw: '{{property}}: {{value}} is written as a value; use a CSS variable of the kit.' },
  },
  create(context) {
    const patterns = Object.entries(context.options[0] ?? {}).map(([pattern, allowed]) => [new RegExp(pattern), allowed])
    return {
      Program(node) {
        const text = context.sourceCode.text.replace(COMMENT, comment => comment.replace(/[^\n]/g, ' '))
        for (const match of text.matchAll(DECLARATION)) {
          const [, property, rawValue] = match
          const value = rawValue.trim().replace(/\s*!important$/, '')
          const allowed = patterns.find(([pattern]) => pattern.test(property))?.[1]
          if (!allowed || /var\(|\$/.test(value) || CSS_WIDE_KEYWORDS.includes(value) || allowed.includes(value)) {
            continue
          }
          context.report({
            node,
            loc: context.sourceCode.getLocFromIndex(match.index),
            messageId: 'raw',
            data: { property, value },
          })
        }
      },
    }
  },
}
