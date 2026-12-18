const test = require('node:test');
const assert = require('node:assert/strict');
const { withoutRepeatedTitle } = require('../web/reader-source.js');

test('source view omits only an exact repeated first-line title', () => {
  assert.equal(withoutRepeatedTitle('Релиз 7.2.1\n\nСведения о релизе.', 'Релиз 7.2.1'), 'Сведения о релизе.');
});

test('source view preserves source text when first line differs', () => {
  assert.equal(withoutRepeatedTitle('Новая редакция\nСведения о релизе.', 'Релиз 7.2.1'), 'Новая редакция\nСведения о релизе.');
});
