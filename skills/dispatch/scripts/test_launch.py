from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().with_name('launch.py')


NONE = 'None: nothing a user sees changes.'
SPECIFIED = 'Specified: the owner described the look'
# docket-lqi.16, with fixture IDs. Go is inherited; the listed dependency is closed.
CLAIM = dict(id='demo-1', pickup='building', status='in_progress', stale_claim=True)
HOLD = dict(reason='waiting for launcher', waits_on='sk-etu', by='t1fx')
PROPOSAL = 'a' * 64
LINE = f'demo-1 demo-q-1 {PROPOSAL} Keep colour'
IMAGE = f'https://github.com/test/demo/blob/{"b" * 40}/demo-1/badge/view.png?raw=true'
QUESTION = dict(id='demo-q-1', ticket='demo-1', kind='design', status='answered',
                answer={'pick': ['Keep colour']}, design_approved=True, proposal=PROPOSAL,
                approved_option='Keep colour', options=['Keep colour'], evidence=[IMAGE],
                design_options={'Keep colour': {'badge': [IMAGE]}})


class LaunchTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.repo = self.root / 'ticket repo'
        self.tree = self.root / 'demo-build'
        self.docs = self.repo / 'builds/demo-1'
        self.brief = self.docs / 'brief.md'
        self.loop = self.docs / 'loop.md'
        self.log = self.root / 'calls'
        self.log.touch()
        self.env = dict(os.environ, PATH=f'{self.root}:{os.environ["PATH"]}',
                        HOME=temp.name, XDG_CONFIG_HOME=temp.name, XDG_DATA_HOME=temp.name,
                        LOG=str(self.log), HC_TERMINAL_ID='t75')
        self.env.pop('COORDINATOR_HARNESS', None)
        self.git('init', '-q', '-b', 'main', self.repo, cwd=self.root)
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'base', '--allow-empty')
        for name in ('hc', 'docket', 'pi', 'gh', 'codex', 'claude'):
            stub = self.root / name
            stub.write_text(f'#!{sys.executable}\n' + '''
import json, os, sys
from pathlib import Path
name = Path(sys.argv[0]).name
args = sys.argv[1:]
with open(os.environ['LOG'], 'a') as log:
    print(json.dumps([name, *args]), file=log)
if os.getenv('CHECK_LOCK') and (args[0] in ('capacity', 'ready', 'run', '--list-models')
                                or args[:2] in (['get','t75'], ['ls','--all'])):
    import fcntl
    with open('.git/dispatch-ask.lock', 'a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            pass
        else:
            sys.exit('not locked')
if name == 'hc' and args == ['get',os.environ['HC_TERMINAL_ID'],'--json']:
    print(json.dumps(dict(labels=json.loads(os.getenv('OWN', '{"role":"coordinator"}')))))
elif name == 'hc' and args == ['get','t3','--json']:
    print(json.dumps(dict(labels=dict(role='coordinator',scope=os.environ['PEER']))))
elif name == 'hc' and args == ['ls','--label','role=coordinator','--json']:
    print(json.dumps(dict(terminals=[dict(address='t3',state='live',cwd=os.getcwd())] if os.getenv('PEER') else [])))
elif name == 'docket' and args == ['ls','--json']:
    print(json.dumps([dict(id='demo-a',type='epic',parent=None), dict(id='demo-b',type='epic',parent=None),
                      dict(id='demo-nested',type='epic',parent='demo-a'),
                      dict(id='demo-1',type='task',parent=os.getenv('PARENT','demo-nested')),
                      dict(id='demo-2',type='task',parent='demo-b')]))
elif name == 'codex' and args == ['debug', 'models']:
    print(json.dumps({'models': [{'slug': 'gpt-6.3-astra'}]}))
elif name == 'pi' and args[0] == '--list-models':
    print(os.getenv('MODELS', f'provider model context\\n{args[1]} example 128K'))
elif name == 'docket' and args == ['branch', '--json']:
    if 'BRANCHES' not in os.environ:
        print("error: unknown command 'branch'. Did you mean 'docket graph'?", file=sys.stderr)
        sys.exit(2)
    if os.getcwd() == os.getenv('OTHER'):
        print('{"work_branch":"integration","default_branch":"main"}')
    else:
        print(os.environ['BRANCHES'])
elif name == 'docket' and args == ['doc', 'show', 'loop', 'demo-1', '--json']:
    if 'LOOP_ERROR' in os.environ:
        print(os.environ['LOOP_ERROR'], file=sys.stderr)
        sys.exit(2)
    if 'LOOP' not in os.environ:
        print('error: unknown command show', file=sys.stderr)
        sys.exit(2)
    print(os.environ['LOOP'])
elif name == 'docket' and args[:2] == ['doc', 'path']:
    kind, ticket = args[2:4]
    assert args[4:] == ([] if kind == 'loop' else ['--next'])
    docs = Path.cwd() / 'builds' / ticket
    suffix = '-r2' if '--next' in args and (docs/'report.md').exists() else ''
    print(docs / (kind + os.getenv(kind.upper() + '_SUFFIX', suffix) + '.md'))
elif name == 'hc' and args[0] == 'ls':
    rows = []
    if '--label' in args:
        if os.getenv('ISSUE_CHAT') and ('ticket=demo-1' in args or 'role=issue-chat' in args):
            rows.append({'state':'live', 'address':'t6'})
        if os.getenv('LIVE') and 'ticket=demo-1' in args:
            rows.extend(json.loads(os.environ['TERMINALS']))
        if args[args.index('--label') + 1] == os.getenv('LABEL'):
            rows.append({'state':'live', 'name':'other', 'address':'t8'})
    elif os.getenv('TERMINALS'):
        rows = json.loads(os.environ['TERMINALS'])
    elif os.getenv('NAME'):
        rows.append({'state':'finished', 'name':os.environ['NAME']})
    print(json.dumps({'terminals':rows}))
elif name == 'docket' and args[:2] == ['pull', 'verify-design']:
    if 'VERIFY' not in os.environ:
        print('error: unknown command verify-design', file=sys.stderr)
        sys.exit(2)
    print(os.environ['VERIFY'])
    sys.exit(int(os.environ['VERIFY_EXIT']))
elif name == 'docket' and args == ['question', 'show', 'demo-q-1', '--json']:
    print(os.environ['QUESTION'])
    sys.exit(int(os.getenv('QUESTION_EXIT', '0')))
elif name == 'docket' and args == ['question', 'show', 'demo-q-2', '--json']:
    print(os.environ['SECOND'])
elif name == 'docket' and args[0] == 'show' and args[2:] == ['--json']:
    labels = ['design'] if args[1] in os.getenv('MARKED', '').split() else []
    specified = args[1] in os.getenv('SPECIFIED', '').split()
    print(json.dumps(dict(id=args[1], labels=labels, body=os.getenv('NOTES',''), status='in_progress', parent='demo-epic',
                          visual='specified' if specified else 'yes' if labels else 'no',
                          visual_quote='Align left.\\nKeep it blue.' if specified else None,
                          go=None, blocked_by=['demo-2'])))
elif name == 'docket' and args == ['slot', '--help']:
    sys.exit(0 if os.getenv('SLOT') else 2)  # docket-nwi.13 adds the slot verb; unset means pre-nwi.13
elif name == 'docket' and args[:1] == ['slot']:
    print(os.getenv('SLOT_REPLY', '{"state":"granted"}'))
    print(os.getenv('SLOT_ERR', ''), end='', file=sys.stderr)
    sys.exit(int(os.getenv('SLOT_EXIT', '0')))
elif name == 'docket' and args == ['capacity', '--json']:
    print(os.getenv('CAPACITY', '{"running":0,"next":["demo-1"]}'))
elif name == 'docket' and args[:3] == ['ready', '--go', '--scope']:
    assert args[4:] == ['--json']
    parent = os.getenv('PARENT', 'demo-nested')
    root = 'demo-a' if parent == 'demo-nested' else parent
    include = root != os.getenv('PEER') if args[3] == 'repo' else root == args[3]
    print(json.dumps([dict(id='demo-1',parent=parent,pickup='unclaimed')] if include else []))
elif name == 'docket' and args == ['ready', '--go', '--json']:
    print(os.getenv('READY', '[{"id":"demo-1","pickup":"unclaimed"}]'))
elif name == 'docket' and args == ['stalled', '--scope', 'demo-a', '--json']:
    print(json.dumps(dict(tickets=[dict(id='demo-1', accounted=dict(kind='unclaimed'))], skipped=[])))
elif name == 'docket' and args == ['stalled', '--json']:
    print(os.getenv('STALLED', '{"tickets":[],"skipped":[]}'))
elif name == 'docket' and args[0] == 'update':
    sys.exit(2 if args[1] == os.getenv('FAIL_CLAIM') else 0)
elif name == 'docket' and args[0] == 'hold':
    sys.exit(int(os.getenv('HOLD_ERROR','0')))
elif name == 'hc' and args[0] == 'send':
    if os.getenv('SEND_ERROR'):
        sys.exit(9)
    Path('sent').touch()
elif name == 'hc' and args[0] == 'wait' and os.getenv('LIVE'):
    Path('waited').touch()
elif name == 'hc' and args[0] == 'keys':
    pass
elif name == 'hc' and args[0] == 'read':
    if os.getenv('SCREENS'):
        screens = json.loads(os.environ['SCREENS'])
        idx_file = Path('screen_idx')
        idx = int(idx_file.read_text()) if idx_file.exists() else 0
        idx_file.write_text(str(idx + 1))
        print(screens[min(idx, len(screens) - 1)])
    elif os.getenv('SCREEN') is not None:
        print(os.environ['SCREEN'])
    else:
        model_file = Path('launched_model')
        model = model_file.read_text().strip() if model_file.exists() else 'openai-codex/gpt-6.3-astra'
        prov, sep, mod = model.partition('/')
        if not sep:
            prov, mod = 'test', model
        print(f'({prov}) {mod} • medium\\n● Bifrost · pinned')
elif name == 'hc' and args[0] == 'run':
    if '--model' in args:
        Path('launched_model').write_text(args[args.index('--model') + 1])
    print(json.dumps({'address':os.getenv('ADDRESS','t9')}))
elif name == 'gh' and args[:2] == ['repo','view']:
    print('trunk' if args[2] == 'example/example' else 'unrelated')
elif name == 'hc' and args == ['get',os.getenv('ADDRESS','t9'),'--json']:
    if os.getenv('GETS'):
        gets = json.loads(os.environ['GETS'])
        idx_file = Path('get_idx')
        idx = int(idx_file.read_text()) if idx_file.exists() else 0
        idx_file.write_text(str(idx + 1))
        print(json.dumps(gets[min(idx, len(gets) - 1)]))
    elif os.getenv('LIVE'):
        status = os.environ['LIVE']
        if Path('sent').exists() and status == 'idle':
            status = 'working'
        print(json.dumps(dict(state='live', status=dict(state=status), turn=5 if Path('waited').exists() else 4)))
    else:
        print(os.getenv('GET', '{"state":"live","status":{"state":"working"},"turn":0}'))
else:
    sys.exit(3)
''')
            stub.chmod(0o755)

    def git(self, *args, cwd=None):
        return subprocess.check_output(['git', *args], cwd=cwd or self.repo, text=True).strip()

    def cli(self, *args, code=0, cwd=None):
        result = subprocess.run([sys.executable, SCRIPT, *args], env=self.env, cwd=cwd or self.repo,
                                capture_output=True, text=True, timeout=10)
        self.calls = [json.loads(line) for line in self.log.read_text().splitlines()]
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stdout.strip() if not code else result.stderr

    def prepare(self, *args, branch='feat/demo-1-launch', **kwargs):
        return self.cli('prepare', 'demo-1', '--name', 'demo-build', '--branch', branch, *args, **kwargs)

    def fill(self, design=NONE):
        text = self.brief.read_text().replace('<<FILL: Design>>', design)
        self.brief.write_text(re.sub('<<FILL: .*?>>', 'done', text))

    def sections(self):
        return {name: f'  {name} \\1  \n### Detail\n- test  '
                for name in re.findall(r'<<FILL: (.*?)>>', self.brief.read_text())}

    def fill_from(self, sections, code=0):
        source = self.root / 'input.md'
        source.write_text('\n'.join(f'## {key}\n{value}' for key, value in sections.items()))
        return self.cli('fill', 'demo-1', '--from', source, code=code)

    def park(self, *args, design=NONE):
        self.prepare(*args)
        self.fill(design)
        self.cli('start', 'demo-1')
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'parked', '--allow-empty', cwd=self.tree)
        (self.docs/'report.md').write_text('first report')
        self.env.update(ADDRESS='t10', HC_TERMINAL_ID='t76', READY=json.dumps([CLAIM]),
                        CAPACITY='{"running":0,"next":[],"remaining":1,"status":"available"}')

    def live_build(self, status):
        self.park('--model', 'openai-codex/gpt-6.3-astra')
        row = dict(address='t9', name='demo-build', state='live', cwd=str(self.tree))
        self.env.update(ADDRESS='t9', LIVE=status, TERMINALS=json.dumps([row]),
                        READY='[{"id":"demo-1","pickup":"turn_ended"}]',
                        STALLED='{"tickets":[{"id":"demo-1","accounted":{"kind":"turn_ended","terminal":"t9"}}]}',
                        CAPACITY='{"running":1,"next":[],"remaining":0,"status":"limit reached"}')
        (self.repo/'sent').unlink(missing_ok=True)
        self.log.write_text('')

    def stop_and_resume(self):
        self.env['NOTES'] = '- 2026-01-01 user: [instruction abc stop round 1 terminal t9] stop\n'
        self.assertIn('stop abc', self.cli('start', 'demo-1', code=2))
        self.assertFalse(any(c[:2] in (['hc', 'run'], ['hc', 'send']) for c in self.calls))
        self.env['NOTES'] += ('- 2026-01-02 user: [instruction early] other work\n'
                              '- 2026-01-02 user: [instruction early done] verified\n'
                              '- 2026-01-02 user: [instruction abc done] idle\n'
                              '- 2026-01-02 user: [instruction def] resume\n')
        self.assertIn('stop abc', self.cli('start', 'demo-1', code=2))
        self.env['NOTES'] += '- 2026-01-02 user: [instruction def done] resumed\n'
        self.cli('start', 'demo-1')

    def test_stop_before_launch(self):
        self.prepare()
        self.fill()
        self.stop_and_resume()

    def test_stop_before_send(self):
        self.live_build('idle')
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill_from(dict(self.sections(), Design=NONE))
        self.stop_and_resume()

    def test_round_from_findings(self):
        self.live_build('idle')
        source = self.root/'findings.md'
        source.write_text('## This round\nFix the gate.')
        before = self.brief.read_text()
        self.assertEqual(self.cli('round', 'demo-1', '--from', source).splitlines()[-1], 't9')
        brief = self.docs/'brief-r2.md'
        after = brief.read_text()
        self.assertIn('## This round\nFix the gate.', after)
        self.assertIn(str(self.docs/'report-r2.md'), after)
        self.assertEqual(after.split('## Read first')[1], before.split('## Read first')[1])
        self.assertEqual(after.split('## Goal')[1].split('## This round')[0],
                         before.split('## Goal')[1].split('## Read first')[0])
        self.assertIn(['hc', 'send', 't9', f'Read {brief} and do what it says.'], self.calls)

        (self.repo/'sent').unlink()  # The fake build is idle again.
        (self.docs/'report-r2.md').write_text('second report')
        self.env.update(BRIEF_SUFFIX='-r3', REPORT_SUFFIX='-r3')
        source.write_text('## This round\nRetest.\n## Goal\nNew goal\n## Done when\nGreen')
        self.cli('round', 'demo-1', '--from', source)
        third = (self.docs/'brief-r3.md').read_text()
        self.assertIn('## Goal\nNew goal', third)
        self.assertIn('## Done when\nGreen', third)
        self.assertNotIn('Fix the gate.', third)
        self.assertEqual(third.split('## Skills')[1].split('## Done when')[0],
                         before.split('## Skills')[1].split('## Done when')[0])

    def test_round_from_requires_findings_before_advancing(self):
        self.live_build('idle')
        before = self.loop.read_bytes()
        source = self.root/'findings.md'
        source.write_text('## Goal\nNot enough')
        self.assertIn('## This round', self.cli('round', 'demo-1', '--from', source, code=2))
        self.assertEqual(self.loop.read_bytes(), before)
        self.assertFalse((self.docs/'brief-r2.md').exists())
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))

    def test_round_sends_brief_to_idle_build_once(self):
        self.live_build('idle')
        self.brief = Path(self.cli('round', 'demo-1'))
        self.assertEqual(self.brief, self.docs/'brief-r2.md')
        self.fill_from(dict(self.sections(), Design=NONE))
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        self.unchanged('start', 'already attempted')
        self.assertFalse(any(c[:2] == ['docket', 'update'] for c in self.calls))
        self.assertEqual([c for c in self.calls if c[:2] in (['hc', 'send'], ['hc', 'run'])],
                         [['hc', 'send', 't9', f'Read {self.brief} and do what it says.']])
        loop = self.loop.read_text()
        for line in ('Terminal: t9', 'Fix rounds: 1', f'Report: {self.docs}/report-r2.md',
                     'Startup: state=live status=working turn=4'):
            self.assertIn(f'- {line}\n', loop)

    def test_round_three_replaces_previous_terminal_and_starts(self):
        self.live_build('idle')
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill_from(dict(self.sections(), Design=NONE))
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        (self.docs/'report-r2.md').write_text('round 2 report\n')
        (self.repo/'sent').unlink(missing_ok=True)
        self.env.update(BRIEF_SUFFIX='-r3', REPORT_SUFFIX='-r3')
        self.brief = Path(self.cli('round', 'demo-1'))
        self.assertEqual(self.brief, self.docs/'brief-r3.md')
        loop = self.loop.read_text()
        self.assertEqual(loop.count('- Previous terminal:'), 1)
        self.assertIn('- Previous terminal: t9\n', loop)
        self.fill_from(dict(self.sections(), Design=NONE))
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        self.assertEqual([c for c in self.calls if c[:2] == ['hc', 'send']][-1],
                         ['hc', 'send', 't9', f'Read {self.brief} and do what it says.'])

    def test_refused_start_strips_docket_doc_show_usage(self):
        self.prepare()
        self.fill()
        self.env['LOOP_ERROR'] = (
            f'error: {self.loop}: line 22: duplicate or empty Previous terminal\n'
            'Usage: docket doc show loop <ticket-id>\n'
            'Try: docket doc show --help'
        )
        error = self.cli('start', 'demo-1', code=2)
        self.assertIn('duplicate or empty Previous terminal', error)
        self.assertNotIn('Usage:', error)
        self.assertNotIn('Try:', error)

    def test_round_refuses_mid_turn_at_prepare_and_start(self):
        self.live_build('working')
        self.unchanged('round', 'mid-turn')
        self.env['LIVE'] = 'idle'
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill()
        self.env['LIVE'] = 'working'
        self.unchanged('start', 'mid-turn')
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))

    def test_failed_send_retries_same_round_and_confirms_only_new_turn(self):
        self.live_build('done')
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill()
        self.env['SEND_ERROR'] = '1'
        self.unchanged('start', 'send')
        del self.env['SEND_ERROR']
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        self.assertIn('Startup: state=live status=done turn=5', self.loop.read_text())
        self.assertEqual(self.loop.read_text().count('Fix rounds: 1'), 1)

    def test_resume_parked_build(self):
        self.park('--model', 'openai-codex/gpt-6.3-astra')
        self.env['TERMINALS'] = '[{"address":"t9","name":"demo-build","state":"finished"}]'
        # Every pi build leaves its harness log folder at the worktree root.
        (self.tree/'.pi').mkdir()
        (self.tree/'.pi/jev-lens.log').touch()
        log = self.tree/'skills/dispatch/.pi/jev-lens.log'
        log.parent.mkdir(parents=True)
        log.touch()
        (self.tree/'sub/.pi').mkdir(parents=True)
        (self.tree/'sub/.pi/x.log').touch()
        self.assertIn('already attempted', self.cli('start', 'demo-1', code=2))
        self.brief = self.docs/'brief-r2.md'
        self.assertEqual(self.cli('round', 'demo-1'), str(self.brief))
        text = self.brief.read_text()
        self.assertIn('hc send t76', text)
        self.assertIn(f'## Read first\n- {self.docs}/report.md', text)
        self.assertIn(str(self.docs/'report-r2.md'), text)
        self.assertIn('## This round\n<<FILL: This round>>', text)
        self.fill_from(dict(self.sections(), Design=NONE))
        self.assertEqual(self.cli('start', 'demo-1'), 't10')
        run = [c for c in self.calls if c[:2] == ['hc', 'run']][-1]
        self.assertEqual(run[run.index('--cwd') + 1], str(self.tree))
        self.assertEqual(run[-2:], ['--model', 'openai-codex/gpt-6.3-astra'])
        self.assertIn(['hc', 'send', 't10', f'Read {self.brief} and do what it says.'], self.calls)
        loop = self.loop.read_text()
        for line in ('Previous terminal: t9', 'Terminal: t10', 'Coordinator: t76', 'Fix rounds: 1',
                     'Base SHA: ' + self.git('rev-parse', 'HEAD'),
                     'Round HEAD: ' + self.git('rev-parse', 'HEAD', cwd=self.tree)):
            self.assertIn('- ' + line + '\n', loop)
        self.assertEqual(loop.count('- Design: '), 1)
        self.assertGreaterEqual(loop.count('- Startup: '), 2)
        (self.docs/'report-r2.md').write_text('second report')
        self.env.update(BRIEF_SUFFIX='-r3', REPORT_SUFFIX='-r3', TERMINALS='[]')
        third = Path(self.cli('round', 'demo-1'))
        self.assertIn(str(self.docs/'report-r2.md'), third.read_text())
        loop = self.loop.read_text()
        self.assertEqual(re.findall('^- Previous terminal: (.*)$', loop, re.M), ['t10'])
        self.assertIn('- Fix rounds: 2\n', loop)
        self.assertNotIn('- Terminal:', loop)

    def unchanged(self, event, reason):
        before = self.loop.read_bytes()
        self.assertIn(reason, self.cli(event, 'demo-1', code=2))
        self.assertEqual(self.loop.read_bytes(), before)

    def test_start_uses_docket_loop_state(self):
        self.prepare()
        self.env['LOOP'] = json.dumps(dict(ticket='demo-1', tickets=['demo-1'], state='launched', design=[]))
        self.unchanged('start', 'already attempted')
        self.env['LOOP'] = 'null'
        self.unchanged('start', 'invalid docket doc show')

    def test_round_requires_launched_build(self):
        self.prepare()
        self.unchanged('round', 'no launched terminal')

    def test_round_checks_ownership_twice(self):
        self.park('--also', 'demo-2')
        for ticket in ('demo-1', 'demo-2'):
            self.env['LABEL'] = 'ticket=' + ticket
            self.unchanged('round', ticket)
        del self.env['LABEL']
        for state in ('live', 'stopped'):
            self.env['TERMINALS'] = json.dumps([dict(address='t9', state=state, cwd='/other')])
            self.unchanged('round', 't9')
        self.env['TERMINALS'] = '[{"address":"t9","name":"demo-build","state":"finished"}]'
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill()
        self.env['TERMINALS'] = '[{"address":"t9","state":"live","cwd":"/other"}]'
        self.unchanged('start', 't9')

    def test_round_flags_only_untracked_ticket_copies(self):
        self.park()
        ticket = self.tree/'tickets/demo-1.md'
        ticket.parent.mkdir(exist_ok=True)
        ticket.write_text('local work')
        self.unchanged('round', '?? tickets/demo-1.md. Possible stray copy: the ticket lives in '
                       'the main checkout; the coordinator may delete this copy only if the files match.')
        self.assertEqual(ticket.read_text(), 'local work')
        self.git('add', 'tickets/demo-1.md', cwd=self.tree)
        self.assertNotIn('stray copy', self.cli('round', 'demo-1', code=2))

    def test_round_requires_clean_recorded_tree(self):
        self.park()
        log = self.tree/'skills/dispatch/.pi/jev-lens.log'
        log.parent.mkdir(parents=True)
        log.touch()
        runtime = self.tree/'sub/.pi'
        runtime.parent.mkdir()
        runtime.symlink_to(log.parent)
        with self.subTest('symlink'):
            self.unchanged('round', '?? sub/.pi')
        runtime.unlink()
        other = self.tree/'sub/x.log'
        other.touch()
        with self.subTest('ordinary file'):
            self.unchanged('round', '?? sub/x.log')
        other.unlink()
        runtime.mkdir()
        (runtime/'config').touch()
        self.git('add', 'sub/.pi/config', cwd=self.tree)
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'track config', cwd=self.tree)
        (runtime/'x.log').touch()
        self.unchanged('round', '?? sub/.pi/x.log')
        (runtime/'x.log').unlink()
        log.unlink()
        self.git('branch', '-m', 'wrong', cwd=self.tree)
        self.unchanged('round', 'expected branch')
        self.git('worktree', 'remove', self.tree)
        self.unchanged('round', 'worktree')
        self.assertFalse((self.docs/'brief-r2.md').exists())

    def test_round_document_collision(self):
        self.park()
        self.env['REPORT_SUFFIX'] = '-r3'
        self.unchanged('round', 'mismatch')
        del self.env['REPORT_SUFFIX']
        existing = self.docs/'brief-r2.md'
        existing.write_text('mine')
        self.unchanged('round', 'existing')
        self.assertEqual(existing.read_text(), 'mine')

    def test_round_rechecks_claim_and_capacity(self):
        self.park()
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill()
        for pickup in ('held', 'needs_design', 'turn_ended', 'build_error', 'build_blocked',
                       'building', 'waiting_on_you', 'waiting_for_slot', 'in_review'):
            self.env['READY'] = json.dumps([dict(id='demo-1', pickup=pickup)])
            self.unchanged('start', 'demo-1')
        self.env['READY'] = '[]'
        self.unchanged('start', 'in_progress')
        for stale in (False, 1, 'true'):
            self.env['READY'] = json.dumps([dict(CLAIM, stale_claim=stale)])
            self.unchanged('start', 'building')
        self.env.update(READY=json.dumps([CLAIM]), LABEL='ticket=demo-1')
        self.unchanged('start', 'demo-1')
        del self.env['LABEL']
        self.env['CAPACITY'] = '{"running":1,"remaining":0,"next":[]}'
        self.unchanged('start', 'capacity')
        self.log.write_text('')
        self.env.update(READY='[{"id":"demo-1","pickup":"unclaimed"}]', CAPACITY='{"running":0,"next":["demo-1"]}')
        self.assertEqual(self.cli('start', 'demo-1'), 't10')
        self.assertFalse(any(c[:2] == ['docket', 'update'] for c in self.calls))

    def test_undo_window_prevents_resume_from_either_read(self):
        self.park()
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill()
        for pickup, kind in (('waiting_for_undo', 'stalled'), ('unclaimed', 'waiting_for_undo')):
            with self.subTest(pickup=pickup, kind=kind):
                self.env['READY'] = json.dumps([dict(id='demo-1', pickup=pickup)])
                row = dict(id='demo-1', accounted=dict(kind=kind))
                self.env['STALLED'] = json.dumps(dict(tickets=[row], skipped=[]))
                self.unchanged('start', 'wait for the undo window to end')

    def test_round_rejects_holds_and_accounted_work(self):
        self.park()
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill()
        self.env['READY'] = json.dumps([dict(CLAIM, hold=HOLD)])
        self.unchanged('start', 'docket release demo-1')
        self.env['READY'] = json.dumps([CLAIM])
        for kind in ('in_review', 'held', 'asked', 'turn_ended'):
            row = dict(id='demo-1', accounted=dict(kind=kind, reason=HOLD['reason']))
            self.env['STALLED'] = json.dumps(dict(tickets=[row], skipped=[]))
            self.unchanged('start', 'docket release demo-1' if kind == 'held' else kind)

    def test_round_checks_current_pick_and_cannot_drop_it(self):
        self.env.update(MARKED='demo-1', QUESTION=json.dumps(QUESTION))
        self.park(design=LINE)
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill(LINE)
        self.env['QUESTION'] = json.dumps(dict(QUESTION, design_approved=False))
        self.unchanged('start', 'current approval')
        self.env['MARKED'] = ''
        self.brief.write_text(self.brief.read_text().replace(LINE, NONE))
        self.unchanged('start', 'Design')

    def test_round_refreshes_specified_quote_without_changing_loop_design(self):
        self.env['SPECIFIED'] = 'demo-1'
        self.park(design=SPECIFIED)
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill(SPECIFIED + '\n> Outdated quote.')
        self.cli('start', 'demo-1')
        text = self.brief.read_text()
        self.assertNotIn('Outdated quote.', text)
        self.assertEqual(text.count(SPECIFIED + '\n> Align left.\n> Keep it blue.'), 1)
        self.assertEqual(re.findall('^- Design: (.*)$', self.loop.read_text(), re.M), [SPECIFIED])

    def test_round_can_gain_an_approved_pick(self):
        self.park()
        self.brief = Path(self.cli('round', 'demo-1'))
        self.env.update(MARKED='demo-1', QUESTION=json.dumps(QUESTION))
        self.fill(LINE)
        self.cli('start', 'demo-1')
        self.assertEqual(re.findall('^- Design: (.*)$', self.loop.read_text(), re.M), [LINE])
        self.assertIn('- Design replaced: ' + NONE, self.loop.read_text())

    def park_without_design_line(self):
        # Builds launched before 2026-12-14 have no Design line in loop.md.
        self.park()
        self.loop.write_text(re.sub('^- Design: .*\n', '', self.loop.read_text(), flags=re.M))
        self.assertNotIn('- Design', self.loop.read_text())
        self.brief = Path(self.cli('round', 'demo-1'))

    def test_round_for_record_without_design_line(self):
        self.park_without_design_line()
        self.fill()
        self.assertEqual(self.cli('start', 'demo-1'), 't10')
        self.assertEqual(re.findall('^- Design: (.*)$', self.loop.read_text(), re.M), [NONE])
        self.assertNotIn('- Design replaced', self.loop.read_text())

    def test_round_for_record_without_design_line_checks_pick(self):
        self.park_without_design_line()
        self.env['MARKED'] = 'demo-1'
        self.env['QUESTION'] = json.dumps(dict(QUESTION, design_approved=False))
        self.fill(LINE)
        self.unchanged('start', 'Design')
        self.env['QUESTION'] = json.dumps(QUESTION)
        self.cli('start', 'demo-1')
        self.assertEqual(re.findall('^- Design: (.*)$', self.loop.read_text(), re.M), [LINE])
        self.assertIn('- Design replaced: no line recorded', self.loop.read_text())

    def test_round_rechecks_head(self):
        self.park()
        self.brief = Path(self.cli('round', 'demo-1'))
        self.fill()
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'changed', '--allow-empty', cwd=self.tree)
        self.unchanged('start', 'HEAD changed')

    def go(self, *args, code=0):
        return self.cli('go', 'demo-1', '--name', 'demo-build', '--branch', 'feat/demo-1-launch',
                        '--model', 'test/test-model', *args, code=code)

    def test_go_with_issue_chat(self):
        self.env['ISSUE_CHAT'] = '1'
        self.assert_go_launches()

    def test_go(self):
        self.assert_go_launches()

    def assert_go_launches(self):
        template = (SCRIPT.parents[1]/'brief-template.md').read_text()
        source = self.root/'fills.md'
        source.write_text(''.join(f'## {name}\n{NONE if name == "Design" else name}\n'
                                  for name in re.findall(r'<<FILL: (.*?)>>', template)))
        self.assertEqual(self.go('--from', source).splitlines()[-1], 't9')
        self.assertNotIn('<<FILL:', self.brief.read_text())
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[-2:], ['--model', 'test/test-model'])
        self.assertIn(['hc', 'send', 't9', f'Read {self.brief} and do what it says.'], self.calls)

    def test_codex_go_checks_slug_before_prepare(self):
        self.env['COORDINATOR_HARNESS'] = 'codex'
        self.go('--from', self.root/'absent', '--model', 'wrong/gpt-6.3-astra', code=2)
        self.assertFalse(self.loop.exists())
        self.assertIn(['codex', 'debug', 'models'], self.calls)
        self.assertFalse(any(call[0] == 'pi' for call in self.calls))

    def test_codex_go_launches_once_with_the_checked_model(self):
        self.env['COORDINATOR_HARNESS'] = 'codex'
        template = (SCRIPT.parents[1]/'brief-template.md').read_text()
        source = self.root/'fills.md'
        source.write_text(''.join(f'## {name}\n{NONE if name == "Design" else name}\n'
                                  for name in re.findall(r'<<FILL: (.*?)>>', template)))
        self.go('--from', source, '--model', 'openai-codex/gpt-6.3-astra')
        self.assertEqual(self.calls.count(['codex', 'debug', 'models']), 1)
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(Path(run[-6]).name, 'codex-docket')
        self.assertEqual(run[-5:-1], ['--model', 'gpt-6.3-astra', '--add-dir', str(self.repo)])

    def test_go_checks_provider_before_prepare(self):
        for listing in ('', 'No models matching "missing"', 'provider model\nother missing-model'):
            self.env['MODELS'] = listing
            error = self.go('--model', 'missing/model', '--from', self.root/'fills.md', code=2)
            self.assertIn('missing', error)
            self.assertIn('choose another model', error)
            self.assertIn(['pi', '--list-models', 'missing'], self.calls)
            self.assertFalse(self.tree.exists() or self.loop.exists())
            self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_start_and_restart_check_provider(self):
        self.prepare('--model', 'first/model')
        self.fill()
        self.env['MODELS'] = ''
        self.unchanged('start', 'choose another model')
        del self.env['MODELS']
        self.cli('start', 'demo-1')
        self.env['MODELS'] = 'first model'
        before = self.loop.read_text()
        error = self.cli('restart', 'demo-1', '--model', 'second/model', code=2)
        self.assertIn('second', error)
        self.assertEqual(before, self.loop.read_text())
        self.assertEqual(sum(c[:2] == ['hc', 'run'] for c in self.calls), 1)

    def test_unrunnable_pi_warns_without_blocking(self):
        self.prepare('--model', 'openai-codex/gpt-6.3-astra')
        self.fill()
        (self.root/'pi').unlink()
        (self.root/'git').symlink_to(shutil.which('git'))
        self.env['PATH'] = str(self.root)
        result = subprocess.run([sys.executable, SCRIPT, 'start', 'demo-1'], env=self.env,
                                cwd=self.repo, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('cannot run pi', result.stderr)
        self.assertEqual(result.stdout.strip(), 't9')

    def test_go_stops_at_fill(self):
        source = self.root/'fills.md'
        source.write_text('## Goal\nonly this')
        error = self.go('--from', source, code=2)
        for part in ('missing:', 'fill demo-1 --from', 'start demo-1'):
            self.assertIn(part, error)
        self.assertTrue(self.tree.exists())
        self.assertFalse(any(c[:2] == ['docket', 'capacity'] for c in self.calls))
        self.fill_from(dict(self.sections(), Design=NONE))
        self.assertEqual(self.cli('start', 'demo-1'), 't9')

    def test_fill_then_start(self):
        self.prepare()
        sections = dict(self.sections(), Design=NONE)
        expected = self.brief.read_text()
        for key, value in sections.items():
            expected = expected.replace(f'<<FILL: {key}>>', value)
        self.fill_from(sections)
        self.assertEqual(self.brief.read_text(), expected)
        self.assertIn('no blanks', self.fill_from(sections, code=2))
        self.assertIn('t9', self.cli('start', 'demo-1'))

    def test_fill_refuses_bad_sections_without_writing(self):
        self.prepare()
        original = self.brief.read_bytes()
        sections = self.sections()
        missing = sections.copy()
        del missing['Goal']
        for data, reasons in [(missing, ['missing: Goal']), (dict(sections, Extra='x'), ['unknown: Extra']),
                              (dict(missing, Extra='x'), ['missing: Goal', 'unknown: Extra']),
                              (dict(sections, Goal='  '), ['missing: Goal']),
                              (dict(sections, Goal='x\n## Goal\ny'), ['duplicate: Goal'])]:
            with self.subTest(reasons=reasons):
                error = self.fill_from(data, code=2)
                self.assertEqual(self.brief.read_bytes(), original)
                for reason in reasons:
                    self.assertIn(reason, error)

    def test_fill_preserves_body_line_endings_and_private_mode(self):
        self.prepare()
        self.brief.chmod(0o600)
        sections = dict(self.sections(), Goal='first\r\nsecond')
        self.fill_from(sections)
        self.assertEqual(self.brief.stat().st_mode & 0o777, 0o600)
        self.assertIn(b'first\r\nsecond\n', self.brief.read_bytes())

    def test_fill_self(self):
        self.prepare('--self', '--design', 'none')
        self.assertIn('coordinator', self.fill_from({}, code=2))
        self.assertFalse(self.brief.exists())

    def test_first_launch_claims_only_unclaimed_build_tickets_after_confirmation(self):
        self.prepare('--also', 'demo-2', 'demo-3', 'demo-4', '--model', 'openai-codex/gpt-6.3-astra')
        self.fill()
        self.env['READY'] = json.dumps([dict(id='demo-1', pickup='unclaimed'),
                                        dict(id='demo-2', pickup='building'),
                                        dict(id='demo-3', pickup='unclaimed'),
                                        dict(id='demo-5', pickup='unclaimed')])
        self.cli('start', 'demo-1')
        self.assertEqual([c for c in self.calls if c[:3] == ['hc', 'get', 't9'] or c[:2] == ['docket', 'update']], [
            ['hc', 'get', 't9', '--json'],
            ['hc', 'get', 't9', '--json'],
            ['docket', 'update', 'demo-1', '--status', 'in_progress'],
            ['docket', 'update', 'demo-3', '--status', 'in_progress'],
        ])

    def test_main_checkout_busy_before_prepare_and_start(self):
        import fcntl
        lock = os.open(self.repo/'.git/objects', os.O_RDONLY)
        try:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assertIn('checkout lock busy', self.prepare(code=2))
            self.assertFalse(self.tree.exists())
            fcntl.flock(lock, fcntl.LOCK_UN)
            self.prepare()
            self.fill()
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assertIn('checkout lock busy', self.cli('start', 'demo-1', code=2))
            self.assertFalse(any(call[:2] == ['hc','run'] for call in self.calls))
        finally:
            os.close(lock)

    def test_scope_rejects_stray_before_creating_build(self):
        self.env['OWN'] = json.dumps(dict(role='coordinator', scope='demo-a'))
        self.assertIn('demo-2', self.prepare('--also', 'demo-2', code=2))
        self.env['PARENT'] = 'demo-b'
        self.assertIn('demo-1', self.prepare(code=2))
        self.assertFalse(self.tree.exists())

    def test_scope_registration(self):
        self.env['OWN'] = json.dumps(dict(role='coordinator', scope='demo-a'))
        self.prepare()
        self.fill()
        self.env.update(CHECK_LOCK='1', PARENT='demo-b')
        self.unchanged('start', 'demo-1')
        self.env.update(PARENT='demo-nested', CAPACITY='{"running":1,"next":[],"status":"limit reached"}')
        self.unchanged('start', 'limit reached')
        self.assertFalse(any(c[:2] == ['hc','run'] for c in self.calls))
        del self.env['CAPACITY']
        self.cli('start', 'demo-1')
        self.assertIn(['docket','ready','--go','--scope','demo-a','--json'], self.calls)
        run, = [c for c in self.calls if c[:2] == ['hc','run']]
        self.assertIn('scope=demo-a', run)
        self.assertIn('ticket=demo-1', run)

    def test_scope_loss_does_not_widen_prepared_build(self):
        self.env['OWN'] = json.dumps(dict(role='coordinator', scope='demo-a'))
        self.prepare()
        self.fill()
        del self.env['OWN']
        self.unchanged('start', 'scope changed')

    def test_repo_scope_changes_after_prepare(self):
        self.prepare('--also', 'demo-2')
        self.fill()
        self.env['PEER'] = 'demo-b'
        self.unchanged('start', 'demo-2')
        self.env['PEER'] = 'demo-a'
        self.unchanged('start', 'demo-1')
        self.assertFalse(any(c[:2] == ['hc','run'] for c in self.calls))

    def test_repo_scope_launch_for_uncovered_initiative(self):
        self.env['PEER'] = 'demo-b'
        self.prepare()
        self.fill()
        self.cli('start', 'demo-1')
        self.assertIn(['docket','ready','--go','--scope','repo','--json'], self.calls)
        run, = [c for c in self.calls if c[:2] == ['hc','run']]
        self.assertFalse(any(arg.startswith('scope=') for arg in run))

    def test_two_ticket_start(self):
        self.prepare('--also', 'demo-2', '--model', 'provider/test')
        self.assertIn('demo-2', self.brief.read_text())
        self.assertNotIn('docket update', self.brief.read_text())
        self.assertIn('Do not change ticket status', self.brief.read_text())
        self.fill()
        self.assertIn('t9', self.cli('start', 'demo-1'))
        self.assertIn(['hc', 'run', '--bg', '--outlive-parent', '--json', '--name', 'demo-build',
                       '--cwd', str(self.tree), '--label', 'ticket=demo-1', '--label', 'herdr.space=demo-build',
                       '--', 'env', 'DEVSERVE_OWNER=demo-build', 'pi', '--model', 'provider/test'], self.calls)
        self.assertIn(['hc', 'send', 't9', f'Read {self.brief} and do what it says.'], self.calls)
        self.assertIn(['docket', 'hold', 'demo-2', '--reason', 'Built in the same build as demo-1',
                       '--waits-on', 'demo-1'], self.calls)
        self.assertIn('Terminal: t9', self.loop.read_text())
        self.assertIn('working', self.loop.read_text())

    def default_fills(self):
        template = (SCRIPT.parents[1]/'brief-template.md').read_text()
        source = self.root/'fills.md'
        source.write_text(''.join(f'## {name}\n{NONE if name == "Design" else name}\n'
                                  for name in re.findall(r'<<FILL: (.*?)>>', template)))
        return source

    def go_without_model(self, source, code=0):
        return self.cli('go', 'demo-1', '--name', 'demo-build', '--branch', 'feat/demo-1-launch',
                        '--from', source, code=code)

    def test_template_default_is_sonnet_in_claude_code(self):
        header = (SCRIPT.parents[1]/'brief-template.md').read_text().split('\n', 1)[0]
        self.assertEqual(header, 'Default model: claude:claude-sonnet-5-6')

    def test_default_go_runs_claude_code(self):
        self.env.pop('CLAUDE_CONFIG_DIR', None)
        self.go_without_model(self.default_fills())
        self.assertEqual(self.claude_run(), f'Read {self.brief} and do what it says.')
        self.assertIn('- Model: claude:claude-sonnet-5-6\n', self.loop.read_text())

    def test_default_prepare_records_claude_code(self):
        self.prepare()
        self.assertIn('- Model: claude:claude-sonnet-5-6\n', self.loop.read_text())

    def test_default_go_under_codex_uses_codex_model(self):
        self.env['COORDINATOR_HARNESS'] = 'codex'
        self.go_without_model(self.default_fills())
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[-5:-1], ['--model', 'gpt-6.3-astra', '--add-dir', str(self.repo)])
        self.assertIn('- Model: gpt-6.3-astra\n', self.loop.read_text())

    def test_default_prepare_under_codex_records_codex_model(self):
        self.env['COORDINATOR_HARNESS'] = 'codex'
        self.prepare()
        self.assertIn('- Model: gpt-6.3-astra\n', self.loop.read_text())

    def test_default_without_claude_program_stops_before_anything(self):
        (self.root/'claude').unlink()
        (self.root/'git').symlink_to(shutil.which('git'))
        self.env['PATH'] = str(self.root)
        source = self.default_fills()
        for error in (self.go_without_model(source, code=2), self.prepare(code=2)):
            self.assertIn('claude is not on PATH', error)
            self.assertIn('name a model with --model', error)
        self.assertFalse(self.tree.exists() or self.loop.exists() or self.brief.exists())
        self.assertFalse((self.root/'.claude.json').exists())
        self.assertFalse(any(c[:2] == ['hc', 'run'] or c[0] == 'pi' for c in self.calls))

    def claude_run(self):
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--cwd') + 1], str(self.tree))
        self.assertIn('ticket=demo-1', run)
        self.assertIn('herdr.space=demo-build', run)
        command = run[run.index('--') + 3:]
        self.assertEqual(command[:8], ['claude', '--model', 'claude-sonnet-5-6', '--permission-mode', 'auto',
                                       '--autocompact', '150000', '--session-id'])
        self.assertRegex(command[8], r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$')
        self.assertEqual(len(command), 10)
        # No Pi screen checks, pin or second prompt.
        self.assertFalse(any(c[:2] in (['hc', 'read'], ['hc', 'keys'], ['hc', 'send']) or c[0] == 'pi'
                             for c in self.calls))
        config = json.loads((self.root/'.claude.json').read_text())
        self.assertEqual(config['projects'], {str(self.tree): {'hasTrustDialogAccepted': True}})
        return command[9]

    def test_claude_go(self):
        self.env.pop('CLAUDE_CONFIG_DIR', None)
        template = (SCRIPT.parents[1]/'brief-template.md').read_text()
        source = self.root/'fills.md'
        source.write_text(''.join(f'## {name}\n{NONE if name == "Design" else name}\n'
                                  for name in re.findall(r'<<FILL: (.*?)>>', template)))
        self.go('--from', source, '--model', 'claude:claude-sonnet-5-6')
        self.assertEqual(self.claude_run(), f'Read {self.brief} and do what it says.')
        self.assertIn('- Model: claude:claude-sonnet-5-6\n', self.loop.read_text())
        self.assertIn(['docket', 'update', 'demo-1', '--status', 'in_progress'], self.calls)

    def test_claude_go_refuses_before_prepare(self):
        self.go('--from', self.root/'absent', '--model', 'claude:bad name', code=2)
        self.env['COORDINATOR_HARNESS'] = 'codex'
        self.assertIn('unset COORDINATOR_HARNESS',
                      self.go('--from', self.root/'absent', '--model', 'claude:claude-sonnet-5-6', code=2))
        self.assertIn('unset COORDINATOR_HARNESS', self.prepare('--model', 'claude:claude-sonnet-5-6', code=2))
        self.assertFalse(self.loop.exists())
        self.assertFalse(self.tree.exists())
        self.assertFalse((self.root/'.claude.json').exists())

    def test_claude_start_keeps_go_and_capacity_checks(self):
        self.env.pop('CLAUDE_CONFIG_DIR', None)
        self.prepare('--model', 'claude:claude-sonnet-5-6')
        self.fill()
        for change in (dict(READY='[{"id":"demo-1","pickup":"held"}]'), dict(READY='[]'),
                       dict(CAPACITY='{"running":0,"next":[]}'), dict(CAPACITY='{"status":"parked"}')):
            with self.subTest(change=change):
                before = dict(self.env)
                self.env.update(change)
                self.cli('start', 'demo-1', code=2)
                self.env = before
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.assertFalse((self.root/'.claude.json').exists())

    def test_claude_unreadable_trust_config_stops_before_launch(self):
        self.env.pop('CLAUDE_CONFIG_DIR', None)
        self.prepare('--model', 'claude:claude-sonnet-5-6')
        self.fill()
        (self.root/'.claude.json').write_text('{broken')
        self.assertIn('cannot read', self.cli('start', 'demo-1', code=2))
        self.assertNotIn('- Launch: attempted', self.loop.read_text())
        self.assertEqual((self.root/'.claude.json').read_text(), '{broken')
        (self.root/'.claude.json').unlink()
        self.assertEqual(self.cli('start', 'demo-1'), 't9')

    def test_claude_unconfirmed_start_is_not_retried(self):
        self.env.pop('CLAUDE_CONFIG_DIR', None)
        self.prepare('--model', 'claude:claude-sonnet-5-6')
        self.fill()
        self.env['GET'] = '{"state":"finished","turn":0,"status":null}'
        self.assertIn('startup unconfirmed', self.cli('start', 'demo-1', code=1))
        self.assertIn('already attempted', self.cli('start', 'demo-1', code=2))

    def test_claude_restart(self):
        self.env.pop('CLAUDE_CONFIG_DIR', None)
        self.failed_start()
        self.assertEqual(self.cli('restart', 'demo-1', '--model', 'claude:claude-sonnet-5-6'), 't10')
        self.assertEqual(self.claude_run(), f'Read {self.brief} and do what it says.')
        self.assertIn('- Restart model: claude:claude-sonnet-5-6\n', self.loop.read_text())

    def test_claude_round_in_new_terminal(self):
        self.env.pop('CLAUDE_CONFIG_DIR', None)
        self.park('--model', 'first/model')
        self.env.update(BRIEF_SUFFIX='-r2', REPORT_SUFFIX='-r2')
        findings = self.root/'findings.md'
        findings.write_text('## This round\nFinish in Claude Code.')
        self.log.write_text('')
        self.cli('round', 'demo-1', '--from', findings, '--model', 'claude:claude-sonnet-5-6')
        self.assertEqual(self.claude_run(), f'Read {self.docs/"brief-r2.md"} and do what it says.')
        self.assertIn('- Model: claude:claude-sonnet-5-6\n', self.loop.read_text())

    def test_claude_round_never_changes_a_live_terminal(self):
        self.live_build('done')
        self.env.update(BRIEF_SUFFIX='-r2', REPORT_SUFFIX='-r2')
        findings = self.root/'findings.md'
        findings.write_text('## This round\nFinish in Claude Code.')
        before = self.loop.read_text()
        self.assertIn('stop that terminal', self.cli('round', 'demo-1', '--from', findings,
                                                      '--model', 'claude:claude-sonnet-5-6', code=2))
        self.assertEqual(self.loop.read_text(), before)
        self.assertFalse((self.docs/'brief-r2.md').exists())
        self.assertFalse(any(c[:2] in (['hc', 'run'], ['hc', 'send']) for c in self.calls))

    def test_codex_harness_starts_codex_build(self):
        self.env['COORDINATOR_HARNESS'] = 'codex'
        self.prepare()
        self.assertIn('- Model: gpt-6.3-astra\n', self.loop.read_text())
        self.fill()
        self.assertIn('t9', self.cli('start', 'demo-1'))
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        command = run[run.index('--') + 3:]
        self.assertEqual(Path(command[0]).name, 'codex-docket')
        self.assertEqual(command[1:], ['--model', 'gpt-6.3-astra', '--add-dir', str(self.repo),
                                       f'Read {self.brief} and do what it says.'])
        self.assertFalse(any(c[:2] in (['hc', 'read'], ['hc', 'keys'], ['hc', 'send']) for c in self.calls))

    def test_pi_pinned_start_sends_prompt_and_claims_ticket(self):
        self.prepare('--model', 'agy/gemini-4-neon')
        self.fill()
        self.env['SCREENS'] = json.dumps(['(agy) gemini-4-neon • medium\n● Bifrost · pinned\n'])
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[-2:], ['--model', 'agy/gemini-4-neon'])
        self.assertFalse(any(c[:2] == ['hc', 'keys'] for c in self.calls))
        send_cmd = ['hc', 'send', 't9', f'Read {self.brief} and do what it says.']
        claim_cmd = ['docket', 'update', 'demo-1', '--status', 'in_progress']
        self.assertIn(send_cmd, self.calls)
        self.assertIn(claim_cmd, self.calls)
        self.assertLess(self.calls.index(send_cmd), self.calls.index(claim_cmd))

    def test_pi_right_model_bifrost_on_pins_then_sends_prompt_and_claims(self):
        self.prepare('--model', 'anthropic/claude-opus-5-5')
        self.fill()
        self.env['SCREENS'] = json.dumps([
            '(anthropic) claude-opus-5-5 • high\n● Bifrost · on\n',
            '(anthropic) claude-opus-5-5 • high\n● Bifrost · pinned\n',
        ])
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        keys_calls = [c for c in self.calls if c[:2] == ['hc', 'keys']]
        self.assertEqual(keys_calls, launch_mod.bifrost_pin_commands('t9'))
        send_cmd = ['hc', 'send', 't9', f'Read {self.brief} and do what it says.']
        claim_cmd = ['docket', 'update', 'demo-1', '--status', 'in_progress']
        self.assertIn(send_cmd, self.calls)
        self.assertIn(claim_cmd, self.calls)
        last_key_idx = max(i for i, c in enumerate(self.calls) if c[:2] == ['hc', 'keys'])
        self.assertLess(last_key_idx, self.calls.index(send_cmd))
        self.assertLess(self.calls.index(send_cmd), self.calls.index(claim_cmd))

    def test_pi_trust_prompt_refused_session_only_before_prompt_and_claim(self):
        self.prepare('--model', 'agy/gemini-4-neon')
        self.fill()
        self.env['SCREENS'] = json.dumps([
            'Trust project folder?\n1. Trust\n5. Do not trust (this session only)\n',
            '(agy) gemini-4-neon • medium\n● Bifrost · pinned\n',
        ])
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        trust_cmd = ['hc', 'keys', 't9', 'down', 'down', 'down', 'down', 'enter']
        send_cmd = ['hc', 'send', 't9', f'Read {self.brief} and do what it says.']
        claim_cmd = ['docket', 'update', 'demo-1', '--status', 'in_progress']
        self.assertIn(trust_cmd, self.calls)
        self.assertIn(send_cmd, self.calls)
        self.assertIn(claim_cmd, self.calls)
        self.assertLess(self.calls.index(trust_cmd), self.calls.index(send_cmd))
        self.assertLess(self.calls.index(send_cmd), self.calls.index(claim_cmd))

    def test_pi_wrong_model_stays_wrong_unconfirmed_no_send_no_claim(self):
        self.prepare('--model', 'anthropic/claude-opus-5-5')
        self.fill()
        self.env['SCREENS'] = json.dumps([
            '(openai-codex) gpt-6.3-astra • medium\n● Bifrost · on\n',
        ])
        self.cli('start', 'demo-1', code=1)
        self.assertEqual(
            [c for c in self.calls if c[:2] == ['hc', 'keys']],
            launch_mod.model_switch_commands('t9', 'anthropic/claude-opus-5-5'),
        )
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))
        self.assertFalse(any(c[:2] == ['docket', 'update'] for c in self.calls))
        self.assertIn('model=openai-codex/gpt-6.3-astra pin=on', self.loop.read_text())

    def refuse_start(self):
        self.cli('start', 'demo-1', code=2)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_start_without_prepare_says_what_to_run(self):
        error = self.cli('start', 'demo-1', code=2)
        self.assertIn('no build prepared for demo-1', error)
        self.assertIn('launch.py prepare', error)
        self.assertNotIn('Errno', error)

    def test_self_cannot_start(self):
        self.assertEqual(self.prepare('--self', '--design', 'none'), str(self.tree))
        self.assertIn('- Design: ' + NONE, self.loop.read_text())
        self.assertFalse(self.brief.exists())
        self.assertIn('- Author: coordinator\n', self.loop.read_text())
        self.assertNotIn('Terminal:', self.loop.read_text())
        self.unchanged('round', 'coordinator')
        self.assertIn('coordinator', self.cli('start', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_design_round(self):
        self.prepare()
        self.env.update(MARKED='demo-1', READY=json.dumps([
            dict(id='demo-1', pickup='needs_design', why='missing')]))
        template = self.brief.read_text()
        self.fill()
        self.cli('start', 'demo-1', code=2)
        self.brief.write_text(template)
        self.fill('Design round: mockups only')
        for remaining in (0, None, True):
            self.env['CAPACITY'] = json.dumps(dict(running=1, next=[], status='available', remaining=remaining))
            self.cli('start', 'demo-1', code=2)
        self.env['CAPACITY'] = json.dumps(dict(running=0, next=[], status='available', remaining=1))
        self.env['READY'] = self.env['READY'].replace('missing', 'pending')
        self.cli('start', 'demo-1', code=2)
        self.env['READY'] = self.env['READY'].replace('pending', 'missing')
        self.assertNotIn('Launch:', self.loop.read_text())
        self.assertEqual(self.cli('start', 'demo-1'), 't9')
        self.assertIn('- Design: Design round: mockups only', self.loop.read_text())
        self.unchanged('round', 'design round')

    def test_round_requires_all_labels(self):
        self.env['MARKED'] = 'demo-1'
        self.prepare('--also', 'demo-2')
        self.fill('Design round: mockups only')
        self.assertIn('demo-2', self.cli('start', 'demo-1', code=2))
        self.assertNotIn('Launch:', self.loop.read_text())

    def test_self_round(self):
        args = ('--self', '--design', 'round')
        self.prepare(*args, code=2)
        self.env['MARKED'] = 'demo-1'
        self.prepare(*args)
        self.assertIn('- Design: Design round: mockups only', self.loop.read_text())
        self.assertIn('- Report:', self.loop.read_text())

    def test_specified(self):
        self.prepare()
        self.fill(SPECIFIED)
        self.refuse_start()
        self.env['MARKED'] = 'demo-1'
        self.refuse_start()
        self.env.update(MARKED='', SPECIFIED='demo-1')
        original = self.brief.read_text()
        self.brief.write_text(original.replace(SPECIFIED, NONE))
        self.refuse_start()
        self.brief.write_text(original)
        self.assertIn('t9', self.cli('start', 'demo-1'))
        self.assertIn(SPECIFIED + '\n> Align left.\n> Keep it blue.', self.brief.read_text())
        self.assertIn('- Design: ' + SPECIFIED, self.loop.read_text())
        self.assertFalse(any(c[:2] == ['docket', 'question'] for c in self.calls))

    def test_design_required(self):
        self.prepare()
        self.env['MARKED'] = 'demo-1'
        for section in ('', '## Design\nNone', '## Design\nApproved: demo-q-1', '## Design\n' + NONE):
            with self.subTest(section=section):
                self.brief.write_text('## Goal\nwork\n' + section + '\n## Done when\ntested')
                error = self.cli('start', 'demo-1', code=2)
                self.assertIn('pictured option', error)
                if 'Approved:' in section:
                    self.assertIn('TICKET QUESTION PROPOSAL OPTION', error)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_design_approval(self):
        self.prepare()
        self.fill(LINE)
        self.env['QUESTION'] = json.dumps(QUESTION)
        self.refuse_start()  # unmarked
        self.env['MARKED'] = 'demo-1'
        self.env['QUESTION_EXIT'] = '1'
        self.refuse_start()
        del self.env['QUESTION_EXIT']
        for change in (dict(id='other'), dict(ticket='demo-epic'), dict(kind='choice'),
                       dict(status='open'), dict(answer='accept'), dict(answer={'pick': ['B']}),
                       dict(answer={'pick': ['Keep colour', 'B']}), dict(design_approved=False),
                       dict(design_approved=1), dict(proposal='b'*64), dict(approved_option='B'), None):
            with self.subTest(change=change):
                record = QUESTION.copy()
                if change:
                    record.update(change)
                else:
                    del record['design_approved']
                self.env['QUESTION'] = json.dumps(record)
                self.assertIn('pictured option', self.cli('start', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.env['QUESTION'] = json.dumps(QUESTION)
        self.assertIn('t9', self.cli('start', 'demo-1'))
        self.assertIn('- Design: ' + LINE, self.loop.read_text())

    def test_verify_design(self):
        args = ('--self', '--design', LINE)
        gap = dict(subject='demo-1', item='option', reason='superseded')
        self.env.update(MARKED='demo-1', VERIFY_EXIT='1',
                        VERIFY=json.dumps(dict(version=1, complete=False, gaps=[gap])))
        refusal = self.prepare(*args, code=2)
        for value in gap.values():
            self.assertIn(value, refusal)
        self.env['VERIFY'] = json.dumps(dict(version=1, complete=True, gaps=[]))
        for status in ('1', '2'):
            self.env['VERIFY_EXIT'] = status
            self.prepare(*args, code=2)
        self.env['VERIFY_EXIT'] = '0'
        self.prepare(*args)
        self.assertIn(['docket', 'pull', 'verify-design', LINE, '--json'], self.calls)
        self.assertNotIn(['docket', 'question', 'show', 'demo-q-1', '--json'], self.calls)

    def test_named_design(self):
        question = dict(QUESTION, design_options={'Keep colour': {'badge': {'after': IMAGE}}})
        self.env.update(MARKED='demo-1', QUESTION=json.dumps(question))
        self.prepare('--self', '--design', LINE)
        self.assertIn('- Design: ' + LINE, self.loop.read_text())

    def test_self_mixed_specified(self):
        self.env.update(MARKED='demo-1', QUESTION=json.dumps(QUESTION), SPECIFIED='demo-2')
        args = ('--self', '--also', 'demo-2', 'demo-3', '--design', LINE, '--design', 'specified')
        self.prepare(*args, '--design', 'specified', code=2)
        self.prepare(*args, '--design', 'none')
        self.assertEqual(re.findall('^- Design: (.*)$', self.loop.read_text(), re.M), [LINE, SPECIFIED, NONE])

    def test_self_design(self):
        self.assertIn('--design', self.prepare('--self', code=2))
        self.env.update(MARKED='demo-1 demo-2', QUESTION=json.dumps(QUESTION),
                        SECOND=json.dumps(QUESTION).replace('demo-1', 'demo-2').replace('demo-q-1', 'demo-q-2'))
        args = ('--self', '--also', 'demo-2', '--design')
        for value in ('none', 'demo-q-1', LINE):
            self.assertIn('pictured option', self.prepare(*args, value, code=2))
        self.assertFalse(self.tree.exists())
        second = LINE.replace('demo-1', 'demo-2').replace('demo-q-1', 'demo-q-2')
        self.prepare(*args, LINE, '--design', second)
        for line in (LINE, second):
            self.assertIn('- Design: ' + line, self.loop.read_text())

    def test_design_recorded_for_a_running_build(self):
        """A build launched as None whose ticket turns out visible takes the owner's pick."""
        self.prepare()
        self.fill()
        self.cli('start', 'demo-1')
        launched = self.loop.read_text()
        self.assertIn('- Design: ' + NONE, launched)
        self.env['QUESTION'] = json.dumps(QUESTION)
        # Unlabelled ticket, then every way the pick can fail to be the owner's current one.
        self.assertIn('must agree', self.cli('design', 'demo-1', '--design', LINE, code=2))
        self.env['MARKED'] = 'demo-1'
        for change in (dict(design_approved=False), dict(status='open'), dict(proposal='b' * 64),
                       dict(answer={'pick': ['B']}), dict(kind='choice')):
            with self.subTest(change=change):
                self.env['QUESTION'] = json.dumps(dict(QUESTION, **change))
                self.assertIn('pictured option', self.cli('design', 'demo-1', '--design', LINE, code=2))
        self.env['QUESTION'] = json.dumps(QUESTION)
        for value in ('none', 'round', NONE, 'Design round: mockups only', 'demo-q-1'):
            with self.subTest(value=value):
                self.cli('design', 'demo-1', '--design', value, code=2)
        self.assertEqual(self.loop.read_text(), launched)

        self.cli('design', 'demo-1', '--design', LINE)
        text = self.loop.read_text()
        self.assertEqual(re.findall(r'^- Design: *(.*)$', text, re.M), [LINE])
        self.assertIn('- Design replaced: ' + NONE, text)
        self.assertEqual(text.replace('- Design: ' + LINE + '\n', '').split('- Design replaced:')[0],
                         launched.replace('- Design: ' + NONE + '\n', ''))
        self.assertEqual(self.loop.stat().st_nlink, 1)
        # Same pick again changes nothing.
        self.cli('design', 'demo-1', '--design', LINE)
        self.assertEqual(self.loop.read_text(), text)

    def test_design_record_refuses_rounds_and_retired_builds(self):
        self.env.update(MARKED='demo-1', QUESTION=json.dumps(QUESTION))
        self.assertIn('no build', self.cli('design', 'demo-1', '--design', LINE, code=2))
        self.prepare('--self', '--design', 'round')
        before = self.loop.read_text()
        self.assertIn('design round', self.cli('design', 'demo-1', '--design', LINE, code=2))
        self.assertEqual(self.loop.read_text(), before)
        self.git('worktree', 'remove', self.tree)
        self.assertIn('retired', self.cli('design', 'demo-1', '--design', LINE, code=2))
        self.assertEqual(self.loop.read_text(), before)

    def test_blank(self):
        self.prepare()
        self.refuse_start()

    def test_undo_window_prevents_start_despite_capacity(self):
        self.prepare()
        self.fill()
        self.env['READY'] = '[{"id":"demo-1","pickup":"waiting_for_undo"}]'
        self.unchanged('start', 'wait for the undo window to end')
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_held_despite_capacity(self):
        self.prepare()
        self.fill()
        self.env['READY'] = '[{"id":"demo-1","pickup":"held"}]'
        self.assertIn('docket release', self.cli('start', 'demo-1', code=2))
        self.assertNotIn('Launch:', self.loop.read_text())
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_stopped_pickup_points_to_existing_build_before_availability_check(self):
        self.prepare()
        self.fill()
        self.env['LABEL'] = 'ticket=demo-1'
        for kind in ('turn_ended', 'build_blocked', 'build_error'):
            with self.subTest(kind=kind):
                self.env['READY'] = json.dumps([{'id': 'demo-1', 'pickup': kind}])
                self.env['STALLED'] = json.dumps({'tickets': [
                    {'id': 'other', 'accounted': {'kind': kind, 'terminal': 't2'}},
                    {'id': 'demo-1', 'accounted': {'kind': kind, 'terminal': 't7'}}]})
                error = self.cli('start', 'demo-1', code=2)
                self.assertIn('hc read t7', error)
                self.assertIn('no second build', error)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_review_masks_terminal_use_ticket_label_or_explain_lookup(self):
        self.env['ISSUE_CHAT'] = '1'
        self.prepare()
        self.fill()
        self.env['READY'] = '[{"id":"demo-1","pickup":"turn_ended"}]'
        self.env['STALLED'] = '{"tickets":[{"id":"demo-1","accounted":{"kind":"in_review"}}]}'
        self.assertIn('hc ls --label ticket=demo-1', self.cli('start', 'demo-1', code=2))
        self.env['LABEL'] = 'ticket=demo-1'
        self.assertIn('hc read t8', self.cli('start', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_missing_pickup(self):
        self.prepare()
        self.fill()
        self.env['READY'] = '[{"id":"other","pickup":"unclaimed"}]'
        self.refuse_start()

    def test_unretired_self_change(self):
        self.prepare('--self', '--design', 'none')
        original = self.loop.read_bytes()
        self.cli('prepare', 'demo-1', '--name', 'second', '--branch', 'feat/second', code=2)
        self.assertEqual(self.loop.read_bytes(), original)
        self.assertFalse((self.root/'second').exists())

    def test_retirement_stopped_before_branch_removal(self):
        self.prepare('--self', '--design', 'none')
        original = self.loop.read_bytes()
        self.git('worktree', 'remove', self.tree)
        self.assertIn('inspect existing build', self.prepare('--self', '--design', 'none', branch='feat/second', code=2))
        self.assertEqual(self.loop.read_bytes(), original)
        self.assertFalse(self.tree.exists())

    def test_parked_despite_free_slots(self):
        self.prepare()
        self.fill()
        self.env['CAPACITY'] = '{"status":"parked","running":1,"remaining":2,"next":[]}'
        error = self.cli('start', 'demo-1', code=2)
        self.assertIn('demo-1: this project is parked; only the owner brings it back', error)
        self.assertFalse(any(c[:2] in (['hc', 'run'], ['docket', 'hold']) for c in self.calls))

    # sk-h8c: ported from desktop skills 6ffb724ef (sk-rdz), 493ef25dd (sk-vk9), e526f1776 (sk-xr6.44).
    def slots(self, reply='{"state":"granted"}', code=0, err=''):
        self.env.update(SLOT='1', SLOT_REPLY=reply, SLOT_EXIT=str(code), SLOT_ERR=err)

    def slot_calls(self):
        return [c[2:] for c in self.calls if c[:2] == ['docket', 'slot'] and c[2:] != ['--help']]

    def test_granted_slot_starts_while_ready_says_waiting(self):
        # docket-nwi.11: capacity grants on read; ready --go can still say waiting_for_slot.
        self.prepare()
        self.fill()
        self.env['READY'] = '[{"id":"demo-1","pickup":"waiting_for_slot"}]'
        self.env['CAPACITY'] = '{"status":"limit reached","running":4,"remaining":0,"next":["demo-1"]}'
        self.assertIn('t9', self.cli('start', 'demo-1'))

    def test_waiting_without_grant_still_refused(self):
        self.prepare()
        self.fill()
        self.env['READY'] = '[{"id":"demo-1","pickup":"waiting_for_slot"}]'
        self.env['CAPACITY'] = '{"status":"available","running":3,"remaining":1,"next":["demo-11"]}'
        self.assertIn('not unclaimed in docket ready --go', self.cli('start', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_granted_new_start_starts_when_next(self):
        # Shape captured from docket 87e8c8a9: pickup granted, ticket listed in capacity next and granted.
        self.prepare()
        self.fill()
        self.env['READY'] = '[{"id":"demo-1","pickup":"granted"}]'
        self.env['CAPACITY'] = json.dumps(dict(status='available', running=1, remaining=9, next=['demo-1'], granted=[
            dict(ticket='demo-1', project='demo', job='new', slot='guaranteed',
                 at='2026-12-21T16:24:16Z', expires='2026-12-21T16:34:16Z')]))
        self.assertIn('t9', self.cli('start', 'demo-1'))

    # Docket lists a finishing job's grant in capacity granted, never in next.
    def grant(self, job='after_pick', expires='2999-01-01T00:00:00.123456789Z', **extra):
        return dict(ticket='demo-1', project='demo', job=job, slot='shared',
                    at='2026-01-01T00:00:00Z', expires=expires, id=1, **extra)

    def granted_only(self, *rows, pickup='granted', granted=None):
        self.env['READY'] = json.dumps([dict(id='demo-1', pickup=pickup, status='open')])
        self.env['CAPACITY'] = json.dumps(dict(status='limit reached', running=4, remaining=0, next=[],
                                               granted=list(rows) if granted is None else granted))

    def picked(self):
        self.env.update(MARKED='demo-1', QUESTION=json.dumps(QUESTION))

    def launched(self):
        return any(c[:2] in (['hc', 'run'], ['hc', 'send']) for c in self.calls)

    def fills(self, design):
        template = (SCRIPT.parents[1]/'brief-template.md').read_text()
        source = self.root/'fills.md'
        source.write_text(''.join(f'## {name}\n{design if name == "Design" else name}\n'
                                  for name in re.findall(r'<<FILL: (.*?)>>', template)))
        return source

    def test_go_starts_after_pick_grant_outside_next(self):
        self.picked()
        self.granted_only(self.grant())
        self.assertEqual(self.go('--from', self.fills(LINE)).splitlines()[-1], 't9')

    def test_start_starts_after_pick_grant_outside_next(self):
        self.picked()
        self.prepare()
        self.fill(LINE)
        for pickup in ('granted', 'unclaimed', 'waiting_for_slot'):
            with self.subTest(pickup=pickup):
                loop = self.loop.read_text()
                self.granted_only(self.grant(), pickup=pickup)
                self.assertEqual(self.cli('start', 'demo-1').splitlines()[-1], 't9')
                self.loop.write_text(loop)

    def test_after_pick_refuses_bad_grants_and_says_what_to_run(self):
        self.picked()
        self.prepare()
        self.fill(LINE)
        good = self.grant()
        cases = {
            'missing': dict(rows=[]),
            'other ticket': dict(rows=[dict(good, ticket='demo-2')]),
            'expired': dict(rows=[self.grant(expires='2000-01-01T00:00:00Z')]),
            'wrong job': dict(rows=[self.grant('fix_round')]),
            'new start job': dict(rows=[self.grant('new')]),
            'duplicate': dict(rows=[good, good]),
            'not a list': dict(granted=5),
            'row not an object': dict(rows=['demo-1']),
            'no job': dict(rows=[{k: v for k, v in good.items() if k != 'job'}]),
            'no expiry': dict(rows=[{k: v for k, v in good.items() if k != 'expires'}]),
            'bad expiry': dict(rows=[self.grant(expires='soon')]),
            'no timezone': dict(rows=[self.grant(expires='2999-01-01T00:00:00')]),
        }
        for pickup in ('granted', 'unclaimed'):
            for name, case in cases.items():
                with self.subTest(name, pickup=pickup):
                    self.granted_only(*case.get('rows', []), pickup=pickup, granted=case.get('granted'))
                    error = self.cli('start', 'demo-1', code=2)
                    self.assertIn('docket slot ask demo-1 after_pick', error)
                    self.assertIn('Slot granted', error)
                    self.assertFalse(self.launched())
        self.assertNotIn('Launch:', self.loop.read_text())

    def test_after_pick_grant_does_not_replace_the_owner_pick(self):
        self.picked()
        self.env['QUESTION'] = json.dumps(dict(QUESTION, design_approved=False))
        self.prepare()
        self.fill(LINE)
        self.granted_only(self.grant())
        self.assertIn('no matching current approval', self.cli('start', 'demo-1', code=2))
        self.assertFalse(self.launched())

    def test_after_pick_grant_keeps_other_checks(self):
        self.picked()
        self.prepare()
        self.fill(LINE)
        for pickup, message in (('held', 'is held'), ('needs_design', 'needs design approval'),
                                ('waiting_for_undo', 'undo window'), ('map', 'planning'),
                                ('turn_ended', 'no second build')):
            with self.subTest(pickup):
                self.granted_only(self.grant(), pickup=pickup)
                self.assertIn(message, self.cli('start', 'demo-1', code=2))
                self.assertFalse(self.launched())

    def test_after_pick_grant_never_starts_a_design_round(self):
        self.env['MARKED'] = 'demo-1'
        self.prepare()
        self.fill('Design round: mockups only')
        for pickup in ('granted', 'unclaimed'):
            with self.subTest(pickup):
                self.granted_only(self.grant(), pickup=pickup)
                self.assertIn('approved pick', self.cli('start', 'demo-1', code=2))
                self.assertFalse(self.launched())

    def test_after_pick_grant_needs_a_pick_in_the_brief(self):
        self.prepare()
        self.fill()
        self.granted_only(self.grant())
        self.assertIn('approved pick', self.cli('start', 'demo-1', code=2))
        self.assertFalse(self.launched())

    def test_after_pick_waits_for_the_design_round_to_be_retired(self):
        self.env['MARKED'] = 'demo-1'
        self.prepare()
        self.fill('Design round: mockups only')
        self.env.update(READY=json.dumps([dict(id='demo-1', pickup='needs_design', why='missing')]),
                        CAPACITY='{"status":"available","running":0,"remaining":1,"next":[]}')
        self.cli('start', 'demo-1')
        (self.docs/'report.md').write_text('mockups')
        self.picked()
        self.granted_only(self.grant())
        fills = self.fills(LINE)
        error = self.go('--from', fills, code=2)
        self.assertIn('inspect existing build', error)
        self.assertIn('closeout.py retire demo-1 --design-round', error)
        self.git('worktree', 'remove', '--force', self.tree)
        self.git('branch', '-D', 'feat/demo-1-launch')
        self.assertEqual(self.go('--from', fills).splitlines()[-1], 't9')

    def test_granted_finishing_round_with_terminal_gone(self):
        self.park()
        self.granted_only(self.grant('fix_round'))
        original = self.brief
        brief = self.brief = Path(self.cli('round', 'demo-1'))
        self.fill_from(dict(self.sections(), Design=NONE))
        self.brief = original
        for rows in ([], [self.grant('after_pick')], [self.grant('fix_round', '2000-01-01T00:00:00Z')]):
            self.granted_only(*rows)
            self.log.write_text('')
            self.assertIn('docket slot ask demo-1 fix_round', self.cli('start', 'demo-1', code=2))
            self.assertFalse(self.launched())
        loop = self.loop.read_text()
        for job in ('fix_round', 'resume', 'step_up'):
            for pickup in ('granted', 'waiting_for_slot', 'unclaimed'):
                with self.subTest(job, pickup=pickup):
                    self.loop.write_text(loop)
                    self.granted_only(self.grant(job), pickup=pickup)
                    self.assertEqual(self.cli('start', 'demo-1').splitlines()[-1], 't10')
        self.assertIn(str(brief), self.loop.read_text())

    def test_granted_restart_with_terminal_gone(self):
        self.failed_start()
        self.granted_only(self.grant('resume'))
        self.assertEqual(self.cli('restart', 'demo-1').splitlines()[-1], 't10')

    def test_granted_not_in_next_refused(self):
        self.prepare()
        self.fill()
        self.env.update(READY='[{"id":"demo-1","pickup":"granted"}]', CAPACITY='{"running":0,"next":[]}')
        self.assertIn('not unclaimed in docket ready --go', self.cli('start', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_map_start_refused_with_owner_planning_message(self):
        self.prepare()
        self.fill()
        self.env.update(
            READY='[{"id":"demo-1","pickup":"map","hold":null,"labels":[],"stale_claim":false,"status":"open","title":"Map","why":null}]',
            CAPACITY='{"status":"available","running":0,"remaining":1,"next":["demo-1"],"granted":[]}',
        )
        err = self.cli('start', 'demo-1', code=2)
        self.assertIn('map', err)
        self.assertIn('planning', err)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_consumer_contract_v1_fields_and_pickups_on_start(self):
        contract = json.loads(Path(__file__).resolve().with_name('consumer_contract.json').read_text())
        ready_fields = contract['launcher_fields']['ready --go']
        cap_fields = contract['launcher_fields']['capacity']
        granted_fields = contract['launcher_fields']['capacity.granted[]']
        self.assertIn('state', contract['launcher_fields']['slot ask'])
        for field in ('hold', 'id', 'labels', 'pickup', 'stale_claim', 'status', 'title', 'why'):
            self.assertIn(field, ready_fields)
        for field in ('granted', 'ids', 'next', 'remaining', 'running', 'status'):
            self.assertIn(field, cap_fields)
        for field in ('expires', 'job', 'ticket'):
            self.assertIn(field, granted_fields)
        self.prepare()
        self.fill()
        for pickup in contract['pickup_values']:
            if pickup in ('unclaimed', 'granted', 'waiting_for_slot'):
                continue
            with self.subTest(pickup=pickup):
                row = {
                    'id': 'demo-1', 'pickup': pickup, 'hold': None, 'labels': [],
                    'stale_claim': False, 'status': 'open', 'title': 'Demo',
                    'why': 'missing' if pickup == 'needs_design' else None,
                }
                capacity = {
                    'status': 'available', 'running': 0, 'remaining': 1,
                    'ids': [], 'next': [], 'granted': [],
                }
                self.env['READY'] = json.dumps([row])
                self.env['CAPACITY'] = json.dumps(capacity)
                self.cli('start', 'demo-1', code=2)
                self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        for pickup in ('unclaimed', 'granted', 'waiting_for_slot'):
            with self.subTest(pickup=pickup):
                case = LaunchTest('test_go')
                case.setUp()
                try:
                    case.prepare()
                    case.fill()
                    row = {
                        'id': 'demo-1', 'pickup': pickup, 'hold': None, 'labels': [],
                        'stale_claim': False, 'status': 'open', 'title': 'Demo', 'why': None,
                    }
                    granted_row = {'ticket': 'demo-1', 'job': 'new', 'expires': '2026-12-22T18:00:00Z'}
                    capacity = {
                        'status': 'available', 'running': 0, 'remaining': 1,
                        'ids': [], 'next': ['demo-1'],
                        'granted': [granted_row] if pickup == 'granted' else [],
                    }
                    case.env['READY'] = json.dumps([row])
                    case.env['CAPACITY'] = json.dumps(capacity)
                    self.assertIn('t9', case.cli('start', 'demo-1'))
                finally:
                    case.tearDown()
                    case.doCleanups()

    def test_first_launch_claims_granted_and_slot_waiting_tickets(self):
        self.prepare('--also', 'demo-2', 'demo-3')
        self.fill()
        self.env['READY'] = json.dumps([dict(id='demo-1', pickup='granted', status='open'),
                                        dict(id='demo-2', pickup='waiting_for_slot', status='open'),
                                        dict(id='demo-3', pickup='waiting_for_slot', status='in_progress')])
        self.assertIn('t9', self.cli('start', 'demo-1'))
        self.assertEqual([c for c in self.calls if c[:2] == ['docket', 'update']], [
            ['docket', 'update', 'demo-1', '--status', 'in_progress'],
            ['docket', 'update', 'demo-2', '--status', 'in_progress'],
        ])

    def round_source(self):
        source = self.root/'findings.md'
        source.write_text('## This round\nFix the gate.')
        return source

    def test_round_asks_for_grant_then_sends(self):
        self.live_build('idle')
        self.slots()
        self.assertEqual(self.cli('round', 'demo-1', '--from', self.round_source()).splitlines()[-1], 't9')
        self.assertEqual(self.slot_calls(), [['ask', 'demo-1', 'fix_round', '--json']])
        self.assertTrue(any(c[:2] == ['hc', 'send'] for c in self.calls))

    def test_round_waiting_for_slot_sends_nothing(self):
        self.live_build('idle')
        self.slots('{"state":"waiting"}')
        before = self.loop.read_bytes()
        self.assertIn('waiting for a slot; nothing sent', self.cli('round', 'demo-1', '--from', self.round_source(), code=2))
        self.assertEqual(self.loop.read_bytes(), before)
        self.assertFalse(any(c[:2] in (['hc', 'send'], ['hc', 'run']) for c in self.calls))
        self.assertFalse((self.docs/'brief-r2.md').exists())

    def test_round_refused_ask_stops_with_docket_message(self):
        self.live_build('idle')
        self.slots(code=2, err='demo-1: no build for this ticket')
        self.assertIn('no build for this ticket', self.cli('round', 'demo-1', '--from', self.round_source(), code=2))
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in self.calls))

    def test_granted_rerun_uses_grant_without_asking(self):
        self.live_build('idle')
        self.slots()
        self.env['CAPACITY'] = '{"running":1,"next":["demo-1"],"granted":[{"ticket":"demo-1","job":"fix_round"}]}'
        self.assertEqual(self.cli('round', 'demo-1', '--from', self.round_source()).splitlines()[-1], 't9')
        self.assertEqual(self.slot_calls(), [])

    def test_no_slot_verb_round_unchanged(self):
        self.live_build('idle')
        self.assertEqual(self.cli('round', 'demo-1', '--from', self.round_source()).splitlines()[-1], 't9')
        self.assertEqual(self.slot_calls(), [])

    def test_build_limit_refusal(self):
        self.prepare()
        self.fill()
        for status, remaining, advice in (
                ('global limit unset', None, 'owner must set the build limit'),
                ('limit reached', 0, 'wait for a running build to finish')):
            self.env['CAPACITY'] = json.dumps({'status': status, 'running': 1,
                                               'remaining': remaining, 'next': []})
            for pickup in ('waiting_for_slot', 'unclaimed'):
                with self.subTest(status=status, pickup=pickup):
                    self.env['READY'] = json.dumps([{'id': 'demo-1', 'pickup': pickup}])
                    error = self.cli('start', 'demo-1', code=2)
                    self.assertIn(status, error)
                    self.assertIn(advice, error)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_legacy_null_capacity_never_grants_a_slot(self):
        self.prepare()
        self.fill()
        self.env['CAPACITY'] = json.dumps({'status': 'no limit configured', 'running': 0,
                                           'remaining': None, 'next': ['demo-1']})
        self.refuse_start()

    def test_no_capacity(self):
        self.prepare()
        self.fill()
        self.env['CAPACITY'] = '{"running":1,"next":["demo-11"]}'
        self.refuse_start()

    def test_inconsistent_capacity_never_launches(self):
        self.prepare()
        self.fill()
        for remaining, status in [(None, 'global limit unset'), (0, 'limit reached'), (True, 'available')]:
            self.env['CAPACITY'] = json.dumps(dict(running=0, next=['demo-1'], status=status,
                                                   remaining=remaining))
            self.refuse_start()

    def test_unreadable_herdr(self):
        self.prepare()
        self.fill()
        self.env['CAPACITY'] = '{"running":null,"next":["demo-1"]}'
        self.refuse_start()

    def test_late_label(self):
        self.prepare('--also', 'demo-2')
        self.fill()
        self.env['LABEL'] = 'ticket=demo-2'
        self.refuse_start()

    def test_changed_target(self):
        self.prepare()
        self.fill()
        self.git('switch', '-q', '--detach', cwd=self.tree)
        self.refuse_start()

    def test_exited_never_relaunches(self):
        self.prepare()
        self.fill()
        self.env['GET'] = '{"state":"finished","turn":1,"status":{"state":"done"}}'
        self.cli('start', 'demo-1', code=1)
        self.assertIn('Terminal: t9', self.loop.read_text())
        self.assertIn('finished', self.loop.read_text())
        self.assertFalse(any(c[:2] == ['docket', 'update'] for c in self.calls))
        self.cli('start', 'demo-1', code=2)
        self.assertEqual(sum(c[:2] == ['hc', 'run'] for c in self.calls), 1)

    def failed_start(self):
        self.prepare('--model', 'first/model')
        self.fill()
        self.env['GET'] = '{"state":"live","turn":0,"status":{"state":"idle"}}'
        self.cli('start', 'demo-1', code=1)
        self.assertIn('status=idle turn=0', self.loop.read_text())
        del self.env['GET']
        self.env.update(ADDRESS='t10', BRIEF_SUFFIX='-r2')
        self.log.write_text('')

    def test_restart_after_idle_start(self):
        self.failed_start()
        self.unchanged('start', 'already attempted')
        findings = self.root/'findings.md'
        findings.write_text('## This round\nRetry')
        self.assertIn('mismatched round paths', self.cli('round', 'demo-1', '--from', findings, code=2))
        before = self.loop.read_text()
        (self.tree/'.pi').mkdir()
        (self.tree/'.pi/session').touch()
        self.assertEqual(self.cli('restart', 'demo-1', '--model', 'second/model'), 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[-2:], ['--model', 'second/model'])
        self.assertIn(['hc', 'send', 't10', f'Read {self.brief} and do what it says.'], self.calls)
        text = self.loop.read_text()
        self.assertTrue(text.startswith(before))
        self.assertIn('- Model: first/model', before)
        self.assertIn('- Terminal: t9', before)
        self.assertRegex(text, r'- Restart: \S+ previous terminal t9, reason startup failed')
        self.assertIn('- Restart model: second/model', text)
        self.assertIn('- Restart terminal: t10', text)
        self.assertIn('status=working', text[len(before):])

    def test_codex_restart_checks_and_uses_replacement_model(self):
        self.failed_start()
        self.env['COORDINATOR_HARNESS'] = 'codex'
        self.cli('restart', 'demo-1', '--model', 'unlisted', code=2)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        self.assertEqual(self.cli('restart', 'demo-1', '--model', 'gpt-6.3-astra'), 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[-5:-1], ['--model', 'gpt-6.3-astra', '--add-dir', str(self.repo)])
        self.assertIn('- Restart model: gpt-6.3-astra', self.loop.read_text())

    def test_restart_scoped_build(self):
        self.env['OWN'] = json.dumps(dict(role='coordinator', scope='demo-a'))
        self.failed_start()
        self.env['CHECK_LOCK'] = '1'
        self.assertEqual(self.cli('restart', 'demo-1', '--model', 'second/model'), 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        labels = [run[i+1] for i, arg in enumerate(run) if arg == '--label']
        self.assertIn('ticket=demo-1', labels)
        self.assertIn('scope=demo-a', labels)
        self.assertEqual(run[run.index('--model') + 1], 'second/model')
        self.assertIn(['docket', 'stalled', '--scope', 'demo-a', '--json'], self.calls)
        self.assertIn('- Coordinator scope: demo-a', self.loop.read_text())
        self.assertIn('- Restart terminal: t10', self.loop.read_text())

    def test_restart_guards(self):
        self.prepare()
        self.fill()
        self.unchanged('restart', 'no launched terminal')
        self.cli('start', 'demo-1')
        self.log.write_text('')
        row = dict(address='t9', name='demo-build', state='live', cwd=str(self.tree))
        self.env.update(LIVE='idle', TERMINALS=json.dumps([row]))
        self.unchanged('restart', 'still live')
        del self.env['LIVE'], self.env['TERMINALS']
        report = self.docs/'report.md'
        report.touch()
        self.unchanged('restart', 'existing report')
        report.unlink()
        (self.tree/'work').touch()
        self.unchanged('restart', 'dirty worktree')
        (self.tree/'work').unlink()
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'work', '--allow-empty', cwd=self.tree)
        self.unchanged('restart', 'base')
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_restart_finished_stale_claim(self):
        self.failed_start()
        self.env.update(TERMINALS='[{"address":"t9","state":"finished","name":"demo-build"}]',
                        READY=json.dumps([CLAIM]), CAPACITY='{"running":0,"next":[],"remaining":1,"status":"available"}')
        self.assertEqual(self.cli('restart', 'demo-1'), 't10')
        self.assertNotIn('Restart model:', self.loop.read_text())

    def test_unqualified_pi_model_refused_at_prepare_round_and_restart(self):
        error = self.prepare('--model', 'gpt-6.3-astra', code=2)
        self.assertIn('provider/model', error)
        self.assertFalse(self.tree.exists() or self.loop.exists())
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

        self.prepare('--model', 'first/model')
        self.fill()
        self.cli('start', 'demo-1')
        (self.docs/'report.md').write_text('first report')
        self.env.update(BRIEF_SUFFIX='-r2', REPORT_SUFFIX='-r2',
                        READY=json.dumps([CLAIM]),
                        CAPACITY='{"running":0,"next":[],"remaining":1,"status":"available"}')
        before = self.loop.read_text()
        self.log.write_text('')
        error = self.cli('round', 'demo-1', '--model', 'gpt-6.3-astra', code=2)
        self.assertIn('provider/model', error)
        self.assertEqual(self.loop.read_text(), before)
        self.assertFalse((self.docs/'brief-r2.md').exists())
        self.assertFalse(any(c[:2] in (['hc', 'run'], ['hc', 'send']) for c in self.calls))

        # Inherited unqualified Model in loop.md is also refused at round and restart.
        legacy = before.replace('- Model: first/model\n', '- Model: gpt-6.3-astra\n')
        self.loop.write_text(legacy)
        error = self.cli('round', 'demo-1', code=2)
        self.assertIn('provider/model', error)
        self.assertFalse((self.docs/'brief-r2.md').exists())

        (self.docs/'report.md').unlink()
        del self.env['REPORT_SUFFIX']
        self.loop.write_text(before)
        error = self.cli('restart', 'demo-1', '--model', 'gpt-6.3-astra', code=2)
        self.assertIn('provider/model', error)
        self.assertEqual(self.loop.read_text(), before)
        self.assertFalse(any(c[:2] in (['hc', 'run'], ['hc', 'send']) for c in self.calls))

        self.loop.write_text(legacy)
        error = self.cli('restart', 'demo-1', code=2)
        self.assertIn('provider/model', error)
        self.assertFalse(any(c[:2] in (['hc', 'run'], ['hc', 'send']) for c in self.calls))

    def test_round_with_model_replaces_loop_model_and_launches_with_it(self):
        self.prepare('--model', 'first/model')
        self.fill()
        self.cli('start', 'demo-1')
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'round 1 work', '--allow-empty', cwd=self.tree)
        (self.docs/'report.md').write_text('first report')
        self.env.update(ADDRESS='t10', BRIEF_SUFFIX='-r2', REPORT_SUFFIX='-r2',
                        READY=json.dumps([CLAIM]),
                        CAPACITY='{"running":0,"next":[],"remaining":1,"status":"available"}')
        findings = self.root/'findings.md'
        findings.write_text('## This round\nSwitch model for round 2.')
        before = self.loop.read_text()
        self.log.write_text('')

        self.env['MODELS'] = 'first model'
        error = self.cli('round', 'demo-1', '--from', findings, '--model', 'missing/model', code=2)
        self.assertIn('missing', error)
        self.assertEqual(self.loop.read_text(), before)
        self.assertFalse((self.docs/'brief-r2.md').exists())
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        del self.env['MODELS']

        self.assertEqual(self.cli('round', 'demo-1', '--from', findings, '--model', 'agy/gemini-4-neon').splitlines()[-1], 't10')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[-2:], ['--model', 'agy/gemini-4-neon'])
        text = self.loop.read_text()
        self.assertEqual(re.findall(r'^- Model: .+$', text, re.M), ['- Model: agy/gemini-4-neon'])
        self.assertIn('- Round model: agy/gemini-4-neon\n', text)
        self.assertIn(['hc', 'send', 't10', f'Read {self.docs/"brief-r2.md"} and do what it says.'], self.calls)

    def test_restart_failed_round_retries_against_round_head_and_keeps_guards(self):
        self.prepare('--model', 'first/model')
        self.fill()
        self.cli('start', 'demo-1')
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'round 1 work', '--allow-empty', cwd=self.tree)
        round_head = self.git('rev-parse', 'HEAD', cwd=self.tree)
        (self.docs/'report.md').write_text('first report')
        self.env.update(ADDRESS='t10', BRIEF_SUFFIX='-r2', REPORT_SUFFIX='-r2',
                        READY=json.dumps([CLAIM]),
                        CAPACITY='{"running":0,"next":[],"remaining":1,"status":"available"}',
                        GET='{"state":"finished","turn":0,"status":{"state":"done"}}')
        findings = self.root/'findings.md'
        findings.write_text('## This round\nFix review findings.')
        self.cli('round', 'demo-1', '--from', findings, code=1)
        self.assertIn(f'- Round HEAD: {round_head}\n', self.loop.read_text())
        self.assertIn('- Terminal: t10\n', self.loop.read_text())
        del self.env['GET']
        self.env['ADDRESS'] = 't11'
        self.log.write_text('')

        # Guard: live terminal refused, nothing sent.
        row = dict(address='t10', name='demo-build', state='live', cwd=str(self.tree))
        self.env.update(LIVE='idle', TERMINALS=json.dumps([row]))
        self.unchanged('restart', 'still live')
        del self.env['LIVE'], self.env['TERMINALS']

        # Guard: existing round report refused, nothing sent.
        round_report = self.docs/'report-r2.md'
        round_report.touch()
        self.unchanged('restart', 'existing report')
        round_report.unlink()

        # Guard: dirty worktree refused, nothing sent.
        (self.tree/'work').touch()
        self.unchanged('restart', 'dirty worktree')
        (self.tree/'work').unlink()

        # Guard: commit past Round HEAD refused, nothing sent.
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'extra work', '--allow-empty', cwd=self.tree)
        self.unchanged('restart', 'round head')
        self.git('reset', '--hard', round_head, cwd=self.tree)
        self.assertFalse(any(c[:2] in (['hc', 'run'], ['hc', 'send']) for c in self.calls))

        # Allowed: terminal finished, no round report, clean worktree at Round HEAD.
        self.env['TERMINALS'] = '[{"address":"t10","state":"finished","name":"demo-build"}]'
        self.assertEqual(self.cli('restart', 'demo-1', '--model', 'agy/gemini-4-neon'), 't11')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[-2:], ['--model', 'agy/gemini-4-neon'])
        self.assertIn(['hc', 'send', 't11', f'Read {self.docs/"brief-r2.md"} and do what it says.'], self.calls)
        text = self.loop.read_text()
        self.assertRegex(text, r'- Restart: \S+ previous terminal t10, reason startup failed')
        self.assertIn('- Restart model: agy/gemini-4-neon\n', text)
        self.assertIn('- Restart terminal: t11\n', text)

    def test_codex_round_and_restart_unchanged(self):
        self.env['COORDINATOR_HARNESS'] = 'codex'
        self.prepare('--model', 'gpt-6.3-astra')
        self.fill()
        self.cli('start', 'demo-1')
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'codex round 1', '--allow-empty', cwd=self.tree)
        (self.docs/'report.md').write_text('first report')
        self.env.update(ADDRESS='t10', BRIEF_SUFFIX='-r2', REPORT_SUFFIX='-r2',
                        READY=json.dumps([CLAIM]),
                        CAPACITY='{"running":0,"next":[],"remaining":1,"status":"available"}',
                        GET='{"state":"finished","turn":0,"status":{"state":"done"}}')
        findings = self.root/'findings.md'
        findings.write_text('## This round\nCodex fix round.')
        self.cli('round', 'demo-1', '--from', findings, '--model', 'gpt-6.3-astra', code=1)
        del self.env['GET']
        self.env['ADDRESS'] = 't11'
        self.log.write_text('')

        self.assertEqual(self.cli('restart', 'demo-1', '--model', 'gpt-6.3-astra'), 't11')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(Path(run[-6]).name, 'codex-docket')
        self.assertEqual(run[-5:-1], ['--model', 'gpt-6.3-astra', '--add-dir', str(self.repo)])
        self.assertEqual(run[-1], f'Read {self.docs/"brief-r2.md"} and do what it says.')
        self.assertFalse(any(c[:2] in (['hc', 'read'], ['hc', 'keys'], ['hc', 'send']) for c in self.calls))

    def test_idle_does_not_confirm(self):
        self.prepare()
        self.fill()
        self.env['GET'] = '{"state":"live","turn":0,"status":{"state":"idle"}}'
        self.cli('start', 'demo-1', code=1)
        self.assertTrue(any(c[:3] == ['hc', 'wait', 't9'] for c in self.calls))
        self.assertIn('idle', self.loop.read_text())

    def test_turn_confirms_without_status(self):
        self.prepare('--model', 'openai-codex/gpt-6.3-astra')
        self.fill()
        self.env['GETS'] = json.dumps([
            {'state': 'live', 'turn': 0, 'status': {'state': 'idle'}},
            {'state': 'live', 'turn': 1, 'status': None},
        ])
        self.cli('start', 'demo-1')
        self.assertIn('turn=1', self.loop.read_text())

    def test_failed_claim_preserves_launch_and_sibling_hold(self):
        self.prepare('--also', 'demo-2')
        self.fill()
        self.env.update(FAIL_CLAIM='demo-1', READY=json.dumps([
            dict(id='demo-1', pickup='unclaimed'), dict(id='demo-2', pickup='unclaimed')]))
        error = self.cli('start', 'demo-1', code=1)
        self.assertIn('claim demo-1 by hand', error)
        self.assertIn('do not relaunch', error)
        self.assertIn('Terminal: t9', self.loop.read_text())
        self.assertIn('claim demo-1 by hand', self.loop.read_text())
        self.assertIn('Held: demo-2', self.loop.read_text())
        self.assertIn(['docket', 'update', 'demo-2', '--status', 'in_progress'], self.calls)
        self.assertIn('already attempted', self.cli('start', 'demo-1', code=2))
        self.assertEqual(sum(c[:2] == ['hc', 'run'] for c in self.calls), 1)

    def test_failed_hold_is_not_a_launch_refusal(self):
        self.prepare('--also', 'demo-2')
        self.fill()
        self.env['HOLD_ERROR'] = '2'
        self.assertIn('demo-2', self.cli('start', 'demo-1', code=1))
        self.assertIn('Terminal: t9', self.loop.read_text())

    def test_missing_address_is_not_confirmation(self):
        self.prepare()
        self.fill()
        self.env['ADDRESS'] = ''
        self.cli('start', 'demo-1', code=1)
        self.assertFalse(any(c[:2] == ['hc', 'get'] and c[2] != 't75' for c in self.calls))

    def test_uncached_remote_default(self):
        self.git('remote', 'add', 'origin', 'https://github.com/example/example.git')
        self.assertIn('default', self.prepare(branch='trunk', code=2))
        self.assertFalse(self.tree.exists())

    def test_malformed_capacity(self):
        self.prepare()
        self.fill()
        self.env['CAPACITY'] = '{"running":"unknown","next":["demo-1"]}'
        self.refuse_start()

    def test_also_cannot_expand_to_extra_tickets(self):
        self.assertIn('invalid ticket', self.prepare('--also', 'demo-2 demo-3', code=2))
        self.assertFalse(self.tree.exists())

    def test_no_loop_field_injection(self):
        self.prepare('--model', 'provider/model\n- Tickets: demo-1 demo-9', code=2)
        self.assertFalse(self.tree.exists())

    def test_explicit_new_path(self):
        target = self.root / 'another folder'
        self.prepare('--worktree', target)
        self.assertEqual(self.git('branch', '--show-current', cwd=target), 'feat/demo-1-launch')
        self.assertIn(str(target), self.loop.read_text())

    def test_shared_loop_cannot_append_to_another_file(self):
        self.prepare()
        self.fill()
        original = self.loop.read_bytes()
        os.link(self.loop, self.repo / 'unrelated')
        self.refuse_start()
        self.assertEqual((self.repo / 'unrelated').read_bytes(), original)

    def test_work_branch(self):
        remote = self.root/'origin.git'
        self.git('init', '-q', '--bare', '-b', 'main', remote)
        self.git('remote', 'add', 'origin', remote)
        self.git('push', '-q', 'origin', 'main')
        self.git('switch', '-qc', 'work')
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'integration', '--allow-empty')
        self.git('push', '-q', 'origin', 'work')
        self.git('switch', '-q', 'main')
        self.env['BRANCHES'] = '{"work_branch":"work","default_branch":"main"}'
        self.assertIn('work branch', self.prepare(branch='work', code=2))
        self.assertIn('default', self.prepare(branch='main', code=2))
        self.prepare()
        target = self.git('rev-parse', 'origin/work')
        self.assertEqual(self.git('rev-parse', 'HEAD', cwd=self.tree), target)
        self.assertIn(f'- Base SHA: {target}', self.loop.read_text())

    def test_work_branch_refuses_unrecognized_branch_names(self):
        remote = self.root / 'origin.git'
        self.git('init', '-q', '--bare', '-b', 'main', remote)
        self.git('remote', 'add', 'origin', remote)
        self.git('push', '-q', 'origin', 'main')
        self.git('switch', '-qc', 'work')
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'integration', '--allow-empty')
        self.git('push', '-q', 'origin', 'work')
        self.git('switch', '-q', 'main')
        self.env['BRANCHES'] = '{"work_branch":"work","default_branch":"main"}'

        # prepare refuses with nothing created.
        for bad in ('my-change', 'feat/demo-1', 'feat/other-1-change'):
            with self.subTest(cmd='prepare', branch=bad):
                out = self.prepare(branch=bad, code=2)
                self.assertIn('<kind>/<ticket-id>-<slug>', out)
                self.assertIn('fix/demo-1-my-change', out)
                self.assertFalse(self.tree.exists())
                self.assertFalse(self.loop.exists())
                self.assertFalse(self.brief.exists())
                self.assertEqual(self.git('branch', '--list', bad), '')

        # --self refuses with nothing created.
        out = self.prepare('--self', '--design', 'none', branch='my-change', code=2)
        self.assertIn('<kind>/<ticket-id>-<slug>', out)
        self.assertIn('fix/demo-1-my-change', out)
        self.assertFalse(self.tree.exists())
        self.assertFalse(self.loop.exists())

        # go refuses with nothing created.
        fills = self.root / 'fills.md'
        fills.write_text('## Goal\nx\n')
        out = self.cli('go', 'demo-1', '--name', 'demo-build', '--branch', 'my-change',
                       '--model', 'p/m', '--from', fills, code=2)
        self.assertIn('<kind>/<ticket-id>-<slug>', out)
        self.assertIn('fix/demo-1-my-change', out)
        self.assertFalse(self.tree.exists())
        self.assertFalse(self.loop.exists())
        self.assertFalse(self.brief.exists())
        self.assertEqual(self.git('branch', '--list', 'my-change'), '')

    def test_linked_repo_refuses_unrecognized_branch_even_on_default(self):
        code_repo = self.root / 'code'
        code_repo.mkdir()
        self.env['BRANCHES'] = json.dumps({
            'work_branch': 'main',
            'default_branch': 'main',
            'code_repo': str(code_repo),
        })
        out = self.prepare(branch='my-change', code=2)
        self.assertIn('<kind>/<ticket-id>-<slug>', out)
        self.assertIn('fix/demo-1-my-change', out)
        self.assertFalse(self.tree.exists())
        self.assertFalse(self.loop.exists())

    def test_default_branch_unlinked_allows_arbitrary_branch(self):
        self.env['BRANCHES'] = '{"work_branch":"main","default_branch":"main"}'
        self.prepare(branch='my-change')
        self.assertEqual(self.git('branch', '--show-current', cwd=self.tree), 'my-change')

    def test_default_branch(self):
        self.assertIn('default', self.prepare(branch='main', code=2))

    def test_other_repo_work_branch(self):
        other = self.root/'other'
        self.git('clone', '-q', self.repo, other)
        self.git('worktree', 'add', '-qb', 'integration', self.tree, cwd=other)
        self.env['BRANCHES'] = '{"work_branch":"main","default_branch":"main"}'
        self.env['OTHER'] = str(other)
        self.assertIn('work branch', self.prepare('--worktree', self.tree, branch='integration', code=2))

    def test_other_repo_default(self):
        self.git('symbolic-ref', 'refs/remotes/origin/HEAD', 'refs/remotes/origin/trunk')
        self.git('worktree', 'add', '-qb', 'trunk', self.tree)
        self.assertIn('default', self.prepare('--worktree', self.tree, branch='trunk', code=2))

    def test_detached(self):
        self.git('worktree', 'add', '-q', '--detach', self.tree)
        self.assertIn('detached', self.prepare('--worktree', self.tree, code=2))

    def test_wrong_branch(self):
        self.git('worktree', 'add', '-qb', 'other', self.tree)
        self.assertIn('branch', self.prepare('--worktree', self.tree, code=2))

    def test_name_in_use(self):
        self.env['NAME'] = 'demo-build'
        self.assertIn('name', self.prepare(code=2))
        self.assertFalse(self.tree.exists())

    def test_live_label(self):
        self.env['LABEL'] = 'ticket=demo-1'
        self.assertIn('demo-1', self.prepare(code=2))
        self.assertFalse(self.tree.exists())

    def test_existing_brief(self):
        self.docs.mkdir(parents=True)
        self.brief.write_text('keep')
        self.prepare(code=2)
        self.assertFalse(self.loop.exists())
        self.assertFalse(self.tree.exists())
        self.assertEqual(self.brief.read_text(), 'keep')

    def test_not_main_checkout(self):
        self.git('worktree', 'add', '-qb', 'other', self.tree)
        self.assertIn('main checkout', self.prepare(cwd=self.tree, code=2))

    def test_prepare(self):
        self.assertEqual(self.prepare('--model', 'openai-codex/gpt-6.3-astra'), str(self.brief))
        self.assertEqual(self.git('branch', '--show-current', cwd=self.tree), 'feat/demo-1-launch')
        text = self.brief.read_text()
        self.assertIn('## Design\n<<FILL: Design>>\n\n## Done when', text)
        self.assertIn('beyond the Design section, stop', text)
        for item in ('hc send t75', 'hc kill', 'guard refuses', 'docket hold', '<<FILL: Goal>>',
                     str(self.repo), str(self.tree), str(self.docs / 'report.md'), self.git('rev-parse', 'HEAD')):
            self.assertIn(item, text)
        for item in ('openai-codex/gpt-6.3-astra', 'demo-build', 'feat/demo-1-launch', str(self.brief),
                     'Fix rounds: 0', self.git('rev-parse', 'HEAD')):
            self.assertIn(item, self.loop.read_text())


sys.path.insert(0, str(SCRIPT.parent))
import launch as launch_mod


class PiStartupUnitTest(unittest.TestCase):
    def test_parse_pi_status_pinned(self):
        screen = (
            '~/dev/skills-sk-c8i (fix/sk-c8i-pin-pi-model)\n'
            '↑0 ↓0 0.0%/200k                 (agy) gemini-4-neon • medium\n'
            '● Bifrost · pinned\n'
        )
        self.assertEqual(launch_mod.parse_pi_status(screen), ('agy', 'gemini-4-neon', 'pinned'))

    def test_parse_pi_status_bifrost_on_and_classifier_off(self):
        screen = (
            '↑0 ↓0 0.0%/200k           (anthropic) claude-opus-5-5 • high\n'
            '● Bifrost · on\n'
        )
        self.assertEqual(launch_mod.parse_pi_status(screen), ('anthropic', 'claude-opus-5-5', 'on'))

        screen2 = (
            '(anthropic) claude-opus-5-5 • high\n'
            '● Bifrost · on · classifier off\n'
        )
        self.assertEqual(launch_mod.parse_pi_status(screen2), ('anthropic', 'claude-opus-5-5', 'on'))

    def test_parse_pi_status_without_bifrost_or_status(self):
        screen = '↑0 ↓0 0.0%/200k (anthropic) claude-opus-5-5 • high\n'
        self.assertEqual(launch_mod.parse_pi_status(screen), ('anthropic', 'claude-opus-5-5', None))

        trust_screen = (
            'Trust project folder?\n'
            '  1. Trust\n'
            '  5. Do not trust (this session only)\n'
        )
        self.assertEqual(launch_mod.parse_pi_status(trust_screen), (None, None, None))

    def test_parse_pi_status_uses_bottom_footer_and_handles_no_thinking_level(self):
        screen = (
            'earlier log: (openai-codex) gpt-6.3-astra • low\n'
            '● Bifrost · on\n'
            'some output\n'
            '(provider) test\n'
            'Bifrost · pinned\n'
        )
        self.assertEqual(launch_mod.parse_pi_status(screen), ('provider', 'test', 'pinned'))

    def test_status_matches_qualified_and_unqualified(self):
        parsed = launch_mod.PiStatus('anthropic', 'claude-opus-5-5', 'pinned')
        self.assertTrue(launch_mod.status_matches(parsed, 'anthropic/claude-opus-5-5'))
        self.assertFalse(launch_mod.status_matches(parsed, 'openai-codex/claude-opus-5-5'))
        self.assertFalse(launch_mod.status_matches(parsed, 'anthropic/claude-sonnet-4'))
        self.assertTrue(launch_mod.status_matches(parsed, 'claude-opus-5-5'))
        self.assertFalse(launch_mod.status_matches(launch_mod.PiStatus(None, None, None), 'claude-opus-5-5'))

    def test_trust_prompt_detection_and_command(self):
        self.assertTrue(launch_mod.has_trust_prompt('Trust project folder?\n5. Do not trust (this session only)\n'))
        self.assertFalse(launch_mod.has_trust_prompt('(agy) gemini-4-neon • medium\n● Bifrost · pinned\n'))
        self.assertEqual(
            launch_mod.trust_prompt_command('t9'),
            ['hc', 'keys', 't9', 'down', 'down', 'down', 'down', 'enter'],
        )

    def test_model_switch_commands_use_hc_keys_with_two_enters(self):
        cmds = launch_mod.model_switch_commands('t9', 'anthropic/claude-opus-5-5')
        self.assertEqual(
            cmds,
            [
                ['hc', 'keys', 't9', '/', 'm', 'o', 'd', 'e', 'l', 'space',
                 *'anthropic/claude-opus-5-5'],
                ['hc', 'keys', 't9', 'enter'],
                ['hc', 'keys', 't9', 'enter'],
            ],
        )

    def test_bifrost_pin_commands_type_slash_command_then_enter(self):
        self.assertEqual(
            launch_mod.bifrost_pin_commands('t9'),
            [
                ['hc', 'keys', 't9', '/', 'b', 'i', 'f', 'r', 'o', 's', 't', 'space', 'p', 'i', 'n'],
                ['hc', 'keys', 't9', 'enter'],
            ],
        )

    def test_classify_startup_splits_right_model_unpinned_from_wrong_model(self):
        right_on = '(anthropic) claude-opus-5-5 • high\n● Bifrost · on\n'
        right_pinned = '(anthropic) claude-opus-5-5 • high\n● Bifrost · pinned\n'
        wrong_on = '(openai-codex) gpt-6.3-astra • medium\n● Bifrost · on\n'
        no_bifrost = '(anthropic) claude-opus-5-5 • high\n'
        model = 'anthropic/claude-opus-5-5'
        cases = [
            (right_on, 'pin-current'),
            (right_pinned, 'pinned'),
            (wrong_on, 'needs-pin'),
            # No Bifrost status line: the command may not exist, so type nothing.
            (no_bifrost, 'waiting'),
        ]
        for screen, expected in cases:
            with self.subTest(screen=screen):
                event, _ = launch_mod.classify_startup(
                    'booting', 'live', 'idle', 0, 0, False, screen=screen, expected_model=model,
                )
                self.assertEqual(event, expected)

    def test_pin_steps_in_startup_table(self):
        cases = [
            ('booting', 'pin-current', ('pinning', 'pin-command')),
            ('trust-answered', 'pin-current', ('pinning', 'pin-command')),
            ('switching', 'pin-current', ('pinning', 'pin-command')),
            ('pinning', 'pinned', ('pending', 'send-prompt')),
            ('pinning', 'pin-current', ('pinning', 'wait')),
            ('pinning', 'needs-pin', ('pinning', 'wait')),
            ('pinning', 'trust-prompt', ('pinning', 'wait')),
            ('pinning', 'waiting', ('pinning', 'wait')),
            ('pinning', 'not-live', ('unconfirmed', 'diagnose')),
            ('pinning', 'deadline', ('unconfirmed', 'diagnose')),
            ('pinning', 'active', ('invalid', 'refuse')),
        ]
        for phase, event, expected in cases:
            with self.subTest(phase=phase, event=event):
                self.assertEqual(launch_mod.startup_step(phase, event), expected)

    def test_startup_table_transitions_and_refusals(self):
        cases = [
            ('booting', 'trust-prompt', ('trust-answered', 'refuse-trust')),
            ('booting', 'pinned', ('pending', 'send-prompt')),
            ('booting', 'needs-pin', ('switching', 'switch-model')),
            ('booting', 'waiting', ('booting', 'wait')),
            ('booting', 'not-live', ('unconfirmed', 'diagnose')),
            ('booting', 'deadline', ('unconfirmed', 'diagnose')),
            ('trust-answered', 'trust-prompt', ('trust-answered', 'wait')),
            ('trust-answered', 'pinned', ('pending', 'send-prompt')),
            ('trust-answered', 'needs-pin', ('switching', 'switch-model')),
            ('trust-answered', 'waiting', ('trust-answered', 'wait')),
            ('trust-answered', 'not-live', ('unconfirmed', 'diagnose')),
            ('trust-answered', 'deadline', ('unconfirmed', 'diagnose')),
            ('switching', 'pinned', ('pending', 'send-prompt')),
            ('switching', 'needs-pin', ('switching', 'wait')),
            ('switching', 'waiting', ('switching', 'wait')),
            ('switching', 'trust-prompt', ('switching', 'wait')),
            ('switching', 'not-live', ('unconfirmed', 'diagnose')),
            ('switching', 'deadline', ('unconfirmed', 'diagnose')),
            ('pending', 'active', ('confirmed', 'hold')),
            ('pending', 'idle', ('pending', 'wait')),
            ('pending', 'not-live', ('unconfirmed', 'diagnose')),
            ('pending', 'deadline', ('unconfirmed', 'diagnose')),
        ]
        for phase, event, expected in cases:
            with self.subTest(phase=phase, event=event):
                self.assertEqual(launch_mod.startup_step(phase, event), expected)
        # Every non-terminal state has a path to both settled states.
        non_terminal = {state for state, _ in launch_mod.STARTUP}
        for start_state in non_terminal:
            seen, stack = {start_state}, [start_state]
            while stack:
                cur = stack.pop()
                for (src, _), (dst, _) in launch_mod.STARTUP.items():
                    if src == cur and dst not in seen:
                        seen.add(dst)
                        stack.append(dst)
            self.assertIn('confirmed', seen)
            self.assertIn('unconfirmed', seen)
        for phase, event in [('booting', 'active'), ('pending', 'pinned'),
                             ('confirmed', 'active'), ('unconfirmed', 'pinned'),
                             ('booting', 'unknown')]:
            with self.subTest(refused=(phase, event)):
                self.assertEqual(launch_mod.startup_step(phase, event), ('invalid', 'refuse'))

    def test_startup_table_random_sequences_preserve_invariants(self):
        import random
        rng = random.Random(42)
        all_events = ('trust-prompt', 'pinned', 'pin-current', 'needs-pin', 'waiting',
                      'active', 'idle', 'not-live', 'deadline')
        for _ in range(100):
            phase = 'booting'
            effects = []
            for _ in range(25):
                event = rng.choice(all_events)
                nxt, effect = launch_mod.startup_step(phase, event)
                if effect == 'refuse':
                    self.assertEqual(nxt, 'invalid')
                    continue
                effects.append((phase, event, nxt, effect))
                if effect == 'send-prompt':
                    self.assertEqual(event, 'pinned')
                phase = nxt
                if phase in ('confirmed', 'unconfirmed'):
                    break
            self.assertLessEqual(sum(e == 'refuse-trust' for _, _, _, e in effects), 1)
            self.assertLessEqual(sum(e == 'switch-model' for _, _, _, e in effects), 1)
            self.assertLessEqual(sum(e == 'send-prompt' for _, _, _, e in effects), 1)
            self.assertLessEqual(sum(e == 'pin-command' for _, _, _, e in effects), 1)
            if phase in ('confirmed', 'unconfirmed'):
                for event in all_events:
                    self.assertEqual(launch_mod.startup_step(phase, event), ('invalid', 'refuse'))

    def run_confirm(self, gets, screens, *, pi_model, prompt='Read brief.md and do what it says.',
                    ticks=None):
        import io
        from unittest import mock
        calls = []
        get_iter = iter(gets)
        screen_iter = iter(screens)
        last_get = gets[-1]
        last_screen = screens[-1] if screens else ''
        clock = iter(ticks or [0.1 * i for i in range(200)])

        def fake_output(*args, **kwargs):
            calls.append(list(args))
            if args[:2] == ('hc', 'get'):
                nonlocal last_get
                last_get = next(get_iter, last_get)
                return json.dumps(last_get)
            if args[:2] == ('hc', 'read'):
                nonlocal last_screen
                last_screen = next(screen_iter, last_screen)
                return last_screen
            if args[:2] in (('hc', 'keys'), ('hc', 'send'), ('hc', 'wait')):
                return ''
            raise AssertionError(f'unexpected command: {args}')

        record = io.StringIO()
        with mock.patch.object(launch_mod, 'output', side_effect=fake_output), \
                mock.patch.object(launch_mod.time, 'sleep', return_value=None), \
                mock.patch.object(launch_mod.time, 'monotonic', side_effect=lambda: next(clock)):
            error = None
            try:
                launch_mod.confirm('t9', record, deadline=10.0, pi_model=pi_model, prompt=prompt)
            except ValueError as exc:
                error = str(exc)
        return calls, record.getvalue(), error

    def test_confirm_pinned_start_sends_prompt_and_confirms(self):
        idle = {'state': 'live', 'status': {'state': 'idle'}, 'turn': 0}
        working = {'state': 'live', 'status': {'state': 'working'}, 'turn': 0}
        pinned = '↑0 ↓0 0.0%/200k (agy) gemini-4-neon • medium\n● Bifrost · pinned\n'
        calls, log, error = self.run_confirm([idle, working], [pinned], pi_model='agy/gemini-4-neon')
        self.assertIsNone(error)
        self.assertFalse(any(c[:2] == ['hc', 'keys'] for c in calls))
        self.assertIn(['hc', 'send', 't9', 'Read brief.md and do what it says.'], calls)
        self.assertIn('model=agy/gemini-4-neon pin=pinned', log)

    def test_confirm_right_model_bifrost_on_pins_then_sends_prompt(self):
        idle = {'state': 'live', 'status': {'state': 'idle'}, 'turn': 0}
        working = {'state': 'live', 'status': {'state': 'working'}, 'turn': 0}
        on_screen = '↑0 ↓0 0.0%/200k (anthropic) claude-opus-5-5 • high\n● Bifrost · on\n'
        pinned_screen = '↑0 ↓0 0.0%/200k (anthropic) claude-opus-5-5 • high\n● Bifrost · pinned\n'
        calls, log, error = self.run_confirm(
            [idle, idle, working], [on_screen, pinned_screen],
            pi_model='anthropic/claude-opus-5-5',
        )
        self.assertIsNone(error)
        self.assertEqual(
            [c for c in calls if c[:2] == ['hc', 'keys']],
            launch_mod.bifrost_pin_commands('t9'),
        )
        last_key_idx = max(i for i, c in enumerate(calls) if c[:2] == ['hc', 'keys'])
        send_idx = calls.index(['hc', 'send', 't9', 'Read brief.md and do what it says.'])
        self.assertLess(last_key_idx, send_idx)
        self.assertIn('pin=on', log)
        self.assertIn('pin=pinned', log)

    def test_confirm_pin_never_shows_leaves_unconfirmed_and_sends_nothing(self):
        idle = {'state': 'live', 'status': {'state': 'idle'}, 'turn': 0}
        on_screen = '↑0 ↓0 0.0%/200k (anthropic) claude-opus-5-5 • high\n● Bifrost · on\n'
        calls, log, error = self.run_confirm(
            [idle], [on_screen], pi_model='anthropic/claude-opus-5-5',
        )
        self.assertIn('startup unconfirmed', error)
        self.assertIn('model=anthropic/claude-opus-5-5 pin=on', error)
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in calls))
        self.assertEqual(
            [c for c in calls if c[:2] == ['hc', 'keys']],
            launch_mod.bifrost_pin_commands('t9'),
        )

    def test_confirm_wrong_model_switched_then_pinned_then_sends_prompt(self):
        idle = {'state': 'live', 'status': {'state': 'idle'}, 'turn': 0}
        working = {'state': 'live', 'status': {'state': 'working'}, 'turn': 0}
        wrong_on = '↑0 ↓0 0.0%/200k (openai-codex) gpt-6.3-astra • medium\n● Bifrost · on\n'
        right_on = '↑0 ↓0 0.0%/200k (anthropic) claude-opus-5-5 • high\n● Bifrost · on\n'
        right_pinned = '↑0 ↓0 0.0%/200k (anthropic) claude-opus-5-5 • high\n● Bifrost · pinned\n'
        calls, log, error = self.run_confirm(
            [idle, idle, idle, working], [wrong_on, right_on, right_pinned],
            pi_model='anthropic/claude-opus-5-5',
        )
        self.assertIsNone(error)
        self.assertEqual(
            [c for c in calls if c[:2] == ['hc', 'keys']],
            launch_mod.model_switch_commands('t9', 'anthropic/claude-opus-5-5')
            + launch_mod.bifrost_pin_commands('t9'),
        )
        last_key_idx = max(i for i, c in enumerate(calls) if c[:2] == ['hc', 'keys'])
        self.assertLess(last_key_idx, calls.index(['hc', 'send', 't9', 'Read brief.md and do what it says.']))

    def test_confirm_wrong_model_stays_wrong_leaves_unconfirmed_and_sends_nothing(self):
        idle = {'state': 'live', 'status': {'state': 'idle'}, 'turn': 0}
        wrong = '↑0 ↓0 0.0%/200k (openai-codex) gpt-6.3-astra • medium\n● Bifrost · on\n'
        calls, log, error = self.run_confirm(
            [idle], [wrong], pi_model='anthropic/claude-opus-5-5',
        )
        self.assertIsNotNone(error)
        self.assertIn('startup unconfirmed', error)
        self.assertIn('model=openai-codex/gpt-6.3-astra pin=on', error)
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in calls))
        # Model switch is attempted at most once, never looped.
        self.assertEqual(
            [c for c in calls if c[:2] == ['hc', 'keys']],
            launch_mod.model_switch_commands('t9', 'anthropic/claude-opus-5-5'),
        )

    def test_confirm_trust_prompt_refused_session_only_then_confirms(self):
        idle = {'state': 'live', 'status': {'state': 'idle'}, 'turn': 0}
        working = {'state': 'live', 'status': {'state': 'working'}, 'turn': 0}
        trust = 'Trust project folder?\n1. Trust\n5. Do not trust (this session only)\n'
        pinned = '(agy) gemini-4-neon • medium\n● Bifrost · pinned\n'
        calls, log, error = self.run_confirm(
            [idle, idle, working], [trust, pinned], pi_model='agy/gemini-4-neon',
        )
        self.assertIsNone(error)
        self.assertEqual(
            [c for c in calls if c[:2] == ['hc', 'keys']],
            [['hc', 'keys', 't9', 'down', 'down', 'down', 'down', 'enter']],
        )
        self.assertIn(['hc', 'send', 't9', 'Read brief.md and do what it says.'], calls)
        self.assertIn('trust-prompt', log)

    def test_confirm_no_bifrost_line_stays_unconfirmed_and_sends_nothing(self):
        idle = {'state': 'live', 'status': {'state': 'idle'}, 'turn': 0}
        no_bifrost = '(anthropic) claude-opus-5-5 • high\n'
        calls, log, error = self.run_confirm(
            [idle], [no_bifrost], pi_model='anthropic/claude-opus-5-5',
        )
        self.assertIsNotNone(error)
        self.assertIn('startup unconfirmed', error)
        self.assertIn('pin=none', error)
        self.assertFalse(any(c[:2] == ['hc', 'send'] for c in calls))
        self.assertFalse(any(c[:2] == ['hc', 'keys'] for c in calls))


class GrantExpiryTest(unittest.TestCase):
    def test_grant_lapses_at_its_expiry(self):
        import runpy
        require = runpy.run_path(str(SCRIPT), run_name='launch_under_test')['require_grant']
        capacity = dict(granted=[dict(ticket='demo-1', job='after_pick', expires='2026-01-01T12:00:00Z')])
        noon = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
        require(capacity, 'demo-1', ('after_pick',), now=noon - timedelta(seconds=1))
        with self.assertRaisesRegex(ValueError, 'lapsed'):
            require(capacity, 'demo-1', ('after_pick',), now=noon)


class RoundPickupTest(unittest.TestCase):
    # check_round_pickup is pure; load launch.py's namespace instead of running the CLI.
    def check(self, pickup, in_next, live, kind=None):
        import runpy
        namespace = runpy.run_path(str(SCRIPT), run_name='launch_under_test')
        stalled = {'accounted': {'kind': kind}} if kind else None
        namespace['check_round_pickup']('demo-1', {'pickup': pickup}, {'status': 'open'}, stalled, live, in_next)

    def test_granted_with_live_build_allowed(self):
        self.check('granted', in_next=False, live='t9', kind='turn_ended')
        self.check('granted', in_next=True, live='t9', kind=None)

    def test_waiting_in_next_with_live_build_allowed(self):
        self.check('waiting_for_slot', in_next=True, live='t9', kind='waiting_for_slot')

    def test_waiting_not_in_next_refused(self):
        with self.assertRaisesRegex(ValueError, 'cannot resume pickup waiting_for_slot'):
            self.check('waiting_for_slot', in_next=False, live='t9', kind='waiting_for_slot')

    def test_granted_neither_next_nor_live_refused(self):
        with self.assertRaisesRegex(ValueError, 'cannot resume pickup granted'):
            self.check('granted', in_next=False, live=None, kind=None)

    def test_map_refused_with_owner_planning_message(self):
        with self.assertRaisesRegex(ValueError, 'map.*planning'):
            self.check('map', in_next=False, live=None, kind=None)

    def test_consumer_contract_v1_pickups_through_round_check(self):
        contract = json.loads(Path(__file__).resolve().with_name('consumer_contract.json').read_text())
        self.assertEqual(contract['version'], 1)
        self.assertEqual(len(contract['pickup_values']), 13)
        fields = contract['launcher_fields']
        self.assertEqual(
            set(fields),
            {'ready --go', 'capacity', 'capacity.granted[]', 'slot ask'},
        )
        allowed_without_live = {'unclaimed'}
        for pickup in contract['pickup_values']:
            with self.subTest(pickup=pickup):
                if pickup in allowed_without_live:
                    self.check(pickup, in_next=False, live=None, kind=None)
                else:
                    pattern = 'map.*planning' if pickup == 'map' else 'cannot resume'
                    with self.assertRaisesRegex(ValueError, pattern):
                        self.check(pickup, in_next=False, live=None, kind=None)
