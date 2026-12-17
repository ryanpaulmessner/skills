const {test} = require('node:test');
const assert = require('node:assert/strict');
const http = require('node:http');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {spawn} = require('node:child_process');
const {playwright} = require('./browser.cjs');
const browserTest = {skip:!process.env.WALKTHROUGH_BROWSER_TEST};

async function record(t, html, steps, viewport) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(),'walkthrough-test-'));
  const server = http.createServer((req,res) => res.writeHead(200,{"Content-Type":"text/html"}).end(html));
  await new Promise(r => server.listen(0,'127.0.0.1',r));
  t.after(() => { server.close(); fs.rmSync(dir,{recursive:true,force:true}); });
  const file = path.join(dir,'walkthrough.json');
  fs.writeFileSync(file,JSON.stringify({intro:'Try it',seed:[],steps}));
  const flags = viewport ? ['--viewport',viewport] : [];
  return new Promise((resolve,reject) => {
    const child = spawn(process.execPath,[path.join(__dirname,'walkthrough.cjs'),'record',file,
      '--url',`http://127.0.0.1:${server.address().port}`,'--out',dir,...flags]);
    let stdout = '', stderr = '';
    child.stdout.on('data',b => stdout += b);
    child.stderr.on('data',b => stderr += b);
    child.on('error',reject);
    child.on('close',code => resolve({code,stdout,stderr}));
  });
}

async function dimensions(file) {
  const browser = await playwright().chromium.launch();
  try {
    const page = await browser.newPage();
    return await page.evaluate(data => new Promise((resolve,reject) => {
      const video = document.createElement('video');
      video.onloadedmetadata = () => resolve([video.videoWidth,video.videoHeight]);
      video.onerror = () => reject(Error('Unreadable recording'));
      video.src = 'data:video/webm;base64,' + data;
    }),fs.readFileSync(file,'base64'));
  } finally { await browser.close(); }
}

for (const [viewport,selector] of [[null,'#ready'],['390x844','#ready'],['390x844','#removed'],[null,'#removed']]) {
  test(`record ${viewport || 'default'} prints one saved path for ${selector}`,browserTest,async t => {
    const page = `<input id="editor" oninput="if (this.value==='j') this.id='ready'">
      <script>document.body.dataset.size = innerWidth+'x'+innerHeight</script>`;
    const check = selector === '#removed' ? selector : `body[data-size="${viewport || '1440x900'}"] #ready:focus`;
    const result = await record(t,page,[{say:'Show saved editor',changed:'New',do:['goto /','click #editor','press j'],see:'Editor ready',check}],viewport);
    if (selector === '#removed') {
      assert.equal(result.code,1);
      assert.match(result.stderr,/Step 1 "Show saved editor" failed \(check: #removed\)/);
    } else {
      assert.equal(result.code,0,result.stderr);
      assert.equal(result.stderr,'');
    }
    assert.match(result.stdout,/^[^\r\n]+\.webm\n$/);
    const video = result.stdout.trimEnd();
    assert.ok(path.isAbsolute(video));
    assert.match(path.basename(video),viewport ? /-390x844\.webm$/ : /^[a-zA-Z0-9@]+\.webm$/);
    assert.ok(fs.statSync(video).size > 0);
    assert.deepEqual(await dimensions(video),viewport ? [390,844] : [1440,900]);
  });
}
test('a recording step can move the panel off an app control it covers', browserTest, async t => {
  const page = `<button id="target" style="position:fixed;right:40px;top:60px"
    onclick="document.body.insertAdjacentHTML('beforeend','<p id=done>Done</p>')">Go</button>`;
  const result = await record(t,page,[{say:'Press the covered button',changed:'',
    do:['goto /','click #__walkthrough_panel #side','click #target'],see:'Done',check:'#done'}]);
  assert.equal(result.code,0,result.stderr);
});

test('phone caption clears top and bottom focus without scrolling short narration', browserTest, async t => {
  const page = `<button id="first">First</button><span id="__walkthrough_space">App content</span>
    <button id="last" style="position:absolute;top:800px">Last</button>
    <script>
      function observe() {
        const host = document.getElementById('__walkthrough_panel');
        const root = host?.shadowRoot;
        const section = root?.querySelector('section');
        if (section && !root.querySelector('.status').textContent) {
          const {top,bottom,width} = host.getBoundingClientRect();
          const item = document.activeElement;
          const rect = item.getBoundingClientRect();
          if (bottom === 828 && width === 340 && rect.top >= 0 && rect.bottom < top &&
              !section.scrollTop && !section.textContent.includes('What changed') &&
              !section.textContent.includes('What to see') && root.querySelector('kbd')?.textContent === 'Tab') {
            if (item.id === 'first' && scrollY === 0) document.body.dataset.first = 'clear';
            if (item.id === 'last' && Math.abs(top - rect.bottom - 8) <= 1) document.body.dataset.last = 'clear';
          }
        }
        requestAnimationFrame(observe);
      }
      observe();
    </script>`;
  const step = {say:'Press Tab',changed:'Skip art',see:'Focus moves',do:['press Tab']};
  const result = await record(t,page,[
    {...step,check:'#first:focus'},
    {...step,check:'#last:focus'},
    {...step,do:[],check:'body[data-first=clear][data-last=clear] #__walkthrough_space + #last:focus'},
  ],'390x844');
  assert.equal(result.code,0,result.stderr);
});

test('overflowing phone narration shows its start and ends with reachable controls', browserTest, async t => {
  const page = `<input id="editor"><script>
    function observe() {
      const root = document.getElementById('__walkthrough_panel')?.shadowRoot;
      const section = root?.querySelector('section');
      if (section && !root.querySelector('.status').textContent && section.scrollHeight > section.clientHeight) {
        if (!section.scrollTop) document.body.dataset.start = 'shown';
        const rect = root.querySelector('#next').getBoundingClientRect();
        if (section.scrollTop && rect.bottom <= section.getBoundingClientRect().bottom &&
            root.elementFromPoint(rect.x+10,rect.y+10)?.id === 'next') document.body.dataset.end = 'shown';
      }
      requestAnimationFrame(observe);
    }
    observe();
  </script>`;
  const result = await record(t,page,[
    {say:'Read the guide',changed:'A long description. '.repeat(45),do:['click #editor'],see:'End of guide',check:'#editor:focus'},
    {say:'Finish',changed:'',do:[],see:'Done',check:'body[data-start=shown][data-end=shown] #editor:focus'},
  ],'390x844');
  assert.equal(result.code,0,result.stderr);
});

test('600px keeps the desktop panel and leaves long text at the top', browserTest, async t => {
  const page = `<button id="top">Start</button><script>
    function observe() {
      const host = document.getElementById('__walkthrough_panel');
      const section = host?.shadowRoot.querySelector('section');
      if (section && section.scrollHeight > section.clientHeight &&
          host.getBoundingClientRect().top === 16 && section.textContent.includes('What changed') &&
          section.textContent.includes('What to see')) document.body.id = section.scrollTop ? 'scrolled' : 'desktop';
      requestAnimationFrame(observe);
    }
    observe();
  </script>`;
  const result = await record(t,page,[
    {say:'Read',changed:'Text '.repeat(250),do:[],see:'More',check:'#top'},
    {say:'Done',changed:'',do:[],see:'Done',check:'#desktop'},
  ],'600x844');
  assert.equal(result.code,0,result.stderr);
});
