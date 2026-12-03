const POSITION_DECIMALS = 2

/**
 * @param {HTMLElement} button
 * @param {string} text
 * @param {boolean} isError
 */
function showMessage(button, text, isError) {
  const message = document.getElementById(button.dataset.geolocateMessage)
  if (!message) {
    return
  }
  message.textContent = text
  message.classList.toggle('fr-message--error', isError)
}

/**
 * @param {HTMLElement} button
 * @param {GeolocationPosition} position
 */
function usePosition(button, position) {
  const latitude = document.getElementById(button.dataset.geolocateLatitude)
  const longitude = document.getElementById(button.dataset.geolocateLongitude)
  latitude.value = position.coords.latitude.toFixed(POSITION_DECIMALS)
  longitude.value = position.coords.longitude.toFixed(POSITION_DECIMALS)
  showMessage(button, 'Position trouvée. Choisissez une distance maximale.', false)
  latitude.dispatchEvent(new Event('change', { bubbles: true }))
}

document.addEventListener('click', (event) => {
  const button = event.target.closest?.('[data-geolocate]')
  if (!button) {
    return
  }
  if (!navigator.geolocation) {
    showMessage(button, 'Votre navigateur ne permet pas la géolocalisation.', true)
    return
  }
  showMessage(button, 'Recherche de votre position…', false)
  navigator.geolocation.getCurrentPosition(
    position => usePosition(button, position),
    () => showMessage(button, 'Votre position n’a pas pu être déterminée.', true),
    { maximumAge: 600_000, timeout: 10_000 },
  )
})
