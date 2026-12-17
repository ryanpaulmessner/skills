#!/usr/bin/env node
'use strict';
// Draw every Mermaid block of a Markdown file with the Mermaid build the reader uses, headless,
// with a time limit for each block. Exit 1 when a block does not parse, does not draw or hangs.
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');

function playwright() {
  if (process.env.WALKTHROUGH_PLAYWRIGHT) return require(process.env.WALKTHROUGH_PLAYWRIGHT);
  try { return require('playwright'); } catch (error) { if (error.code !== 'MODULE_NOT_FOUND') throw error; }
  const cache = path.join(process.env.npm_config_cache || path.join(os.homedir(), '.npm'), '_npx');
  const found = fs.existsSync(cache) ? fs.readdirSync(cache).map(n => path.join(cache, n, 'node_modules/playwright')).filter(p => fs.existsSync(path.join(p, 'package.json'))) : [];
  found.sort((a, b) => require(path.join(b, 'package.json')).version.localeCompare(require(path.join(a, 'package.json')).version, undefined, {numeric: true}));
  if (found.length) return require(found[0]);
  throw Error('Playwright not found. Set WALKTHROUGH_PLAYWRIGHT to an installed package directory; ask before installing.');
}

function args(argv) {
  const out = {files: [], limit: 15000, mermaid: process.env.MERMAID_JS, browser: 'chromium'};
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--mermaid') out.mermaid = argv[++i];
    else if (argv[i] === '--limit') out.limit = Number(argv[++i]) * 1000;
    else if (argv[i] === '--browser') out.browser = argv[++i];
    else out.files.push(argv[i]);
  }
  if (!out.files.length) { console.error('usage: check-mermaid <file.md>... [--mermaid <mermaid.min.js>] [--limit <seconds>] [--browser chromium|firefox]'); process.exit(2); }
  if (!out.mermaid) throw Error('Supply --mermaid <mermaid.min.js> or set MERMAID_JS to the reader bundle.');
  return out;
}

function blocks(text) {
  const out = []; const lines = text.split('\n'); let start = -1;
  lines.forEach((line, i) => {
    if (start < 0 && /^\s*```mermaid\s*$/.test(line)) start = i;
    else if (start >= 0 && /^\s*```\s*$/.test(line)) { out.push({line: start + 1, source: lines.slice(start + 1, i).join('\n')}); start = -1; }
  });
  if (!out.mermaid) throw Error('Supply --mermaid <mermaid.min.js> or set MERMAID_JS to the reader bundle.');
  return out;
}

(async () => {
  const opt = args(process.argv.slice(2));
  const lib = fs.readFileSync(opt.mermaid, 'utf8').replace(/export default ([\w.$]+);\s*$/, 'window.__mermaid = $1;');
  const readme = opt.mermaid.replace(/\.min\.js$/, '.README.md');
  const version = fs.existsSync(readme) ? ((fs.readFileSync(readme, 'utf8').match(/Mermaid \*\*([\d.]+)\*\*/) || [])[1] || 'unknown version') : 'unknown version';
  const pw = playwright();
  let bad = 0, total = 0;
  for (const file of opt.files) {
    for (const block of blocks(fs.readFileSync(file, 'utf8'))) {
      total++;
      const kind = block.source.trim().split(/\s/)[0];
      // A new browser for each block: a block that hangs the page must not stop the next one.
      const browser = await pw[opt.browser].launch({headless: true});
      let result;
      try {
        const page = await browser.newPage({viewport: {width: 1440, height: 900}});
        await page.setContent('<!doctype html><html><body><div id="t"></div></body></html>');
        await page.addScriptTag({content: lib});
        const started = Date.now();
        result = await Promise.race([
          page.evaluate(async source => {
            const m = window.__mermaid;
            m.initialize({startOnLoad: false, securityLevel: 'strict', suppressErrorRendering: true, htmlLabels: false, flowchart: {htmlLabels: false}});
            try { const {svg} = await m.render('check', source, document.getElementById('t')); return svg.includes('<svg') ? 'ok' : 'error: no drawing was made'; }
            catch (e) { return 'error: ' + String(e && e.message || e).split('\n')[0].slice(0, 200); }
          }, block.source),
          new Promise(resolve => setTimeout(() => resolve('hang'), opt.limit)),
        ]);
        if (result === 'ok') result = `ok ${Date.now() - started} ms`;
        else if (result === 'hang') result = `HANG: no result in ${opt.limit / 1000} s`;
      } catch (e) { result = 'error: ' + String(e.message).split('\n')[0].slice(0, 200); }
      browser.close().catch(() => {});
      if (!result.startsWith('ok')) bad++;
      console.log(`${file}:${block.line} ${kind}: ${result}`);
    }
  }
  console.log(`${total} blocks, ${bad} bad. Mermaid ${version} (${opt.mermaid}), ${opt.browser}.`);
  process.exit(bad ? 1 : 0);
})();
