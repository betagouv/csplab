(() => {
  const root = document.documentElement;
  if (root.classList.contains("w-theme-system")) {
    root.classList.replace("w-theme-system", "w-theme-light");
    const scheme = document.querySelector('meta[name="color-scheme"]');
    if (scheme) scheme.content = "light";
  }
  if (!/\/pages\/(\d+\/edit|add\/[^/]+\/[^/]+\/\d+)\/?$/.test(location.pathname)) {
    return;
  }
  const defaults = {
    "wagtail:side-panel-open": "preview",
    "wagtail:preview-panel-device": "desktop",
    "wagtail:side-panel-width": String(Math.round(window.innerWidth / 2)),
  };
  try {
    for (const [key, value] of Object.entries(defaults)) {
      if (localStorage.getItem(key) === null) localStorage.setItem(key, value);
    }
  } catch {}
})();
