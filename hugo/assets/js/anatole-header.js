/* Local override of Anatole's navbar behaviour: accessible mobile navigation. */
document.addEventListener('DOMContentLoaded', () => {
  const burger = document.querySelector('.navbar-burger');
  const nav = document.querySelector('nav.nav');
  if (!burger || !nav) return;

  burger.tabIndex = 0;
  burger.setAttribute('aria-controls', 'navMenu');

  const setOpen = (open) => {
    burger.classList.toggle('nav--active', open);
    nav.classList.toggle('nav--active', open);
    burger.setAttribute('aria-expanded', String(open));
  };
  const toggle = () => setOpen(!nav.classList.contains('nav--active'));
  setOpen(false);

  burger.addEventListener('click', toggle);
  burger.addEventListener('keydown', (event) => {
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault();
      toggle();
    }
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && nav.classList.contains('nav--active')) {
      setOpen(false);
      burger.focus();
    }
  });
  window.matchMedia('(min-width: 961px)').addEventListener('change', () => setOpen(false));
});
