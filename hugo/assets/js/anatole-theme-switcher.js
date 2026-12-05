/* Local override: toggle the current theme and persist explicit choices. */
(() => {
  const root = document.documentElement;
  const media = window.matchMedia('(prefers-color-scheme: dark)');
  let preference = null;
  try {
    const saved = localStorage.getItem('theme');
    if (saved === 'light' || saved === 'dark') preference = saved;
  } catch (_) {
    // The theme still works when storage is disabled.
  }
  const systemTheme = () => media.matches ? 'dark' : 'light';
  let control;
  const apply = (style) => {
    root.classList.remove('theme--light', 'theme--dark');
    root.classList.add('theme--' + style);
    if (control) control.setAttribute('aria-pressed', String(style === 'dark'));
  };
  apply(preference || systemTheme());

  document.addEventListener('DOMContentLoaded', () => {
    control = document.querySelector('.themeswitch a');
    if (!control) return;
    control.setAttribute('role', 'button');
    control.setAttribute('aria-label', 'Toggle colour theme');
    control.tabIndex = 0;
    apply(preference || systemTheme());
    const toggle = () => {
      preference = root.classList.contains('theme--dark') ? 'light' : 'dark';
      try { localStorage.setItem('theme', preference); } catch (_) {}
      apply(preference);
    };
    control.addEventListener('click', toggle);
    control.addEventListener('keydown', (event) => {
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        toggle();
      }
    });
  });
  media.addEventListener('change', () => {
    if (!preference) apply(systemTheme());
  });
})();
