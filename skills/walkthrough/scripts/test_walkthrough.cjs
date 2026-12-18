const { test } = require('node:test');
const assert = require('node:assert/strict');
const { validate, parseAction, parseOptions } = require('./walkthrough.cjs');
test('actions preserve CSS and fill text; reject unknown actions and external goto', () => {
  assert.deepEqual(parseAction('click #form button'), {kind:'click', selector:'#form button'});
  assert.deepEqual(parseAction('fill #name Ryan Messner'), {kind:'fill', selector:'#name', text:'Ryan Messner'});
  assert.deepEqual(parseAction('fill "#form input" "hello world"'), {kind:'fill', selector:'#form input', text:'hello world'});
  assert.deepEqual(parseAction('wait #ready'), {kind:'wait', selector:'#ready'});
  assert.deepEqual(parseAction('goto /editor'), {kind:'goto', path:'/editor'});
  for (const action of ['hover #x','goto https://example.com','goto //example.com','goto /\\\\example.com','click','fill #name']) {
    assert.throws(() => parseAction(action));
    const doc = good(); doc.steps[0].do = [action]; assert.throws(() => validate(doc));
  }
});
test('only local HTTP preview bases are accepted', () => {
  const {baseURL} = require('./browser.cjs');
  assert.equal(baseURL('http://127.0.0.1:4000'), 'http://127.0.0.1:4000/');
  assert.equal(baseURL('http://localhost:4000/app/'), 'http://localhost:4000/app/');
  for (const url of ['https://localhost:4000','http://example.com','http://localhost.evil.test','http://user:pass@localhost:4000']) assert.throws(() => baseURL(url));
});
test('check CLI validates without loading Playwright', () => {
  const fs = require('node:fs'), os = require('node:os'), path = require('node:path');
  const {spawnSync} = require('node:child_process');
  const dir = fs.mkdtempSync(path.join(os.tmpdir(),'walkthrough-check-'));
  try {
    const file = path.join(dir,'input.json');
    const valid = good(), invalid = good();
    valid.steps[0].do = ['press j','press Escape','press Control+K'];
    invalid.steps[0].do = ['press Control+'];
    for (const [doc, status, message] of [[good(),0,/Valid walkthrough: 1 steps/],[{...good(),steps:[]},1,/steps/],
      [valid,0,/Valid walkthrough: 1 steps/],[invalid,1,/incomplete key/]]) {
      fs.writeFileSync(file, JSON.stringify(doc));
      const run = spawnSync(process.execPath,[path.join(__dirname,'walkthrough.cjs'),'check',file],{encoding:'utf8',env:{...process.env,WALKTHROUGH_PLAYWRIGHT:'/not-installed'}});
      assert.equal(run.status,status); assert.match(run.stdout+run.stderr,message);
    }
  } finally { fs.rmSync(dir,{recursive:true,force:true}); }
});
const good = () => ({intro:'A feature', seed:[], steps:[{say:'Open editor',changed:'',do:['goto /'],see:'Editor',check:'#editor'}]});
test('file contract rejects missing fields and empty steps', () => {
  assert.doesNotThrow(() => validate(good()));
  for (const key of ['intro','seed','steps']) {
    const doc = good(); delete doc[key]; assert.throws(() => validate(doc), new RegExp(key));
  }
  for (const key of ['say','changed','do','see','check']) {
    const doc = good(); delete doc.steps[0][key]; assert.throws(() => validate(doc), new RegExp(key));
  }
  assert.throws(() => validate({...good(), steps:[]}), /steps/);
});
for (const key of ['j','Escape','Tab','Control+K','Shift+ArrowUp','ControlOrMeta+Shift+KeyK','+']) {
  test(`press preserves ${key}`, () => {
    assert.deepEqual(parseAction('press '+key),{kind:'press',key});
  });
}
test('check rejects unknown keys and incomplete chords without a browser', () => {
  for (const action of ['press','press Escap','press F13','press j k','press Ctrl+K','press Control+',
    'press Shift+Control','press Control+F99','press Control+Control+k','press +K','press j+k']) {
    const doc = good(); doc.steps[0].do = [action];
    assert.throws(() => validate(doc),/action|key/,action);
  }
});
const play = ['play','guide.json','--url','http://localhost'];
const record = ['record',...play.slice(1),'--out','clips'];
test('viewport is an explicit recording size', () => {
  assert.equal(parseOptions(record).options.viewport,undefined);
  assert.deepEqual(parseOptions([...record,'--viewport','390x844']).options.viewport,{width:390,height:844});
  assert.throws(() => parseOptions([...play,'--viewport','390x844']));
  assert.throws(() => parseOptions([...record,'--viewport','390x844','--viewport','390x844']));
});
test('invalid viewport dimensions fail during option parsing', () => {
  for (const size of ['','0x844','390x0','-390x844','390.5x844','390X844','390x','390x844px','390x844x2','99999x844','390x100000']) {
    assert.throws(() => parseOptions([...record,'--viewport',size]),/--viewport/,size);
  }
});
test('odd sizes suggest an exact even recording size', () => {
  assert.throws(() => parseOptions([...record,'--viewport','375x812']),/rounds.*down.*use 376x812/);
  assert.throws(() => parseOptions([...record,'--viewport','393x853']),/use 394x854/);
  assert.deepEqual(parseOptions([...record,'--viewport','240x4096']).options.viewport,{width:240,height:4096});
  for (const size of ['238x844','390x4098']) {
    assert.throws(() => parseOptions([...record,'--viewport',size]),/240.*4096/);
  }
});
