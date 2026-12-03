document.body.addEventListener('htmx:configRequest', (event) => {
  if (!event.detail.elt.closest?.('[data-omit-empty-params]')) {
    return
  }
  const parameters = event.detail.parameters
  Object.keys(parameters)
    .filter(name => parameters[name] === '')
    .forEach(name => delete parameters[name])
})
