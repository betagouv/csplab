(() => {
  const root = document.documentElement;
  if (root.classList.contains("w-theme-system")) {
    root.classList.replace("w-theme-system", "w-theme-light");
    document.querySelector('meta[name="color-scheme"]').content = "light";
  }
  if (!/\/snippets\/news\/news\/(add|(copy|edit)\/[^/]+)\/$/.test(location.pathname)) {
    return;
  }
  try {
    // Wagtail stores a width on page load, but this key only once a panel is toggled
    if (localStorage.getItem("wagtail:side-panel-open") !== null) return;
    localStorage.setItem("wagtail:side-panel-open", "preview");
    localStorage.setItem("wagtail:side-panel-width", Math.round(window.innerWidth / 2));
  } catch {}
})();
