document.addEventListener('click', async (event) => {
  const button = (event.target as Element).closest?.<HTMLButtonElement>('[data-favorite-url]')
  if (!button?.dataset.favoriteUrl) {
    return
  }
  const token = document.querySelector<HTMLMetaElement>('meta[name="csrf-token"]')?.content ?? ''
  const response = await fetch(button.dataset.favoriteUrl, {
    method: 'POST',
    headers: { 'Accept': 'application/json', 'X-CSRFToken': token },
  })
  if (!response.ok) {
    return
  }
  const { favorite } = await response.json() as { favorite: boolean }
  button.setAttribute('aria-pressed', String(favorite))
  button.classList.toggle('fr-icon-star-fill', favorite)
  button.classList.toggle('fr-icon-star-line', !favorite)
})
