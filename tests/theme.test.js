const test = require('node:test');
const assert = require('node:assert/strict');
const { createThemeController } = require('../web/theme.js');

function fixture(saved, systemDark) {
  const values = new Map(saved === undefined ? [] : [['regcontrol-theme', saved]]);
  const buttons = ['system', 'light', 'dark'].map(choice => ({
    dataset: { themeChoice: choice },
    attributes: {},
    setAttribute(name, value) { this.attributes[name] = value; },
    addEventListener(name, handler) { this[name] = handler; },
  }));
  const document = {
    documentElement: {
      dataset: {},
      attributes: {},
      setAttribute(name, value) { this.attributes[name] = value; },
    },
    querySelectorAll() { return buttons; },
  };
  const media = {
    matches: systemDark,
    addEventListener(name, handler) { this[name] = handler; },
  };
  const storage = {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
  return { document, media, storage, buttons, values };
}

test('system theme follows OS change and marks the chosen control', () => {
  const f = fixture('system', true);
  const controller = createThemeController(f);
  assert.equal(f.document.documentElement.dataset.theme, 'dark');
  assert.equal(f.buttons[0].attributes['aria-pressed'], 'true');
  f.media.matches = false;
  f.media.change();
  assert.equal(f.document.documentElement.dataset.theme, 'light');
  assert.equal(controller.choice(), 'system');
});

test('manual theme persists and is not changed by OS', () => {
  const f = fixture(undefined, false);
  createThemeController(f);
  f.buttons[2].click();
  assert.equal(f.document.documentElement.dataset.theme, 'dark');
  assert.equal(f.document.documentElement.attributes['data-bs-theme'], 'dark');
  assert.equal(f.values.get('regcontrol-theme'), 'dark');
  assert.equal(f.buttons[2].attributes['aria-pressed'], 'true');
  f.media.matches = true;
  f.media.change();
  assert.equal(f.document.documentElement.dataset.theme, 'dark');
});

test('invalid stored theme falls back to system', () => {
  const f = fixture('broken', false);
  const controller = createThemeController(f);
  assert.equal(controller.choice(), 'system');
  assert.equal(f.document.documentElement.dataset.theme, 'light');
});
