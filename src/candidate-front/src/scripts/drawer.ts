const TRIGGER_SELECTOR = '[data-drawer-open]'
const CLOSE_SELECTOR = '[data-drawer-close]'

let lastTriggerHref: string | null = null

function restoreFocus(): void {
  const trigger = lastTriggerHref
    ? document.querySelector<HTMLElement>(`${TRIGGER_SELECTOR}[href="${CSS.escape(lastTriggerHref)}"]`)
    : null
  lastTriggerHref = null
  trigger?.focus()
}

function open(dialog: HTMLDialogElement): void {
  dialog.addEventListener('click', (event) => {
    if (event.target === dialog || (event.target as Element).closest?.(CLOSE_SELECTOR)) {
      dialog.close()
    }
  })
  dialog.addEventListener('close', () => {
    dialog.remove()
    restoreFocus()
  })
  dialog.showModal()
  requestAnimationFrame(() => dialog.querySelector<HTMLElement>(CLOSE_SELECTOR)?.focus())
}

document.addEventListener('click', async (event) => {
  const trigger = (event.target as Element).closest?.<HTMLAnchorElement>(TRIGGER_SELECTOR)
  if (!trigger) {
    return
  }
  event.preventDefault()
  lastTriggerHref = trigger.getAttribute('href')
  const response = await fetch(trigger.href)
  if (!response.ok) {
    return
  }
  document.body.insertAdjacentHTML('beforeend', await response.text())
  const dialogs = document.querySelectorAll<HTMLDialogElement>('dialog[data-drawer]')
  const dialog = dialogs[dialogs.length - 1]
  if (dialog) {
    open(dialog)
  }
}, { capture: true })

document.addEventListener('astro:before-swap', () => {
  document.querySelectorAll<HTMLDialogElement>('dialog[data-drawer][open]').forEach(dialog => dialog.close())
})
