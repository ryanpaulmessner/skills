import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().with_name('launch.py')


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
                        LOG=str(self.log), HC_TERMINAL_ID='t75')
        self.git('init', '-q', '-b', 'main', self.repo, cwd=self.root)
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                 'commit', '-qm', 'base', '--allow-empty')
        for name in ('hc', 'docket', 'pi', 'gh'):
            stub = self.root / name
            stub.write_text(f'#!{sys.executable}\n' + '''
import json, os, sys
from pathlib import Path
name = Path(sys.argv[0]).name
args = sys.argv[1:]
with open(os.environ['LOG'], 'a') as log:
    print(json.dumps([name, *args]), file=log)
if name == 'docket' and args[:2] == ['doc', 'path']:
    kind, ticket = args[2:4]
    assert args[4:] == ([] if kind == 'loop' else ['--next'])
    print(Path.cwd() / 'builds' / ticket / (kind + '.md'))
elif name == 'hc' and args[0] == 'ls':
    rows = []
    if '--label' in args:
        if args[args.index('--label') + 1] == os.getenv('LABEL'):
            rows.append({'state':'live', 'name':'other'})
    elif os.getenv('NAME'):
        rows.append({'state':'finished', 'name':os.environ['NAME']})
    print(json.dumps({'terminals':rows}))
elif name == 'docket' and args == ['capacity', '--json']:
    print(os.getenv('CAPACITY', '{"running":0,"next":["demo-1"]}'))
elif name == 'docket' and args == ['ready', '--go', '--json']:
    print(os.getenv('READY', '[{"id":"demo-1","pickup":"unclaimed"}]'))
elif name == 'docket' and args[0] == 'hold':
    sys.exit(int(os.getenv('HOLD_ERROR','0')))
elif name == 'hc' and args[0] == 'run':
    print(json.dumps({'address':os.getenv('ADDRESS','t9')}))
elif name == 'gh' and args[:2] == ['repo','view']:
    print('trunk')
elif name == 'hc' and args == ['get','t9','--json']:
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

    def fill(self):
        self.brief.write_text(re.sub('<<FILL: .*?>>', 'done', self.brief.read_text()))

    def sections(self):
        return {name: f'  {name} \\1  \n### Detail\n- test  '
                for name in re.findall(r'<<FILL: (.*?)>>', self.brief.read_text())}

    def fill_from(self, sections, code=0):
        source = self.root / 'input.md'
        source.write_text('\n'.join(f'## {key}\n{value}' for key, value in sections.items()))
        return self.cli('fill', 'demo-1', '--from', source, code=code)

    def test_fill_then_start(self):
        self.prepare()
        sections = self.sections()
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
        self.prepare('--self')
        self.assertIn('coordinator', self.fill_from({}, code=2))
        self.assertFalse(self.brief.exists())

    def test_two_ticket_start(self):
        self.prepare('--also', 'demo-2', '--model', 'provider/test')
        self.assertIn('demo-2', self.brief.read_text())
        self.fill()
        self.assertIn('t9', self.cli('start', 'demo-1'))
        self.assertIn(['hc', 'run', '--bg', '--outlive-parent', '--json', '--name', 'demo-build',
                       '--cwd', str(self.tree), '--label', 'ticket=demo-1', '--label', 'herdr.space=demo-build',
                       '--', 'env', 'DEVSERVE_OWNER=demo-build', 'pi', '--model', 'provider/test',
                       f'Read {self.brief} and do what it says.'], self.calls)
        self.assertIn(['docket', 'hold', 'demo-2', '--reason', 'Built in the same build as demo-1',
                       '--waits-on', 'demo-1'], self.calls)
        self.assertIn('Terminal: t9', self.loop.read_text())
        self.assertIn('working', self.loop.read_text())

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

    def refuse_start(self):
        self.cli('start', 'demo-1', code=2)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_start_without_prepare_says_what_to_run(self):
        error = self.cli('start', 'demo-1', code=2)
        self.assertIn('no build prepared for demo-1', error)
        self.assertIn('launch.py prepare', error)
        self.assertNotIn('Errno', error)

    def test_self_cannot_start(self):
        self.assertEqual(self.prepare('--self'), str(self.tree))
        self.assertFalse(self.brief.exists())
        self.assertIn('- Author: coordinator\n', self.loop.read_text())
        self.assertNotIn('Terminal:', self.loop.read_text())
        self.assertIn('coordinator', self.cli('start', 'demo-1', code=2))
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_blank(self):
        self.prepare()
        self.refuse_start()

    def test_held_despite_capacity(self):
        self.prepare()
        self.fill()
        self.env['READY'] = '[{"id":"demo-1","pickup":"held"}]'
        self.assertIn('docket release', self.cli('start', 'demo-1', code=2))
        self.assertNotIn('Launch:', self.loop.read_text())
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_missing_pickup(self):
        self.prepare()
        self.fill()
        self.env['READY'] = '[{"id":"other","pickup":"unclaimed"}]'
        self.refuse_start()

    def test_unretired_self_change(self):
        self.prepare('--self')
        original = self.loop.read_bytes()
        self.cli('prepare', 'demo-1', '--name', 'second', '--branch', 'feat/second', code=2)
        self.assertEqual(self.loop.read_bytes(), original)
        self.assertFalse((self.root/'second').exists())

    def test_retirement_stopped_before_branch_removal(self):
        self.prepare('--self')
        original = self.loop.read_bytes()
        self.git('worktree', 'remove', self.tree)
        self.assertIn('inspect existing build', self.prepare('--self', branch='feat/second', code=2))
        self.assertEqual(self.loop.read_bytes(), original)
        self.assertFalse(self.tree.exists())

    def test_no_capacity(self):
        self.prepare()
        self.fill()
        self.env['CAPACITY'] = '{"running":1,"next":["demo-11"]}'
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
        self.cli('start', 'demo-1', code=2)
        self.assertEqual(sum(c[:2] == ['hc', 'run'] for c in self.calls), 1)

    def test_idle_does_not_confirm(self):
        self.prepare()
        self.fill()
        self.env['GET'] = '{"state":"live","turn":0,"status":{"state":"idle"}}'
        self.cli('start', 'demo-1', code=1)
        self.assertTrue(any(c[:3] == ['hc', 'wait', 't9'] for c in self.calls))
        self.assertIn('idle', self.loop.read_text())

    def test_turn_confirms_without_status(self):
        self.prepare()
        self.fill()
        self.env['GET'] = '{"state":"live","turn":1,"status":null}'
        self.cli('start', 'demo-1')
        self.assertIn('turn=1', self.loop.read_text())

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
        self.assertFalse(any(c[:2] == ['hc', 'get'] for c in self.calls))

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

    def test_default_branch(self):
        self.assertIn('default', self.prepare(branch='main', code=2))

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
        self.assertEqual(self.prepare(), str(self.brief))
        self.assertEqual(self.git('branch', '--show-current', cwd=self.tree), 'feat/demo-1-launch')
        text = self.brief.read_text()
        for item in ('hc send t75', 'hc kill', 'guard refuses', 'docket hold', '<<FILL: Goal>>',
                     str(self.repo), str(self.tree), str(self.docs / 'report.md'), self.git('rev-parse', 'HEAD')):
            self.assertIn(item, text)
        for item in ('openai-codex/gpt-6.3-astra', 'demo-build', 'feat/demo-1-launch', str(self.brief),
                     'Fix rounds: 0', self.git('rev-parse', 'HEAD')):
            self.assertIn(item, self.loop.read_text())
