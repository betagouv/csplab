const POSITION_DECIMALS = 2

function geolocate() {
  return {
    message: '',
    isError: false,

    init() {
      this.message = this.$el.querySelector('.fr-message').textContent.trim()
    },

    /**
     * @param {string} text
     * @param {boolean} isError
     */
    showMessage(text, isError) {
      this.message = text
      this.isError = isError
    },

    /** @param {GeolocationPosition} position */
    usePosition(position) {
      this.$refs.latitude.value = position.coords.latitude.toFixed(POSITION_DECIMALS)
      this.$refs.longitude.value = position.coords.longitude.toFixed(POSITION_DECIMALS)
      this.showMessage('Position trouvée. Choisissez une distance maximale.', false)
      this.$refs.latitude.dispatchEvent(new Event('change', { bubbles: true }))
    },

    locate() {
      if (!navigator.geolocation) {
        this.showMessage('Votre navigateur ne permet pas la géolocalisation.', true)
        return
      }
      this.showMessage('Recherche de votre position…', false)
      navigator.geolocation.getCurrentPosition(
        position => this.usePosition(position),
        () => this.showMessage('Votre position n’a pas pu être déterminée.', true),
        { maximumAge: 600_000, timeout: 10_000 },
      )
    },
  }
}

document.addEventListener('alpine:init', () => {
  window.Alpine.data('geolocate', geolocate)
})
