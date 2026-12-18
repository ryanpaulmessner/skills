const {test} = require('node:test');
const assert = require('node:assert/strict');
const http = require('node:http');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {spawn} = require('node:child_process');
const {launch} = require('./playwright.cjs');

async function runPanelProbe({step2DelayMs = 0, probeTimeoutMs} = {}) {
  const {pw, browser} = await launch('chromium',{headless:!process.env.WALKTHROUGH_HEADED});
  await browser.close();
  const packageFile = Object.values(require.cache).find(module => module.exports === pw).filename;
  const dir = fs.mkdtempSync(path.join(os.tmpdir(),'walkthrough-panel-'));
  const pending = new Set();
  const timers = new Set();
  const body = `<h1 id="ready">Ready</h1>
    <button id="corner" style="position:fixed;right:20px;top:150px" onclick="this.textContent='Clicked'">App control</button>
    <input style="margin-left:500px" id="editor" onkeydown="if (event.key==='Escape') this.dataset.escape=this.value;
      if (event.ctrlKey && event.code==='KeyK') this.dataset.chord=this.dataset.escape">`;
  const server = http.createServer((req,res) => {
    if (req.url === '/slow') {
      res.writeHead(200,{'content-type':'text/html'});
      res.end(`${body}<img src="/delay">`);
      return;
    }
    if (req.url === '/delay') {
      pending.add(res);
      res.on('close',() => pending.delete(res));
      if (Number.isFinite(step2DelayMs)) {
        const timer = setTimeout(() => {
          timers.delete(timer);
          if (!res.destroyed) { res.writeHead(204); res.end(); }
        }, step2DelayMs);
        timers.add(timer);
      }
      return;
    }
    res.writeHead(200,{'content-type':'text/html'});
    res.end(body);
  });
  await new Promise(resolve => server.listen(0,'127.0.0.1',resolve));
  try {
    const file = path.join(dir,'walkthrough.json');
    const steps = [
      {say:'Open',do:['goto /'],check:'#ready'},
      {say:'Focus',do:[step2DelayMs > 0 ? 'goto /slow' : 'goto /','click #editor'],check:'#editor:focus'},
      {say:'Type',do:['press j','press Escape','press Control+K'],check:'#editor[data-chord=j]:focus'},
    ].map(step => ({...step,changed:'New controls',see:'Ready'}));
    fs.writeFileSync(file,JSON.stringify({intro:'Preview',seed:[],steps}));
    const env = {...process.env,WALKTHROUGH_PLAYWRIGHT:packageFile};
    if (probeTimeoutMs === undefined) delete env.WALKTHROUGH_PROBE_TIMEOUT_MS;
    else env.WALKTHROUGH_PROBE_TIMEOUT_MS = String(probeTimeoutMs);
    return await new Promise(resolve => {
      const child = spawn(process.execPath,['--require',path.join(__dirname,'panel-probe.cjs'),path.join(__dirname,'walkthrough.cjs'),'play',file,'--url',`http://127.0.0.1:${server.address().port}`],{env});
      let output = ''; child.stdout.on('data',b => output += b); child.stderr.on('data',b => output += b);
      child.on('close',code => resolve({code,output}));
    });
  } finally {
    for (const timer of timers) clearTimeout(timer);
    for (const res of pending) res.destroy();
    server.close();
    server.closeAllConnections?.();
    fs.rmSync(dir,{recursive:true,force:true});
  }
}

test('panel collapses, changes edges and retains presentation across navigation', {skip:!process.env.WALKTHROUGH_BROWSER_TEST}, async () => {
  const result = await runPanelProbe();
  assert.equal(result.code,0,result.output);
  assert.match(result.output,/PASS collapse/);
});

test('panel waits for Back to become enabled when a step stays busy past 5s', {skip:!process.env.WALKTHROUGH_BROWSER_TEST}, async () => {
  const result = await runPanelProbe({step2DelayMs:6000});
  assert.equal(result.code,0,result.output);
  assert.match(result.output,/PASS collapse/);
});

test('panel fails when Back never becomes enabled', {skip:!process.env.WALKTHROUGH_BROWSER_TEST}, async () => {
  const result = await runPanelProbe({step2DelayMs:Infinity,probeTimeoutMs:1000});
  assert.notEqual(result.code,0,result.output);
  assert.match(result.output,/Timeout 1000ms exceeded/i);
});
