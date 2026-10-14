const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const elements = new Map();
const element = id => {
  if (!elements.has(id)) elements.set(id, {
    style: {}, disabled: false, value: '', textContent: '', innerHTML: '',
    addEventListener() {}, click() {}, scrollIntoView() {},
    classList: { add() {}, remove() {}, toggle() {} },
  });
  return elements.get(id);
};
const context = vm.createContext({
  document: { getElementById: element, querySelector: element, querySelectorAll: () => [] },
  window: { addEventListener() {} }, FormData: class { append() {} },
  setTimeout() {}, console,
});
const script = fs.readFileSync('index.html', 'utf8').match(/<script>([\s\S]*?)<\/script>/)[1];
vm.runInContext(script, context);
vm.runInContext('drawDyn = () => {};', context);
const fixture = JSON.parse(fs.readFileSync('analysis.json', 'utf8'));
fixture.global_instruments = [];
context.fixture = fixture;
vm.runInContext('render(fixture)', context);
assert.match(element('keyfacts').innerHTML, /None detected/);

async function run() {
  vm.runInContext('render = () => {};', context);
  let finish;
  let requests = 0;
  context.fetch = () => { requests++; return new Promise(resolve => { finish = resolve; }); };
  const pending = vm.runInContext('runAnalysis({})', context);
  assert.equal(element('browseBtn').disabled, true);
  await vm.runInContext('runAnalysis({})', context);
  assert.equal(requests, 1);
  finish({ ok: false, json: async () => ({ error: 'decoder failed' }) });
  await pending;
  assert.equal(element('progressWrap').style.display, 'block');
  assert.equal(element('progressLabel').textContent, 'failed: decoder failed');
  assert.equal(element('browseBtn').disabled, false);
  assert.equal(element('fileInput').disabled, false);

  context.fetch = async () => ({ ok: false, status: 502, statusText: 'Bad Gateway', json: async () => { throw new SyntaxError(); } });
  await vm.runInContext('runAnalysis({})', context);
  assert.match(element('progressLabel').textContent, /502 Bad Gateway/);

  context.fetch = async () => ({ ok: true, json: async () => ({}) });
  await vm.runInContext('runAnalysis({})', context);
  assert.equal(element('progressWrap').style.display, 'none');
  assert.equal(element('statusText').textContent, 'idle');
  assert.equal(element('browseBtn').disabled, false);
  console.log('Frontend checks passed: empty instruments, duplicate uploads, errors, retry.');
}
run().catch(error => { console.error(error); process.exitCode = 1; });
