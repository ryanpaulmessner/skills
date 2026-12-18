#!/usr/bin/env node
'use strict';
function validate(doc) {
  const text = (value, label, empty = false) => {
    if (typeof value !== 'string' || (!empty && !value.trim())) throw Error(`${label} must be a string${empty ? '' : ' (nonempty)'}`);
  };
  if (!doc || typeof doc !== 'object') throw Error('walkthrough must be an object');
  text(doc.intro, 'intro');
  if (!Array.isArray(doc.seed)) throw Error('seed must be a list');
  doc.seed.forEach(s => text(s, 'seed command'));
  if (!Array.isArray(doc.steps) || !doc.steps.length) throw Error('steps must be a nonempty list');
  doc.steps.forEach((step, i) => {
    if (!step || typeof step !== 'object') throw Error(`step ${i + 1} must be an object`);
    for (const key of ['say', 'changed', 'see', 'check']) text(step[key], `step ${i + 1} ${key}`, key === 'changed');
    if (!Array.isArray(step.do)) throw Error(`step ${i + 1} do must be a list`);
    step.do.forEach(parseAction);
  });
  return doc;
}
const modifiers = new Set(['Alt','Control','ControlOrMeta','Meta','Shift']);
const namedKeys = new Set(`
  Escape Tab CapsLock Space Enter Backspace Delete Insert Home End PageUp PageDown
  ArrowLeft ArrowRight ArrowUp ArrowDown ContextMenu PrintScreen ScrollLock Pause
  Backquote Minus Equal Backslash BracketLeft BracketRight Semicolon Quote Comma Period Slash
  AudioVolumeMute AudioVolumeDown AudioVolumeUp MediaTrackNext MediaTrackPrevious MediaPlayPause
  NumLock NumpadDivide NumpadMultiply NumpadSubtract NumpadAdd NumpadDecimal NumpadEnter
  ShiftLeft ShiftRight ControlLeft ControlRight MetaLeft MetaRight AltLeft AltRight AltGraph
`.trim().split(/\s+/));
function parseKey(key) {
  const parts = key.split('+');
  let base = parts.pop();
  if (base === '' && parts.at(-1) === '') { parts.pop(); base = '+'; }
  const known = namedKeys.has(base) || /^([!-~]|Key[A-Z]|Digit[0-9]|Numpad[0-9]|F([1-9]|1[0-2]))$/.test(base);
  if (!known || parts.some(part => !modifiers.has(part)) || new Set(parts).size !== parts.length) {
    throw Error(`Unknown or incomplete key: ${key}`);
  }
  return key;
}
function parseAction(action) {
  if (typeof action !== 'string') throw Error('action must be a string');
  const match = /^(goto|click|fill|wait|press)\s+(.+)$/s.exec(action.trim());
  if (!match) throw Error(`Unknown or incomplete action: ${action}`);
  const [, kind, rest] = match;
  if (kind === 'goto') {
    if (/^[a-z][a-z0-9+.-]*:|^\/\/|[\\\s]/i.test(rest)) throw Error('goto requires a relative path');
    return {kind, path:rest};
  }
  if (kind === 'press') return {kind, key:parseKey(rest)};
  if (kind !== 'fill') return {kind, selector:rest};
  // JSON quoting permits selectors with spaces and empty fill values.
  const fill = /^("(?:\\.|[^"\\])*"|\S+)\s+(.+)$/s.exec(rest);
  if (!fill) throw Error('fill requires a selector and text');
  const unquote = value => value.startsWith('"') ? JSON.parse(value) : value;
  return {kind, selector:unquote(fill[1]), text:unquote(fill[2])};
}
function parseViewport(size) {
  const invalid = '--viewport requires WIDTHxHEIGHT with each side from 240 to 4096 pixels';
  if (!/^[1-9]\d*x[1-9]\d*$/.test(size)) throw Error(invalid);
  const [width,height] = size.split('x').map(Number);
  if ([width,height].some(n => n < 240 || n > 4096)) throw Error(invalid);
  if (width % 2 || height % 2) {
    throw Error(`Playwright rounds odd --viewport dimensions down in video. For an exact match use ${width + width % 2}x${height + height % 2}`);
  }
  return {width,height};
}
function parseOptions(args) {
  const usage = 'walkthrough check <file> | play <file> --url <base> | record <file> --url <base> --out <dir> [--viewport WIDTHxHEIGHT]';
  if (args.includes('--help')) return {usage};
  const [command, file, ...flags] = args;
  if (!['check','play','record'].includes(command) || !file) throw Error(usage);
  const options = {command};
  const allowed = command === 'record' ? ['--url','--out','--viewport'] : ['--url'];
  for (let i = 0; i < flags.length; i += 2) {
    if (!allowed.includes(flags[i]) || !flags[i + 1] || flags[i + 1].startsWith('--') || options[flags[i].slice(2)]) throw Error(usage);
    options[flags[i].slice(2)] = flags[i + 1];
  }
  if (command === 'check' && flags.length || command !== 'check' && !options.url || command === 'record' && !options.out) throw Error(usage);
  if (options.viewport) options.viewport = parseViewport(options.viewport);
  return {file,options};
}
module.exports = {validate, parseAction, parseOptions};
async function main(args) {
  const {file,options,usage} = parseOptions(args);
  if (usage) { console.log(usage); return; }
  const doc = validate(JSON.parse(require('node:fs').readFileSync(file,'utf8')));
  if (options.command === 'check') { console.log(`Valid walkthrough: ${doc.steps.length} steps`); return; }
  await require('./browser.cjs').start(doc,options);
}
if (require.main === module) main(process.argv.slice(2)).catch(error => { console.error(error.message); process.exitCode = 1; });
