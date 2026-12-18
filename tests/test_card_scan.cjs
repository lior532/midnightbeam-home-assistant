const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const registry = new Map();
const context = {
  HTMLElement: class {},
  customElements: { get: name => registry.get(name), define: (name, cls) => registry.set(name, cls) },
  window: { customCards: [] },
};
vm.runInNewContext(fs.readFileSync('custom_components/midnightbeam/frontend/midnightbeam-card.js', 'utf8'), context);
const Editor = registry.get('midnightbeam-card-editor');

(async () => {
  const calls = [];
  const editor = new Editor();
  editor._message = {textContent: ''};
  editor.load = async () => {};
  editor._hass = {callApi: async (method, path, data) => {
    calls.push({method, path, data});
    if (calls.length === 1) return {type: 'menu', flow_id: 'example-flow'};
    if (calls.length === 2) return {type: 'form', step_id: 'qr_link'};
    return {type: 'create_entry'};
  }};
  await editor.addFromLink('http://tv.example.invalid/#k=example-key');
  assert.equal(calls.length, 3);
  assert.equal(calls[1].data.next_step_id, 'qr_link');
  assert.equal(calls[2].data.pairing_link, 'http://tv.example.invalid/#k=example-key');
  assert.ok(!('pairing_link' in (editor._config || {})));
  assert.match(editor._message.textContent, /Device added/);

  const failed = new Editor();
  const failures = [];
  failed._message = {textContent: ''};
  failed._hass = {callApi: async (method, path, data) => {
    failures.push({method, path});
    if (failures.length === 1) return {type: 'menu', flow_id: 'example-flow'};
    if (failures.length === 2) return {type: 'form', step_id: 'qr_link'};
    if (failures.length === 3) return {type: 'form', errors: {base: 'invalid_link'}};
    return {};
  }};
  await failed.addFromLink('invalid');
  assert.equal(failures[3].method, 'DELETE');
  assert.match(failed._message.textContent, /Pairing failed/);
  console.log('Card pairing flow tests passed');
})().catch(err => { console.error(err); process.exitCode = 1; });
