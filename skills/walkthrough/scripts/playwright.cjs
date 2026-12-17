'use strict';
// Open a browser with an installed Playwright. Also used by design-pack's check-mermaid.cjs.
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');

function packages() {
  if (process.env.WALKTHROUGH_PLAYWRIGHT) return [process.env.WALKTHROUGH_PLAYWRIGHT];
  const local = [];
  try { local.push(require.resolve('playwright')); } catch (error) { if (error.code !== 'MODULE_NOT_FOUND') throw error; }
  const cache = path.join(process.env.npm_config_cache || path.join(os.homedir(), '.npm'), '_npx');
  const cached = fs.existsSync(cache) ? fs.readdirSync(cache).map(name => path.join(cache, name, 'node_modules/playwright')).filter(p => fs.existsSync(path.join(p, 'package.json'))) : [];
  const version = p => require(path.join(p, 'package.json')).version;
  cached.sort((a, b) => version(b).localeCompare(version(a), undefined, {numeric: true}));
  return [...local, ...cached];
}

// A package update can arrive without its browser, and visible and headless runs use different
// browser files. Only launching shows whether a version works. Any other launch error stops here.
async function launch(name, options) {
  const missing = [];
  for (const source of packages()) {
    const pw = require(source);
    try { return {pw, browser: await pw[name].launch(options)}; } catch (error) {
      const found = /Executable doesn't exist at (.+)/.exec(error.message);
      if (!found) throw error;
      missing.push(found[1].trim());
    }
  }
  if (!missing.length) throw Error('Playwright not found. Set WALKTHROUGH_PLAYWRIGHT to an installed package directory; ask before installing.');
  throw Error(`Playwright is installed, but its ${name} browser is missing:\n${missing.map(file => `  ${file}`).join('\n')}\nSet WALKTHROUGH_PLAYWRIGHT to a version that has its browser; ask before installing one.`);
}
module.exports = {launch};
