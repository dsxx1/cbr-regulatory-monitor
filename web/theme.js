'use strict';

function createThemeController({ document, storage, media }) {
  const key = 'regcontrol-theme';
  const choices = new Set(['system', 'light', 'dark']);
  let selected = 'system';
  try {
    const stored = storage.getItem(key);
    if (choices.has(stored)) selected = stored;
  } catch (_) { /* Private browsing may block local storage. */ }
  const buttons = Array.from(document.querySelectorAll('[data-theme-choice]'));

  function apply() {
    const active = selected === 'system' ? (media.matches ? 'dark' : 'light') : selected;
    document.documentElement.dataset.theme = active;
    document.documentElement.setAttribute('data-bs-theme', active);
    for (const button of buttons) {
      button.setAttribute('aria-pressed', String(button.dataset.themeChoice === selected));
    }
  }

  function choose(next) {
    if (!choices.has(next)) return;
    selected = next;
    try { storage.setItem(key, next); } catch (_) { /* Theme still works this session. */ }
    apply();
  }

  for (const button of buttons) {
    button.addEventListener('click', () => choose(button.dataset.themeChoice));
  }
  media.addEventListener('change', () => { if (selected === 'system') apply(); });
  apply();
  return { choice: () => selected, choose };
}

if (typeof module !== 'undefined' && module.exports) module.exports = { createThemeController };
if (typeof document !== 'undefined') {
  const media = window.matchMedia('(prefers-color-scheme: dark)');
  window.regcontrolTheme = createThemeController({ document, storage: window.localStorage, media });
}
