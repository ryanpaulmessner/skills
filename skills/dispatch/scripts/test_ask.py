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
def opt(flag):
    for i, arg in enumerate(args):
        if arg == flag and i + 1 < len(args):
            return args[i + 1]
        if arg.startswith(flag + '='):
            return arg.split('=', 1)[1]
    return None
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
    record = dict(ticket=opt('--ticket'), status='open', id='x-q-1',
                  kind=opt('--kind'), title=opt('--title'), ask=opt('--ask'))
    if os.getenv('SLOW'):
        import time
        time.sleep(0.3)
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
        subprocess.run(['git', 'init', '-q'], cwd=self.root, env=self.env, check=True)
        docket = self.root/'docket'
        docket.write_text(f'#!{sys.executable}\n' + FAKE)
        docket.chmod(0o755)
        self.writes = self.root/'writes'

    def cli(self, *args, success=True, code=None):
        result = subprocess.run([sys.executable, '-I', SCRIPT, *args], cwd=self.root, env=self.env,
                                text=True, capture_output=True, timeout=10)
        if code is not None:
            self.assertEqual(result.returncode, code, result.stderr)
            return result.stdout.strip() if code == 0 else result.stderr
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result.stdout.strip() if success else result.stderr

    def test_concurrent_filers_share_one_ask_across_worktrees(self):
        other = self.root/'other'
        for args in (('-c', 'user.name=Test', '-c', 'user.email=test@example.org',
                      'commit', '--allow-empty', '-qm', 'base'),
                     ('worktree', 'add', '-q', '--detach', other)):
            subprocess.run(['git', *args], cwd=self.root, env=self.env, check=True)
        self.env['SLOW'] = '1'
        processes = [subprocess.Popen([sys.executable, '-I', SCRIPT, *QUESTION], cwd=cwd,
                                      env=self.env, text=True, stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE) for cwd in (self.root, other)]
        results = [p.communicate(timeout=10) for p in processes]
        self.assertEqual([p.returncode for p in processes], [0, 0], results)
        self.assertCountEqual([out.strip() for out, _ in results], ['filed x-q-1', 'reused x-q-1'])
        self.assertEqual(len(self.writes.read_text().splitlines()), 1)

    def test_step_blocks_question_only_for_its_ticket(self):
        self.env['STEPS'] = '[{"ticket":"x-1","state":"open","id":"x-s-2","instruction":"Try it"}]'
        err = self.cli(*QUESTION, code=2)
        self.assertIn('x-s-2', err)
        self.assertIn('docket step withdraw x-s-2', err)
        self.assertFalse(self.writes.exists())
        self.assertEqual(self.cli('step', 'x-2', 'Try it', '--then', 'Resume'), 'filed x-s-1')
        self.assertEqual(json.loads(self.writes.read_text()),
                         ['step', 'create', 'Try it', '--ticket', 'x-2', '--then', 'Resume', '--json'])

    def test_different_question_while_question_open_refuses(self):
        self.assertEqual(self.cli(*QUESTION), 'filed x-q-1')
        for variant in [
            ('question', 'x-1', '--kind', 'confirm', '--title', 'Other', '--ask', 'Ready?'),
            ('question', 'x-1', '--kind', 'confirm', '--title', 'Ready', '--ask', 'Ship now?'),
            ('question', 'x-1', '--kind', 'choice', '--title', 'Ready', '--ask', 'Ready?'),
        ]:
            with self.subTest(variant=variant):
                err = self.cli(*variant, code=2)
                self.assertIn('x-q-1', err)
                self.assertIn('docket question withdraw x-q-1', err)
                self.assertIn('one ask', err)
        self.assertEqual(len(self.writes.read_text().splitlines()), 1)

    def test_same_question_reuses_after_trimming_whitespace(self):
        self.assertEqual(self.cli(*QUESTION), 'filed x-q-1')
        self.assertEqual(self.cli(*QUESTION, code=0), 'reused x-q-1')
        self.assertEqual(
            self.cli('question', 'x-1', '--kind', ' confirm ', '--title= Ready ', '--ask', '  Ready?  ', code=0),
            'reused x-q-1',
        )
        self.assertEqual(len(self.writes.read_text().splitlines()), 1)

    def test_different_step_while_step_open_refuses_and_same_step_reuses(self):
        self.env['STEPS'] = '[{"ticket":"x-1","state":"open","id":"x-s-2","instruction":"Try it"}]'
        err = self.cli('step', 'x-1', 'Run backup', '--then', 'Resume', code=2)
        self.assertIn('x-s-2', err)
        self.assertIn('docket step withdraw x-s-2', err)
        self.assertIn('one ask', err)
        self.assertFalse(self.writes.exists())
        self.assertEqual(self.cli('step', 'x-1', '  Try it  ', '--then', 'Resume', code=0), 'reused x-s-2')
        self.assertFalse(self.writes.exists())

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
        out = self.cli(*QUESTION, code=0)
        self.assertTrue(out.startswith('reused 42'), out)
        self.assertIn('not filed', out)
        self.assertIn('pull request is the ask', out)
        self.assertFalse(self.writes.exists())
        self.env['HOLDS'] = '{"x-2":{"waits_on":"https://github.com/org/repo/pull/7"}}'
        out = self.cli('question', 'x-2', *QUESTION[2:], code=0)
        self.assertTrue(out.startswith('reused https://github.com/org/repo/pull/7'), out)
        self.assertIn('not filed', out)
        self.assertIn('pull request is the ask', out)
        self.assertFalse(self.writes.exists())

    def test_no_remote_files_one_question_despite_skipped_pull_read(self):
        self.env['STALLED'] = '{"tickets":[],"skipped":["Pull request read skipped."]}'
        self.assertEqual(self.cli(*QUESTION), 'filed x-q-1')
        self.assertEqual(self.cli(*QUESTION), 'reused x-q-1')
        self.assertEqual(json.loads(self.writes.read_text()),
                         ['question', 'new', '--ticket', 'x-1', *QUESTION[2:], '--json'])

    def test_non_github_remote_allows_step_but_github_upstream_blocks_it(self):
        self.env['STALLED'] = '{"tickets":[],"skipped":["Pull request read skipped."]}'
        step = ('step', 'x-1', 'Try', '--then', 'Resume')
        subprocess.run(['git', 'remote', 'add', 'origin', 'https://example.org/github.com/mirror'],
                       cwd=self.root, env=self.env, check=True)
        self.assertEqual(self.cli(*step), 'filed x-s-1')
        subprocess.run(['git', 'remote', 'add', 'upstream', 'git@github.com:org/repo.git'],
                       cwd=self.root, env=self.env, check=True)
        self.assertIn('skipped', self.cli(*step, success=False))

    def test_unknown_pull_or_step_state_refuses(self):
        subprocess.run(['git', 'remote', 'add', 'origin', 'https://github.com/org/repo.git'],
                       cwd=self.root, env=self.env, check=True)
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
        self.env['DISPATCH_ASK_LOCK_TIMEOUT'] = '0.2'
        with (self.root/'.git/dispatch-ask.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            err = self.cli(*QUESTION, success=False)
            self.assertIn('waiting for owner ask lock', err)
            self.assertIn('owner ask lock busy after 0.2s; retry', err)
        self.assertFalse(self.writes.exists())

    def test_git_lock_ignores_unavailable_holder_details(self):
        script = '''
import sys
sys.path.insert(0, sys.argv[1])
import ask
try:
    with ask.git_lock(0.02):
        print('acquired')
except TimeoutError as exc:
    sys.exit(str(exc))
'''
        sidecar = self.root/'.git/dispatch-git-holder'
        for state in ('missing', 'stale', 'unreadable'):
            with self.subTest(state=state):
                if state == 'stale':
                    sidecar.write_text(json.dumps(dict(command='launch.py round', pid=os.getpid())))
                if state == 'unreadable':
                    sidecar.mkdir()  # A directory cannot be read or replaced as a holder record.
                cmd = [sys.executable, '-I', '-c', script, str(SCRIPT.parent)]
                fd = os.open(self.root/'.git/objects', os.O_RDONLY)
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX)
                    refused = subprocess.run(cmd, cwd=self.root, env=self.env, text=True,
                                             capture_output=True, timeout=5)
                    self.assertEqual(refused.returncode, 1)
                    self.assertEqual(refused.stderr.splitlines(), ['waiting for main checkout lock',
                                                                    'main checkout lock busy after 0.02s; retry'])
                finally:
                    os.close(fd)
                result = subprocess.run(cmd, cwd=self.root, env=self.env, check=True, text=True,
                                        capture_output=True, timeout=5)
                self.assertEqual(result.stdout.strip(), 'acquired')
                self.assertEqual(result.stderr, '')
                if state == 'stale':
                    self.assertFalse(sidecar.exists())
                if state == 'unreadable':
                    self.assertTrue(sidecar.is_dir())
                self.assertFalse(list(sidecar.parent.glob('dispatch-git-holder.*')))

    def test_default_ask_lock_waits_60s_and_fails_with_retry_message(self):
        from contextlib import redirect_stderr
        import io
        if str(SCRIPT.parent) not in sys.path:
            sys.path.insert(0, str(SCRIPT.parent))
        import ask
        now = [0.0]
        sleeps = []

        def fake_monotonic():
            return now[0]

        def fake_sleep(seconds):
            sleeps.append(seconds)
            now[0] += 10.0

        cwd = os.getcwd()
        orig_monotonic, orig_sleep = ask.time.monotonic, ask.time.sleep
        orig_timeout = os.environ.pop('DISPATCH_ASK_LOCK_TIMEOUT', None)
        os.chdir(self.root)
        ask.time.monotonic = fake_monotonic
        ask.time.sleep = fake_sleep
        stderr = io.StringIO()
        try:
            with (self.root/'.git/dispatch-ask.lock').open('a') as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                with redirect_stderr(stderr), self.assertRaises(TimeoutError) as ctx:
                    with ask.checkout_lock():
                        pass
            self.assertEqual(str(ctx.exception), 'owner ask lock busy after 60s; retry')
            self.assertIn('waiting for owner ask lock', stderr.getvalue())
            self.assertEqual(len(sleeps), 6)
        finally:
            if orig_timeout is not None:
                os.environ['DISPATCH_ASK_LOCK_TIMEOUT'] = orig_timeout
            ask.time.monotonic, ask.time.sleep = orig_monotonic, orig_sleep
            os.chdir(cwd)

    def test_uncertain_write_is_looked_up_before_retry(self):
        self.env['UNCERTAIN'] = '1'
        self.cli(*QUESTION, success=False)
        self.assertEqual(self.cli(*QUESTION), 'reused x-q-1')
        self.assertEqual(json.loads(self.writes.read_text()),
                         ['question', 'new', '--ticket', 'x-1', *QUESTION[2:], '--json'])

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

    def test_lock_timeout_override_fails_fast_when_never_released(self):
        self.env['DISPATCH_ASK_LOCK_TIMEOUT'] = '0.2'
        with (self.root/'.git/dispatch-ask.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            self.assertIn('after 0.2s', self.cli(*QUESTION, success=False))
        self.assertFalse(self.writes.exists())
