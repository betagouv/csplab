import { mountOffersIsland } from './mount'

const root = document.querySelector<HTMLElement>('[data-offers-island]')
if (root) {
  void mountOffersIsland(root)
}
