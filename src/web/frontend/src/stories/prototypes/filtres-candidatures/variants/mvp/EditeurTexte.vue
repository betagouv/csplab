<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import CspIcon from '@/components/base/CspIcon/CspIcon.vue'
import { versHtml, versTexte } from './texteRiche'

// Éditeur de texte des champs longs (Alice, 10/12/2026) : gras, italique, listes à puces et numérotées. Le texte reste
// enregistré en texte simple, avec un balisage léger (« - » pour une puce, « 1. » pour un numéro, **gras**, *italique*) :
// le compteur, l'aperçu candidat et le récapitulatif continuent de fonctionner. Prototype : la mise en forme passe par
// les commandes d'édition du navigateur ; un composant du design system (Tiptap, par exemple) serait à prévoir.
const props = withDefaults(defineProps<{ id?: string, label?: string, rows?: number, placeholder?: string }>(), { rows: 4 })
const texte = defineModel<string>({ default: '' })

const zone = ref<HTMLDivElement>()
let dernier = ''
const actifs = ref<Record<string, boolean>>({})

const OUTILS = [
  { commande: 'bold', icone: 'ri:bold', label: 'Gras' },
  { commande: 'italic', icone: 'ri:italic', label: 'Italique' },
  { commande: 'insertUnorderedList', icone: 'ri:list-unordered', label: 'Liste à puces' },
  { commande: 'insertOrderedList', icone: 'ri:list-ordered', label: 'Liste numérotée' },
] as const

function remplir(valeur: string) {
  if (zone.value) {
    zone.value.innerHTML = versHtml(valeur)
  }
  dernier = valeur
}
function saisir() {
  if (!zone.value) {
    return
  }
  dernier = versTexte(zone.value)
  texte.value = dernier
  majEtat()
}
function majEtat() {
  const sel = document.getSelection()
  if (!zone.value || !sel?.anchorNode || !zone.value.contains(sel.anchorNode)) {
    actifs.value = {}
    return
  }
  actifs.value = Object.fromEntries(OUTILS.map(o => [o.commande, document.queryCommandState(o.commande)]))
}
function appliquer(commande: string) {
  zone.value?.focus()
  document.execCommand('defaultParagraphSeparator', false, 'p')
  document.execCommand(commande)
  saisir()
}
// Collage : texte seul, sans la mise en forme d'origine (Word, page web).
function coller(e: ClipboardEvent) {
  e.preventDefault()
  document.execCommand('insertText', false, e.clipboardData?.getData('text/plain') ?? '')
}
// Raccourcis clavier usuels.
function touche(e: KeyboardEvent) {
  if (!(e.metaKey || e.ctrlKey)) {
    return
  }
  const c = { b: 'bold', i: 'italic' }[e.key.toLowerCase()]
  if (c) {
    e.preventDefault()
    appliquer(c)
  }
}

watch(texte, (v) => {
  if (v !== dernier) {
    remplir(v)
  }
})
onMounted(() => {
  remplir(texte.value)
  document.addEventListener('selectionchange', majEtat)
})
onBeforeUnmount(() => document.removeEventListener('selectionchange', majEtat))
</script>

<template>
  <div class="editeur csp-textarea">
    <div
      class="editeur__outils"
      role="toolbar"
      :aria-label="`Mise en forme${label ? ` : ${label}` : ''}`"
    >
      <button
        v-for="o in OUTILS"
        :key="o.commande"
        type="button"
        class="editeur__outil"
        :class="{ 'editeur__outil--actif': actifs[o.commande] }"
        :aria-pressed="Boolean(actifs[o.commande])"
        :title="o.label"
        :aria-label="o.label"
        @mousedown.prevent
        @click="appliquer(o.commande)"
      >
        <CspIcon
          :name="o.icone"
          :size="16"
        />
      </button>
    </div>
    <div
      :id="id"
      ref="zone"
      class="editeur__zone"
      contenteditable="true"
      role="textbox"
      aria-multiline="true"
      :aria-label="label"
      :data-vide="!texte.trim() ? placeholder ?? '' : undefined"
      :style="{ minHeight: `calc(${props.rows} * 1.5em + 1.25em)` }"
      @input="saisir"
      @paste="coller"
      @keydown="touche"
      @focus="majEtat"
    />
  </div>
</template>

<style scoped lang="scss">
.editeur {
  display: flex;
  flex-direction: column;
  border-radius: var(--csp-field-radius);
  background-color: var(--csp-field-background);
  box-shadow: inset 0 0 0 1px var(--csp-textarea-border, var(--csp-field-border-color));

  &:focus-within {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 2px;
  }
}

.editeur__outils {
  display: flex;
  gap: 2px;
  padding: var(--csp-space-1);
  border-bottom: 1px solid var(--border-default-grey);
}

.editeur__outil {
  display: inline-grid;
  place-items: center;
  width: 2rem;
  height: 2rem;
  padding: 0;
  border: 0;
  border-radius: 0.25rem;
  background: none;
  color: var(--text-default-grey);
  cursor: pointer;

  &:hover {
    background: var(--background-default-grey-hover);
  }

  &:focus-visible {
    outline: 2px solid var(--csp-focus-ring-color);
    outline-offset: 0;
  }

  &--actif {
    background: var(--background-alt-blue-france);
    color: var(--text-action-high-blue-france);
  }
}

.editeur__zone {
  padding: 0.625em 0.875em;
  font-size: 0.875rem;
  line-height: 1.5;
  color: var(--text-default-grey);
  overflow-wrap: anywhere;
  outline: none;

  :deep(p) {
    margin: 0;
  }

  :deep(ul),
  :deep(ol) {
    margin: 0;
    padding-left: 1.5em;
  }

  :deep(ul) {
    list-style: disc;
  }

  :deep(ol) {
    list-style: decimal;
  }

  &[data-vide]::before {
    content: attr(data-vide);
    position: absolute;
    color: var(--text-mention-grey);
    pointer-events: none;
  }
}
</style>
