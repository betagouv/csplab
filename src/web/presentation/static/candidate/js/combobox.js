const INPUT_SELECTOR = '[data-combobox-input]'
const OPTION_SELECTOR = '[role="option"]'

/** @param {HTMLElement} element */
function parts(element) {
  const root = element.closest('[data-combobox]')
  return {
    root,
    input: root.querySelector(INPUT_SELECTOR),
    listbox: root.querySelector('[role="listbox"]'),
    value: root.querySelector('[data-combobox-value]'),
  }
}

/** @param {ReturnType<typeof parts>} combobox */
function options(combobox) {
  return [...combobox.listbox.querySelectorAll(OPTION_SELECTOR)]
}

/** @param {ReturnType<typeof parts>} combobox */
function isOpen(combobox) {
  return !combobox.listbox.hidden
}

/**
 * @param {ReturnType<typeof parts>} combobox
 * @param {HTMLElement | null} option
 */
function activate(combobox, option) {
  options(combobox).forEach(item => item.setAttribute('aria-selected', String(item === option)))
  if (option) {
    combobox.input.setAttribute('aria-activedescendant', option.id)
    option.scrollIntoView({ block: 'nearest' })
  }
  else {
    combobox.input.removeAttribute('aria-activedescendant')
  }
}

/**
 * @param {ReturnType<typeof parts>} combobox
 * @param {boolean} open
 */
function setOpen(combobox, open) {
  const shown = open && options(combobox).length > 0
  combobox.listbox.hidden = !shown
  combobox.input.setAttribute('aria-expanded', String(shown))
  if (!shown) {
    activate(combobox, null)
  }
}

/**
 * @param {ReturnType<typeof parts>} combobox
 * @param {string} id
 */
function commit(combobox, id) {
  if (combobox.value.value === id) {
    return
  }
  combobox.value.value = id
  combobox.value.dispatchEvent(new Event('change', { bubbles: true }))
}

/**
 * @param {ReturnType<typeof parts>} combobox
 * @param {HTMLElement} option
 */
function choose(combobox, option) {
  combobox.input.value = option.textContent.trim()
  setOpen(combobox, false)
  commit(combobox, option.dataset.value)
}

/**
 * @param {ReturnType<typeof parts>} combobox
 * @param {number} step
 */
function move(combobox, step) {
  const items = options(combobox)
  if (items.length === 0) {
    return
  }
  if (!isOpen(combobox)) {
    setOpen(combobox, true)
  }
  const current = items.findIndex(item => item.getAttribute('aria-selected') === 'true')
  const next = current === -1
    ? (step > 0 ? 0 : items.length - 1)
    : (current + step + items.length) % items.length
  activate(combobox, items[next])
}

document.addEventListener('keydown', (event) => {
  if (!event.target.matches?.(INPUT_SELECTOR)) {
    return
  }
  const combobox = parts(event.target)
  const active = options(combobox).find(item => item.getAttribute('aria-selected') === 'true')
  switch (event.key) {
    case 'ArrowDown':
      event.preventDefault()
      move(combobox, 1)
      break
    case 'ArrowUp':
      event.preventDefault()
      move(combobox, -1)
      break
    case 'Enter':
      if (isOpen(combobox) && active) {
        event.preventDefault()
        choose(combobox, active)
      }
      break
    case 'Escape':
      event.preventDefault()
      if (isOpen(combobox)) {
        setOpen(combobox, false)
      }
      else if (combobox.input.value) {
        combobox.input.value = ''
        commit(combobox, '')
      }
      break
  }
})

document.addEventListener('input', (event) => {
  if (!event.target.matches?.(INPUT_SELECTOR)) {
    return
  }
  const combobox = parts(event.target)
  activate(combobox, null)
  commit(combobox, '')
  if (!combobox.input.value.trim()) {
    setOpen(combobox, false)
  }
})

document.addEventListener('change', (event) => {
  if (event.target.matches?.(INPUT_SELECTOR)) {
    event.stopPropagation()
  }
}, true)

document.addEventListener('mousedown', (event) => {
  if (event.target.closest?.(`[data-combobox] ${OPTION_SELECTOR}`)) {
    event.preventDefault()
  }
})

document.addEventListener('click', (event) => {
  const option = event.target.closest?.(`[data-combobox] ${OPTION_SELECTOR}`)
  if (option) {
    choose(parts(option), option)
  }
})

document.addEventListener('focusout', (event) => {
  if (!event.target.matches?.(INPUT_SELECTOR)) {
    return
  }
  const combobox = parts(event.target)
  if (!combobox.root.contains(event.relatedTarget)) {
    setOpen(combobox, false)
  }
})

document.body.addEventListener('htmx:afterSwap', (event) => {
  const listbox = event.detail?.target
  if (!listbox?.matches?.('[data-combobox] [role="listbox"]')) {
    return
  }
  const combobox = parts(listbox)
  setOpen(combobox, document.activeElement === combobox.input)
})
