const TREE_SELECTOR = '[data-tree]'
const ITEM_SELECTOR = '[role="treeitem"]'

/** @param {HTMLElement} item */
function groupOf(item) {
  return item.querySelector(':scope > [role="group"]')
}

/** @param {HTMLElement} item */
function isParent(item) {
  return item.hasAttribute('aria-expanded')
}

/** @param {HTMLElement} item */
function isExpanded(item) {
  return item.getAttribute('aria-expanded') === 'true'
}

/** @param {HTMLElement} tree */
function visibleItems(tree) {
  return [...tree.querySelectorAll(ITEM_SELECTOR)]
    .filter(item => !item.parentElement.closest('[role="group"][hidden]'))
}

/** @param {HTMLElement} item */
function focusItem(item) {
  const tree = item.closest(TREE_SELECTOR)
  tree.querySelectorAll(ITEM_SELECTOR).forEach(other => other.setAttribute('tabindex', '-1'))
  item.setAttribute('tabindex', '0')
  item.focus()
}

/**
 * @param {HTMLElement} item
 * @param {boolean} expanded
 */
function setExpanded(item, expanded) {
  const group = groupOf(item)
  item.setAttribute('aria-expanded', String(expanded))
  group.hidden = !expanded
  if (expanded && group.hasAttribute('hx-get')) {
    group.dispatchEvent(new CustomEvent('tree:expand'))
  }
}

/** @param {HTMLElement} leaf */
function select(leaf) {
  const tree = leaf.closest(TREE_SELECTOR)
  tree.querySelectorAll('[aria-selected]').forEach(item => item.setAttribute('aria-selected', 'false'))
  leaf.setAttribute('aria-selected', 'true')
  const label = document.getElementById(tree.dataset.treeLabel)
  if (label) {
    label.value = leaf.textContent.trim()
  }
  const value = document.getElementById(tree.dataset.treeValue)
  value.value = leaf.dataset.value
  value.dispatchEvent(new Event('change', { bubbles: true }))
}

/** @param {HTMLElement} item */
function activate(item) {
  if (isParent(item)) {
    setExpanded(item, !isExpanded(item))
  }
  else {
    select(item)
  }
}

/**
 * @param {HTMLElement} item
 * @param {string} key
 */
function target(item, key) {
  const items = visibleItems(item.closest(TREE_SELECTOR))
  const index = items.indexOf(item)
  switch (key) {
    case 'ArrowDown':
      return items[index + 1]
    case 'ArrowUp':
      return items[index - 1]
    case 'Home':
      return items[0]
    case 'End':
      return items[items.length - 1]
    case 'ArrowRight':
      if (isParent(item) && isExpanded(item)) {
        return groupOf(item).querySelector(ITEM_SELECTOR)
      }
      if (isParent(item)) {
        setExpanded(item, true)
      }
      return null
    case 'ArrowLeft':
      if (isParent(item) && isExpanded(item)) {
        setExpanded(item, false)
        return null
      }
      return item.parentElement.closest(ITEM_SELECTOR)
  }
  return null
}

document.addEventListener('keydown', (event) => {
  const item = event.target.closest?.(`${TREE_SELECTOR} ${ITEM_SELECTOR}`)
  if (!item || event.target !== item) {
    return
  }
  if (event.key === 'Enter' || event.key === ' ') {
    event.preventDefault()
    activate(item)
    return
  }
  if (!['ArrowDown', 'ArrowUp', 'ArrowRight', 'ArrowLeft', 'Home', 'End'].includes(event.key)) {
    return
  }
  event.preventDefault()
  const next = target(item, event.key)
  if (next) {
    focusItem(next)
  }
})

document.addEventListener('click', (event) => {
  const item = event.target.closest?.(`${TREE_SELECTOR} ${ITEM_SELECTOR}`)
  if (!item) {
    return
  }
  focusItem(item)
  activate(item)
})

document.body.addEventListener('htmx:afterSwap', (event) => {
  const group = event.detail?.target
  const tree = group?.closest?.(TREE_SELECTOR)
  if (!tree) {
    return
  }
  const selected = document.getElementById(tree.dataset.treeValue)?.value
  group.querySelectorAll(ITEM_SELECTOR).forEach((leaf) => {
    leaf.setAttribute('aria-selected', String(leaf.dataset.value === selected))
  })
})
