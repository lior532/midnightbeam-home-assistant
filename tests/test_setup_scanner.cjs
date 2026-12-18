const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const html = fs.readFileSync('custom_components/midnightbeam/frontend/scan.html', 'utf8');
const js = html.split('<script>')[1].split('</script>')[0];
const events = {};
const elements = Object.fromEntries(['start', 'stop', 'video', 'status'].map(id => [id, {
  addEventListener: (name, cb) => { events[id + ':' + name] = cb; },
  play: async () => {}, textContent: '', hidden: true, srcObject: null,
}]));
let stopped = 0, sent, closed = false, replaced;
const context = {
  location: {hash: '#temporary-capability', pathname: '/midnightbeam/scan.html'},
  history: {replaceState: (_a, _b, path) => { replaced = path; }},
  document: {getElementById: id => elements[id]},
  window: {isSecureContext: true, BarcodeDetector: true, addEventListener: () => {}, close: () => { closed = true; }},
  navigator: {mediaDevices: {getUserMedia: async () => ({getTracks: () => [{stop: () => stopped++}]})}},
  BarcodeDetector: class { async detect() { return [{rawValue: 'http://tv.example.invalid/#k=example-key'}]; } },
  fetch: async (url, args) => { sent = {url, args}; return {ok: true}; },
  setTimeout,
};
vm.runInNewContext(js, context);
(async () => {
  await events['start:click']();
  assert.equal(replaced, '/midnightbeam/scan.html');
  assert.equal(sent.url, '/api/midnightbeam/scan');
  assert.equal(sent.args.method, 'POST');
  const body = JSON.parse(sent.args.body);
  assert.equal(body.token, 'temporary-capability');
  assert.equal(body.link, 'http://tv.example.invalid/#k=example-key');
  assert.equal(stopped, 1);
  assert.equal(closed, true);
  console.log('Setup camera scan simulation passed');
})().catch(err => {console.error(err); process.exitCode = 1;});
