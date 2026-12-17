const {test, beforeEach, afterEach} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {launch} = require('./playwright.cjs');

let dir, saved;
beforeEach(() => {
  dir = fs.mkdtempSync(path.join(os.tmpdir(), 'walkthrough-playwright-'));
  saved = {npm_config_cache: process.env.npm_config_cache, WALKTHROUGH_PLAYWRIGHT: process.env.WALKTHROUGH_PLAYWRIGHT};
  process.env.npm_config_cache = dir; delete process.env.WALKTHROUGH_PLAYWRIGHT;
});
afterEach(() => {
  for (const [key, value] of Object.entries(saved)) if (value === undefined) delete process.env[key]; else process.env[key] = value;
  fs.rmSync(dir, {recursive: true, force: true});
});
// result: 'ok' opens; anything else is the launch error.
function install(version, result) {
  const home = path.join(dir, '_npx', version, 'node_modules/playwright');
  fs.mkdirSync(home, {recursive: true});
  fs.writeFileSync(path.join(home, 'package.json'), JSON.stringify({name: 'playwright', version, main: 'index.js'}));
  fs.writeFileSync(path.join(home, 'index.js'), `exports.chromium = {async launch(options) {
    if (${JSON.stringify(result)} !== 'ok') throw Error(${JSON.stringify(result)});
    return {version: ${JSON.stringify(version)}, options};
  }};`);
  return home;
}
const gone = version => `browserType.launch: Executable doesn't exist at /browsers/${version}/chrome\nRun npx playwright install`;

test('the newest version with a browser wins', async () => {
  install('1.9.0', 'ok'); install('1.10.0', 'ok'); install('1.11.0', gone('1.11.0'));
  const {browser} = await launch('chromium', {headless: true});
  assert.deepEqual(browser, {version: '1.10.0', options: {headless: true}});
});
test('no usable browser names each missing file', async () => {
  install('1.9.0', gone('1.9.0')); install('1.10.0', gone('1.10.0'));
  await assert.rejects(launch('chromium'), /chromium browser is missing:\n  \/browsers\/1\.10\.0\/chrome\n  \/browsers\/1\.9\.0\/chrome\n/);
});
test('no package is reported as such', async () => {
  await assert.rejects(launch('chromium'), /Playwright not found/);
});
test('another launch error is not hidden by an older version', async () => {
  install('1.9.0', 'ok'); install('1.10.0', 'browser crashed');
  await assert.rejects(launch('chromium'), /browser crashed/);
});
test('WALKTHROUGH_PLAYWRIGHT is the only version tried', async () => {
  install('1.10.0', 'ok');
  process.env.WALKTHROUGH_PLAYWRIGHT = install('1.9.0', 'ok');
  assert.equal((await launch('chromium')).browser.version, '1.9.0');
  process.env.WALKTHROUGH_PLAYWRIGHT = install('1.8.0', gone('1.8.0'));
  await assert.rejects(launch('chromium'), /1\.8\.0/);
});
