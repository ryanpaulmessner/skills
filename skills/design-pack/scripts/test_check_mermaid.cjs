const {test, before, after} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {spawnSync} = require('node:child_process');

let dir, bundle, browser;
before(() => {
  dir = fs.mkdtempSync(path.join(os.tmpdir(), 'check-mermaid-test-'));
  bundle = path.join(dir, 'mermaid.min.js');
  fs.writeFileSync(bundle, `const m = {initialize() {}, async render(id, source) {
    if (source.includes('broken')) throw Error('Parse error on line 2');
    return {svg: '<svg></svg>'};
  }};
export default m;
`);
  // Stands in for Playwright. Page functions run in this process.
  browser = path.join(dir, 'browser.cjs');
  fs.writeFileSync(browser, `exports.chromium = {async launch() { return {
    async newPage() {
      globalThis.window = {};
      globalThis.document = {getElementById() {}};
      return {
        async setContent() {},
        async addScriptTag({content}) { new Function('window', content)(globalThis.window); },
        async evaluate(run, arg) { return run(arg); },
      };
    },
    async close() {},
  }; }};
`);
});
after(() => fs.rmSync(dir, {recursive: true, force: true}));

function check(markdown, flags = ['--mermaid', bundle, '--limit', '1']) {
  const file = path.join(dir, 'pack.md');
  fs.writeFileSync(file, markdown);
  const env = {...process.env, WALKTHROUGH_PLAYWRIGHT: browser};
  delete env.MERMAID_JS;
  return spawnSync(process.execPath, [path.join(__dirname, 'check-mermaid.cjs'), file, ...flags], {env, encoding: 'utf8'});
}
const diagram = source => `# Pack\n\n\`\`\`mermaid\n${source}\n\`\`\`\n`;

test('a valid diagram passes', () => {
  const result = check(diagram('flowchart TD\n  A --> B'));
  assert.equal(result.status, 0, result.stderr);
  assert.match(result.stdout, /pack\.md:3 flowchart: ok/);
  assert.match(result.stdout, /^1 blocks, 0 bad\./m);
});

test('a broken diagram fails without hiding a later valid one', () => {
  const result = check(diagram('flowchart TD\n  broken') + diagram('flowchart TD\n  A --> B'));
  assert.equal(result.status, 1, result.stderr);
  assert.match(result.stdout, /pack\.md:3 flowchart: error: Parse error on line 2/);
  assert.match(result.stdout, /^2 blocks, 1 bad\./m);
});

test('a document without diagrams passes', () => {
  const result = check('# Pack\n');
  assert.equal(result.status, 0, result.stderr);
  assert.match(result.stdout, /^0 blocks, 0 bad\./m);
});

test('a missing bundle is named', () => {
  const result = check(diagram('flowchart TD\n  A --> B'), []);
  assert.equal(result.status, 1);
  assert.match(result.stderr, /Supply --mermaid/);
});
