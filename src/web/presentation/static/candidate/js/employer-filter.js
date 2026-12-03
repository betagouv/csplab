const OPTION_SELECTOR = '[role="option"]'
const ITEM_SELECTOR = '[role="treeitem"]'

function employerFilter() {
  return {
    employerId: '',
    employerName: '',

    init() {
      this.employerId = this.$el.querySelector('[name="employeur"]').value
      this.employerName = this.$el.querySelector('[name="employeur_nom"]').value
    },

    /**
     * @param {string} id
     * @param {string} name
     */
    selectEmployer(id, name) {
      this.employerName = name
      this.commitEmployer(id)
    },

    /** @param {string} id */
    commitEmployer(id) {
      if (this.employerId === id) {
        return
      }
      this.employerId = id
      this.$nextTick(() => {
        this.$refs.employerValue.dispatchEvent(new Event('change', { bubbles: true }))
      })
    },

    /** @param {HTMLElement} element */
    isSelectedEmployer(element) {
      return element.dataset.value === this.employerId
    },
  }
}

function employerCombobox() {
  return {
    open: false,
    activeId: null,
    optionCount: 0,

    get expanded() {
      return this.open && this.optionCount > 0
    },

    options() {
      return [...this.$refs.listbox.querySelectorAll(OPTION_SELECTOR)]
    },

    /** @param {HTMLElement} option */
    isActive(option) {
      return option.id === this.activeId
    },

    /** @param {HTMLElement | undefined} option */
    activate(option) {
      this.activeId = option?.id ?? null
      option?.scrollIntoView({ block: 'nearest' })
    },

    /** @param {boolean} open */
    setOpen(open) {
      this.open = open
      if (!this.expanded) {
        this.activeId = null
      }
    },

    /** @param {number} step */
    move(step) {
      const items = this.options()
      if (items.length === 0) {
        return
      }
      this.setOpen(true)
      const current = items.findIndex(item => item.id === this.activeId)
      const next = current === -1
        ? (step > 0 ? 0 : items.length - 1)
        : (current + step + items.length) % items.length
      this.activate(items[next])
    },

    next() {
      this.move(1)
    },

    previous() {
      this.move(-1)
    },

    /** @param {HTMLElement} option */
    choose(option) {
      this.setOpen(false)
      this.selectEmployer(option.dataset.value, option.textContent.trim())
    },

    /** @param {KeyboardEvent} event */
    chooseActive(event) {
      const active = this.options().find(option => this.isActive(option))
      if (this.expanded && active) {
        event.preventDefault()
        this.choose(active)
      }
    },

    escape() {
      if (this.expanded) {
        this.setOpen(false)
      }
      else if (this.employerName) {
        this.employerName = ''
        this.commitEmployer('')
      }
    },

    onInput() {
      this.activeId = null
      this.commitEmployer('')
      if (!this.employerName.trim()) {
        this.setOpen(false)
      }
    },

    /** @param {FocusEvent} event */
    onFocusOut(event) {
      if (!this.$el.contains(event.relatedTarget)) {
        this.setOpen(false)
      }
    },

    onOptions() {
      this.optionCount = this.options().length
      this.setOpen(document.activeElement === this.$refs.input)
    },
  }
}

function structureTree() {
  return {
    expandedIds: {},
    focusedId: null,

    items() {
      return [...this.$el.querySelectorAll(ITEM_SELECTOR)]
    },

    visibleItems() {
      return this.items().filter(item => !item.parentElement.closest('[role="group"][hidden]'))
    },

    /** @param {HTMLElement} item */
    isExpanded(item) {
      return this.expandedIds[item.id] === true
    },

    /** @param {HTMLElement} group */
    isCollapsedGroup(group) {
      return !this.isExpanded(group.parentElement)
    },

    /** @param {HTMLElement} item */
    tabIndexOf(item) {
      const focused = this.focusedId ?? this.items()[0]?.id
      return item.id === focused ? 0 : -1
    },

    /** @param {HTMLElement} item */
    isParent(item) {
      return item.hasAttribute('aria-expanded')
    },

    /**
     * @param {HTMLElement} item
     * @param {boolean} expanded
     */
    setExpanded(item, expanded) {
      this.expandedIds[item.id] = expanded
      const group = item.querySelector(':scope > [role="group"]')
      if (expanded && group.hasAttribute('hx-get')) {
        group.dispatchEvent(new CustomEvent('tree:expand'))
      }
    },

    /** @param {HTMLElement} item */
    focusItem(item) {
      this.focusedId = item.id
      item.focus()
    },

    /** @param {HTMLElement} item */
    activate(item) {
      if (this.isParent(item)) {
        this.setExpanded(item, !this.isExpanded(item))
      }
      else {
        this.selectEmployer(item.dataset.value, item.textContent.trim())
      }
    },

    /**
     * @param {HTMLElement} item
     * @param {string} key
     */
    target(item, key) {
      const items = this.visibleItems()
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
          if (this.isParent(item) && this.isExpanded(item)) {
            return item.querySelector(`:scope > [role="group"] ${ITEM_SELECTOR}`)
          }
          if (this.isParent(item)) {
            this.setExpanded(item, true)
          }
          return null
        case 'ArrowLeft':
          if (this.isParent(item) && this.isExpanded(item)) {
            this.setExpanded(item, false)
            return null
          }
          return item.parentElement.closest(ITEM_SELECTOR)
      }
      return null
    },

    /** @param {KeyboardEvent} event */
    onKeydown(event) {
      const item = event.target
      if (!item.matches(ITEM_SELECTOR)) {
        return
      }
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault()
        this.activate(item)
        return
      }
      if (!['ArrowDown', 'ArrowUp', 'ArrowRight', 'ArrowLeft', 'Home', 'End'].includes(event.key)) {
        return
      }
      event.preventDefault()
      const next = this.target(item, event.key)
      if (next) {
        this.focusItem(next)
      }
    },

    /** @param {MouseEvent} event */
    onClick(event) {
      const item = event.target.closest(ITEM_SELECTOR)
      if (item) {
        this.focusItem(item)
        this.activate(item)
      }
    },

    /** @param {FocusEvent} event */
    onFocusIn(event) {
      if (event.target.matches(ITEM_SELECTOR)) {
        this.focusedId = event.target.id
      }
    },
  }
}

document.addEventListener('alpine:init', () => {
  window.Alpine.data('employerFilter', employerFilter)
  window.Alpine.data('employerCombobox', employerCombobox)
  window.Alpine.data('structureTree', structureTree)
})
