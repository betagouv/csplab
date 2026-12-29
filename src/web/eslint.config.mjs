import { readdirSync } from 'node:fs'
import antfu from '@antfu/eslint-config'
import storybook from 'eslint-plugin-storybook'
import testingLibrary from 'eslint-plugin-testing-library'
import noApiModuleMock from './eslint/no-api-module-mock.mjs'
import noRawStyleValue from './eslint/no-raw-style-value.mjs'

const SRC = 'frontend/src'
const TESTS = [`${SRC}/**/*.test.ts`]

function subfolders(path) {
  return readdirSync(new URL(path, import.meta.url), { withFileTypes: true })
    .filter(entry => entry.isDirectory())
    .map(entry => entry.name)
}

const FEATURES = subfolders(`./${SRC}/features`)
const ROOT_FOLDERS = subfolders(`./${SRC}`).filter(folder => !['features', 'app', 'router', 'test'].includes(folder))

const FEATURES_WITH_HANDLERS = readdirSync(new URL(`./${SRC}/test/handlers`, import.meta.url))
  .map(file => file.replace(/\.ts$/, ''))
  .filter(name => FEATURES.includes(name))

const ROOT_FOLDERS_IMPORT_NO_FEATURE = { regex: '^(@/|(\\.\\./)+)features/', message: 'Root folders import no feature; router/ and app/ may.' }

const csplabRules = { rules: { 'no-api-module-mock': noApiModuleMock, 'no-raw-style-value': noRawStyleValue } }

const FEATURE_DEPENDENCIES = {
  'activities': ['agents', 'tags'],
  'candidatures': ['activities', 'recrutements', 'etapes-recrutement', 'messages', 'tags'],
  'etapes-recrutement': ['recrutements'],
  'organismes': ['activities', 'agents'],
  'recrutements': ['activities', 'agents', 'messages'],
  'equipe-recrutement': ['agents', 'recrutements', 'tags'],
}

function assertAcyclic(graph) {
  const done = new Set()
  function visit(feature, path) {
    if (path.includes(feature)) {
      throw new Error(`FEATURE_DEPENDENCIES has a cycle: ${[...path, feature].join(' → ')}`)
    }
    if (done.has(feature)) {
      return
    }
    for (const dependency of graph[feature] ?? []) {
      visit(dependency, [...path, feature])
    }
    done.add(feature)
  }
  Object.keys(graph).forEach(feature => visit(feature, []))
}

assertAcyclic(FEATURE_DEPENDENCIES)

function restrictImports(files, patterns) {
  return {
    files,
    ignores: TESTS,
    rules: {
      'no-restricted-imports': ['error', { patterns }],
    },
  }
}

function restrictFeatureImports(feature) {
  const dependencies = FEATURE_DEPENDENCIES[feature] ?? []
  const otherFeatures = FEATURES.filter(other => other !== feature)
  return restrictImports([`${SRC}/features/${feature}/**`], [
    {
      regex: `^@/features/(?!(${[feature, ...dependencies].join('|')})/)`,
      message: dependencies.length > 0
        ? `${feature} imports no feature other than ${dependencies.join(', ')} (FEATURE_DEPENDENCIES).`
        : `${feature} imports no other feature (FEATURE_DEPENDENCIES).`,
    },
    {
      regex: `^(\\.\\./)+(features/)?(${otherFeatures.join('|')})/`,
      message: 'An import from another feature uses the @/features/ alias.',
    },
  ])
}

export default antfu(
  {
    formatters: {
      css: true,
    },
    stylistic: {
      overrides: {
        'antfu/curly': 'off',
        'antfu/reasonable-newline': 'off',
        'curly': ['error', 'all'],
        'style/brace-style': ['error', 'stroustrup', { allowSingleLine: false }],
      },
    },
    vue: {
      overrides: {
        'vue/no-restricted-syntax': ['error', 'DebuggerStatement', 'LabeledStatement', 'WithStatement', {
          selector: 'IfStatement > :not(BlockStatement).consequent, IfStatement > :not(BlockStatement, IfStatement).alternate',
          message: 'Wrap the body of if and else in braces.',
        }],
      },
    },
    typescript: true,
    toml: false,
    pnpm: false,
    ignores: [
      '.venv/',
      'node_modules/',
      'frontend/storybook-static/',
      '.stryker-tmp/',
      'reports/',
      'frontend/src/types/',
      'presentation/static/api/',
      'presentation/static/css/**',
      'presentation/static/js/**',
      'tests/',
    ],
  },
  {
    files: ['**/*.vue'],
    rules: {
      'vue/max-attributes-per-line': [
        'error',
        {
          singleline: {
            max: 1,
          },
          multiline: {
            max: 1,
          },
        },
      ],
    },
  },
  ...FEATURES.map(restrictFeatureImports),
  {
    files: TESTS,
    plugins: { csplab: csplabRules },
    rules: { 'csplab/no-api-module-mock': ['error', FEATURES_WITH_HANDLERS] },
  },
  {
    files: [`${SRC}/**/*.css`, `${SRC}/**/*.scss`],
    ignores: [`${SRC}/styles/**`],
    plugins: { csplab: csplabRules },
    rules: { 'csplab/no-raw-style-value': ['warn', { '^font-(size|weight)$': [], 'radius$': ['0', '50%'] }] },
  },
  {
    ...testingLibrary.configs['flat/vue'],
    files: TESTS,
    settings: { 'testing-library/custom-renders': ['renderWithApp'] },
  },
  {
    files: TESTS,
    rules: {
      'test/expect-expect': 'error',
      'test/no-conditional-expect': 'error',
      'test/no-disabled-tests': 'error',
      'test/no-standalone-expect': 'error',
      'test/valid-expect': ['error', { maxArgs: 2 }],
    },
  },
  restrictImports(ROOT_FOLDERS.map(folder => `${SRC}/${folder}/**`), [
    ROOT_FOLDERS_IMPORT_NO_FEATURE,
  ]),
  restrictImports([`${SRC}/components/**`], [
    ROOT_FOLDERS_IMPORT_NO_FEATURE,
    { regex: '^(@/|(\\.\\./)+)(api|stores|app)/', message: 'The UI kit imports no api/, stores/ or app/; its callers pass it data and actions.' },
  ]),
  storybook.configs['flat/recommended'],
)
