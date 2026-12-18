import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().with_name('ask.py')
QUESTION = ('question', 'x-1', '--kind', 'confirm', '--title', 'Ready', '--ask', 'Ready?')
FAKE = '''
import json, os, sys
from pathlib import Path
root = Path(os.environ['HOME'])
args = sys.argv[1:]
questions = root/'questions'
if args == ['question', 'ls', '--json']:
    print(questions.read_text() if questions.exists() else '[]')
elif args == ['step', 'list', '--json']:
    print(os.getenv('STEPS', '[]'))
elif args == ['stalled', '--json']:
    print(os.getenv('STALLED', '{"tickets":[],"skipped":[]}'))
elif args == ['hold', '--list', '--json']:
    print(os.getenv('HOLDS', '{}'))
elif args[:2] == ['step', 'create']:
    (root/'writes').write_text(json.dumps(args))
    print('{"id":"x-s-1"}')
elif args[:2] == ['question', 'new']:
    with (root/'writes').open('a') as out:
        print(json.dumps(args), file=out)
    record = dict(ticket=args[args.index('--ticket')+1], status='open', id='x-q-1')
    if os.getenv('SLOW'):
        import time
        time.sleep(float(os.getenv('SLOW')))
    questions.write_text(json.dumps([record]))
    print(json.dumps(record))
    if os.getenv('UNCERTAIN'): sys.exit(1)
else:
    sys.exit(str(args))
'''


class AskTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.env = dict(os.environ, HOME=tmp.name, XDG_CONFIG_HOME=tmp.name, XDG_DATA_HOME=tmp.name,
                        PATH=tmp.name + os.pathsep + os.environ['PATH'])
        self.env.pop('DISPATCH_ASK_LOCK_TIMEOUT', None)
        subprocess.run(['git', 'init', '-q'], cwd=self.root, env=self.env, check=True)
        docket = self.root/'docket'
        docket.write_text(f'#!{sys.executable}\n' + FAKE)
        docket.chmod(0o755)
        self.writes = self.root/'writes'

    def cli(self, *args, success=True):
        result = subprocess.run([sys.executable, '-I', SCRIPT, *args], cwd=self.root, env=self.env,
                                text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result.stdout.strip() if success else result.stderr

    def test_concurrent_filers_share_one_ask_across_worktrees(self):
        other = self.root/'other'
        for args in (('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                      'commit', '--allow-empty', '-qm', 'base'),
                     ('worktree', 'add', '-q', '--detach', other)):
            subprocess.run(['git', *args], cwd=self.root, env=self.env, check=True)
        self.env['SLOW'] = '0.3'
        self.env['DISPATCH_ASK_LOCK_TIMEOUT'] = '20'
        processes = [subprocess.Popen([sys.executable, '-I', SCRIPT, *QUESTION], cwd=cwd,
                                      env=self.env, text=True, stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE) for cwd in (self.root, other)]
        results = [p.communicate(timeout=30) for p in processes]
        self.assertEqual([p.returncode for p in processes], [0, 0], results)
        self.assertCountEqual([out.strip() for out, _ in results], ['filed x-q-1', 'reused x-q-1'])
        self.assertEqual(len(self.writes.read_text().splitlines()), 1)

    def test_slow_lock_holder_shares_one_ask(self):
        self.env['SLOW'] = '2.3'
        self.env['DISPATCH_ASK_LOCK_TIMEOUT'] = '20'
        processes = [subprocess.Popen([sys.executable, '-I', SCRIPT, *QUESTION], cwd=self.root,
                                      env=self.env, text=True, stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE) for _ in range(2)]
        results = [p.communicate(timeout=30) for p in processes]
        self.assertEqual([p.returncode for p in processes], [0, 0], results)
        self.assertCountEqual([out.strip() for out, _ in results], ['filed x-q-1', 'reused x-q-1'])
        self.assertEqual(len(self.writes.read_text().splitlines()), 1)

    def test_step_blocks_question_only_for_its_ticket(self):
        self.env['STEPS'] = '[{"ticket":"x-1","state":"open","id":"x-s-2"}]'
        self.assertEqual(self.cli(*QUESTION), 'reused x-s-2')
        self.assertFalse(self.writes.exists())
        self.assertEqual(self.cli('step', 'x-2', 'Try it', '--then', 'Resume'), 'filed x-s-1')
        self.assertEqual(json.loads(self.writes.read_text()),
                         ['step', 'create', 'Try it', '--ticket', 'x-2', '--then', 'Resume', '--json'])

    def test_step_command_requires_machine_before_filing(self):
        step = ('step', 'x-1', 'Try demo', '--then', 'Resume')
        for args in [('--copy', 'demo'), ('--copy=demo', '--machine', ' '),
                     ('--action', 'Open', '--run=demo', '--expect', 'Green')]:
            with self.subTest(args=args):
                self.assertIn('--machine work_mac', self.cli(*step, *args, success=False))
                self.assertFalse(self.writes.exists())

    def test_step_forwards_command_and_machine(self):
        for args in [('--copy', 'demo', '--machine', 'ryanpc'),
                     ('--machine=work_mac', '--action', 'Open', '--run', 'demo', '--expect', 'Green')]:
            with self.subTest(args=args):
                self.assertEqual(self.cli('step', 'x-1', 'Try', '--then', 'Resume', *args), 'filed x-s-1')
                self.assertEqual(json.loads(self.writes.read_text()),
                                 ['step', 'create', 'Try', '--ticket', 'x-1', '--then', 'Resume', *args, '--json'])

    def test_pull_is_the_ask(self):
        row = dict(id='x-1', accounted=dict(kind='in_review', pull=42))
        self.env['STALLED'] = json.dumps(dict(tickets=[row], skipped=[]))
        self.assertEqual(self.cli(*QUESTION), 'reused 42')
        self.assertFalse(self.writes.exists())
        self.env['HOLDS'] = '{"x-2":{"waits_on":"https://github.com/org/repo/pull/7"}}'
        self.assertEqual(self.cli('question', 'x-2', *QUESTION[2:]), 'reused https://github.com/org/repo/pull/7')
        self.assertFalse(self.writes.exists())

    def test_unknown_pull_or_step_state_refuses(self):
        for skip in ('Pull request read skipped.', dict(id='x-1', reason='Pull request read skipped.')):
            self.env['STALLED'] = json.dumps(dict(tickets=[], skipped=[skip]))
            self.assertIn('skipped', self.cli(*QUESTION, success=False))
        del self.env['STALLED']
        self.env['STEPS'] = '{}'
        self.cli(*QUESTION, success=False)
        self.assertFalse(self.writes.exists())

    def test_ambiguous_records_never_report_success_or_file(self):
        for state, key in [('open', None), (None, 'x-s-1')]:
            self.env['STEPS'] = json.dumps([dict(ticket='x-1', state=state, id=key)])
            self.cli(*QUESTION, success=False)
        self.assertFalse(self.writes.exists())

    def test_cannot_override_checked_ticket(self):
        for override in [('--ticket', 'x-2'), ('--ticket=x-2',)]:
            self.cli(*QUESTION, *override, success=False)
        self.assertFalse(self.writes.exists())

    def test_lock_timeout_never_files(self):
        with (self.root/'.git/dispatch-ask.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assertIn('after 2s', self.cli(*QUESTION, success=False))
        self.assertFalse(self.writes.exists())

    def test_lock_timeout_override_fails_fast_when_never_released(self):
        self.env['DISPATCH_ASK_LOCK_TIMEOUT'] = '0.2'
        with (self.root/'.git/dispatch-ask.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assertIn('after 0.2s', self.cli(*QUESTION, success=False))
        self.assertFalse(self.writes.exists())

    def test_uncertain_write_is_looked_up_before_retry(self):
        self.env['UNCERTAIN'] = '1'
        self.cli(*QUESTION, success=False)
        self.assertEqual(self.cli(*QUESTION), 'reused x-q-1')
        self.assertEqual(json.loads(self.writes.read_text()),
                         ['question', 'new', '--ticket', 'x-1', *QUESTION[2:], '--json'])
