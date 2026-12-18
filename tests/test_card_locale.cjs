const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const registry = new Map();
const customElements = {
  get: (name) => registry.get(name),
  define: (name, element) => registry.set(name, element),
};
const context = { HTMLElement: class {}, customElements, window: {} };
vm.runInNewContext(fs.readFileSync('custom_components/midnightbeam/frontend/midnightbeam-card.js', 'utf8'), context);
const card = new (registry.get('midnightbeam-card'))();
card._locale = 'en';
assert.equal(card.t('title'), 'TV Brightness');
assert.equal(card.t('brightness'), 'Screen brightness');
assert.equal(card.t('warm'), 'Warm filter');
card._locale = 'he';
assert.equal(card.t('title'), 'בהירות הטלוויזיה');
assert.equal(card.t('brightness'), 'בהירות המסך');
assert.equal(card.t('warm'), 'גוון חם');
console.log('Card translations passed');
