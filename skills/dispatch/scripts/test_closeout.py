from contextlib import contextmanager
import json
import os
import re
import signal
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name('closeout.py').resolve()
URL = 'https://github.com/test/demo/pull/1'
HEAD = 'a' * 40
PULL = 'https://github.com/test/demo/pull/7'
RECORD = ('{"version":1,"pull":"https://github.com/test/demo/pull/7",'
          '"head":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","approved":true,"reason":"owner_approved"}')
FOOTER = '🤖 Generated with [Claude Code](https://claude.com/claude-code)'
PUBLISH = ('publish', 'x-1', '--title', 'Demo')
RETIRE = ('retire', 'x-1', '--close', 'verified')
KEEP = ('retire', 'x-1', '--keep', 'needs review')
RECORDS = ('records', '--ticket', 'x-1', '--title', 'Records')
OPEN = dict(url=URL, state='OPEN', baseRefName='main', headRefName='feat/demo', isCrossRepository=False)

FAKE = '''
import json, os, subprocess, sys
from pathlib import Path
root = Path.home()
tool = Path(sys.argv[0]).name
args = sys.argv[1:]
if tool == 'docket' and args == ['branch', '--json']:
    assert Path.cwd() == root/'demo'
    if os.getenv('PAUSE_BRANCH'):
        (root/'entered').touch()
        sys.stdin.readline()
    if 'BRANCHES' not in os.environ:
        print("error: unknown command 'branch'. Did you mean 'docket graph'?", file=sys.stderr)
        sys.exit(2)
    print(os.environ['BRANCHES'])
    sys.exit(0)
with (root/'calls').open('a') as f:
    print(tool, *args, file=f)
if tool == 'gh' and args[0] == 'pr':
    repo = args[args.index('--repo')+1] if '--repo' in args else os.environ['GH_REPO']
    if '--repo' not in args or repo.lower() != os.environ['EXPECTED_GH_REPO']:
        sys.exit('wrong GitHub target: ' + repo)
if 'QUEUE' in os.environ:
    pulls = json.loads(os.environ['QUEUE'])
    if tool == 'gh' and args[:2] == ['pr','view']:
        print(json.dumps(next(p for p in pulls if p['url'].endswith('/'+args[2]))))
        sys.exit()
    if tool == 'docket' and args[0] == 'pull':
        pr = next(p for p in pulls if p['url'] == args[2])
        if args[1] == 'checkout':
            print(json.dumps(dict(reason='tracked',checkout=os.getcwd())))
        else:
            assert args[1] == 'show'
            approved = args[2] != os.getenv('DENIED') and not (root/'revoked').exists()
            verdict = dict(version=1, pull=args[2], head=pr['headRefOid'], approved=approved,
                           reason='owner_approved' if approved else 'missing')
            times = json.loads(os.environ['APPROVED_AT'])
            if approved and (root/'reapproved').exists():
                verdict['approved_at'] = '2026-12-17T01:00:01Z'
            elif args[2] in times:
                verdict['approved_at'] = times[args[2]] if approved else None
            print(json.dumps(verdict))
        sys.exit()
    if tool == 'hc' and args[0] == 'send': sys.exit()
if tool == 'pi' and args[0] == '--list-models':
    print(args[1], 'example')
elif tool == 'gh':
    if args == ['repo','view','--json','nameWithOwner','--jq','.nameWithOwner']:
        print(os.environ['GH_REPO'])
    elif args == ['repo','view','--json','url','--jq','.url']:
        print('https://github.com/' + os.environ['GH_REPO'])
    elif args[:2] == ['repo','view'] and args[3:] == ['--json','url','--jq','.url']:
        print(os.getenv('GH_TARGET', 'https://github.com/' + args[2]))
    elif args[:2] == ['pr','list']:
        rows = json.loads(os.getenv('PRS','[]'))
        if '--base' in args:
            base = args[args.index('--base')+1]
            rows = [r for r in rows if r.get('baseRefName') == base]
        if '--state' in args and args[args.index('--state')+1] == 'open':
            rows = [r for r in rows if r.get('state') == 'OPEN']
        print(json.dumps(rows))
    elif args[:2] in (['pr','create'], ['pr','edit']):
        if os.getenv('GH_FAIL') == args[1]:
            sys.exit('forge unavailable')
        if args[1] == 'create':
            url = os.getenv('REPLACEMENT_URL', os.environ['URL'])
            pr = dict(url=url, state='OPEN', isCrossRepository=False,
                      baseRefName=args[args.index('--base')+1], headRefName=args[args.index('--head')+1])
            (root/'created').write_text(json.dumps(pr))
            if '--body-file' in args:
                (root/'body').write_bytes(Path(args[args.index('--body-file')+1]).read_bytes())
            print(url.replace('test/demo', repo))
        else:
            if '--body-file' in args:
                (root/'body').write_bytes(Path(args[args.index('--body-file')+1]).read_bytes())
            print(os.environ['URL'].replace('test/demo', repo))
    elif args[:2] == ['pr','close']:
        print('closed')
    elif args[:2] == ['pr','view']:
        if os.getenv('GH_VIEW_FAIL'): sys.exit('HTTP 502: bad gateway')
        if 'VIEW' in os.environ:
            assert args[2] == os.environ['URL'].split('/')[-1]
            print(os.environ['VIEW'])
            sys.exit(0)
        if 'VIEWS' in os.environ:
            assert args[2] == os.environ['URL'].split('/')[-1]
            views = json.loads(os.environ['VIEWS'])
            counter = root / 'view-count'
            index = int(counter.read_text()) if counter.exists() else 0
            counter.write_text(str(index + 1))
            print(json.dumps(views[min(index, len(views) - 1)]))
            sys.exit(0)
        if args[2].isdigit():
            rows = json.loads(os.getenv('PRS', '[]'))
            pr = rows[0] if rows else json.loads((root/'created').read_text())
            assert pr['url'].endswith('/' + args[2])
            pr['headRefOid'] = subprocess.check_output(
                ['git', 'rev-parse', 'refs/heads/' + pr['headRefName']],
                cwd=os.getenv('ORIGIN_GIT', str(root/'origin.git')), text=True).strip()
            print(json.dumps(pr))
            sys.exit()
        if os.getenv('NO_PR'): sys.exit('no pull requests found for branch')
        print(json.dumps(dict(url=os.environ['URL'],state=os.getenv('STATE','MERGED'),
                              headRefName=args[2] if args[2].startswith('chore/x-1-records') else os.getenv('PR_HEAD_REF', 'feat/demo'),
                              headRefOid=os.getenv('PR_HEAD') if 'headRefOid' in args[-1] else None,
                              mergeCommit=dict(oid=os.getenv('MERGED_SHA')),
                              isCrossRepository=bool(os.getenv('FORK')),baseRefName=os.getenv('PR_BASE','main'))))
    else: sys.exit(95)
elif tool == 'docket':
    if args == ['guard','paths','--json'] or args == ['pull','checkout',os.environ['URL'],'--json']:
        key = 'GUARD' if args[0] == 'guard' else 'CHECKOUT'
        if key not in os.environ:
            print('error: unknown command ' + args[1], file=sys.stderr)
            sys.exit(2)
        print(os.environ[key])
    elif args[:2] == ['pull','show'] and args[-1] == '--json':
        assert Path.cwd() == root/'demo'
        records = json.loads(os.getenv('RECORDS', '{}'))
        if args[2] in records:
            print(json.dumps(records[args[2]]), flush=True)
            sys.exit(0)
        assert args[2] == os.environ['URL']
        print(os.environ['RECORD'], flush=True)
        if os.getenv('HANG'):
            import time
            time.sleep(30)
        if os.getenv('ERROR'): sys.exit(os.environ['ERROR'])
        sys.exit(int(os.getenv('EXIT', '0')))
    elif args[:2] == ['pull','check-body']:
        if 'CHECK_BODY' not in os.environ:
            # A docket from before docket-hp7.2.
            print("error: unknown command 'check-body'. Did you mean 'docket pull show'?", file=sys.stderr)
            sys.exit(2)
        (root/'checked').write_text(' '.join(args[3:]) + chr(10) + Path(args[2]).read_text())
        print(os.environ['CHECK_BODY'])
        sys.exit(int(os.getenv('CHECK_BODY_EXIT', '0')))
    elif args == ['question','ls','--json']:
        if os.getenv('RACING_QUESTION') and (root/'checked-asks').exists():
            print(os.environ['RACING_QUESTION'])
        else:
            (root/'checked-asks').touch()
            print(os.environ['ANSWERS'])
    elif args == ['ready','--go','--json']: print('[{"id":"x-1","pickup":"unclaimed"}]')
    elif args == ['stalled','--json']: print(os.getenv('STALLED', '{"tickets":[],"skipped":[]}'))
    elif args[:3] == ['doc','show','loop'] and args[-1] == '--json' and ('DOCKET_PATH' not in os.environ or 'LEGACY_LOOP' in os.environ):
        if 'LOOP' in os.environ:
            print(os.environ['LOOP'])
        else:
            print('error: unknown command show', file=sys.stderr)
            sys.exit(2)
    elif 'DOCKET_PATH' in os.environ and args[0] in ('doc', 'check'):
        os.environ['PATH'] = os.environ['DOCKET_PATH']
        os.execvp('docket', ['docket', *args])
    elif args == ['check', '--all', '--json']:
        print(os.getenv('CHECK_ALL', '{"valid":true,"errors":[]}'))
    elif args[:2] == ['doc', 'path']:
        docs = Path.cwd()/'builds'/args[3]
        suffix = '-r2' if '--next' in args and args[2] in ('brief','report') and (docs/'report.md').exists() else ''
        print(docs/(args[2]+suffix+'.md'))
    elif args[0] == 'capacity': print('{"running":0,"next":["x-1"]}')
    elif args[:2] == ['step', 'list']: print(os.getenv('STEPS', '[]'))
    elif args[:2] == ['step', 'create']: print('{"id":"x-s-123"}')
    elif args[:2] == ['question', 'new']:
        if os.getenv('REFUSE_PR'): sys.exit('Use the Pull requests screen')
        print('{"id":"x-q-123"}')
    elif args[:2] == ['pull','verify-design']:
        print('error: unknown command verify-design', file=sys.stderr)
        sys.exit(2)
    elif args == ['question','show','x-q-1','--json']:
        design = json.loads(os.environ['DESIGN'])
        if (root/'reopened').exists(): design['design_approved'] = False
        print(json.dumps(design))
    elif args[0] == 'show':
        if args[1] == 'x-404': sys.exit('ticket not found')
        if args[1].startswith('y-'):
            # Tickets of another configured repo are visible only from its checkout.
            if os.getcwd() != os.getenv('OTHER_REPO'): sys.exit('ticket not found')
            print(json.dumps(dict(id=args[1], labels=[], status='closed' if args[1] == 'y-3' else 'open')))
            sys.exit(0)
        status = (root/'status').read_text() if args[1]=='x-1' else 'in_progress'
        if args[1] == 'x-3': status = 'closed'
        labels = ['design'] if os.getenv('DESIGN') else []
        specified = args[1] in os.getenv('SPECIFIED', '').split()
        print(json.dumps(dict(id=args[1], labels=labels, status=status, parent=os.getenv('EPIC'),
                              visual='specified' if specified else 'yes' if labels else 'no',
                              visual_quote='Align left.\\nKeep it blue.' if specified else None,
                              body=(root/'notes').read_text() if (root/'notes').exists() else '')))
    elif args == ['ls', '--json'] and os.getenv('BOARD_TEST'): print('[]')
    elif args == ['ls', '--json']:
        if os.getenv('FAIL_LS'): sys.exit(96)
        parent = os.environ['EPIC']
        print(json.dumps([dict(id=parent, type='epic', status='open'),
                          dict(id='x-1', parent=parent, status=(root/'status').read_text()),
                          dict(id='x-2', parent=parent, status=os.environ['SIBLING'])]))
    elif args[0] == 'close':
        (root/'status').write_text('closed')
        print('{"status":"closed"}')
    elif args[0] == 'update': (root/'status').write_text(args[-1])
    elif args[0] in ('hold', 'release'):
        path = root/'holds'
        holds = json.loads(path.read_text() if path.exists() else os.getenv('HOLDS', '{}'))
        if args[1] == '--list':
            print(json.dumps(holds))
        else:
            if args[0] == 'release':
                del holds[args[1]]
            else:
                holds[args[1]] = dict(reason=args[3], waits_on=args[5])
            path.write_text(json.dumps(holds))
    elif args[0] == 'note' and os.getenv('SAVE_NOTES'):
        with (root/'notes').open('a') as notes:
            print('- 2026-12-17 docket:', args[2], file=notes)
    elif args[0] == 'note' and os.getenv('FAIL_NOTE'): sys.exit('note failed')
    elif args[:2] == ['check', '--clean-closed'] and os.getenv('FAIL_CLEAN'): sys.exit('clean failed')
    elif args[0] not in ('hold','check','note','release'): sys.exit(96)
elif tool == 'devserve':
    if os.getenv('FAIL_PREVIEW'): sys.exit(97)
    print('{"previews":[]}')
elif tool == 'hc':
    path = root/'terms'
    terms = json.loads(path.read_text())
    if args[0] == 'ls':
        assert '--all' in args or '--label' in args
        if 'scratch=1' in args and os.getenv('FAIL_SCRATCH_LS'): sys.exit('listing unavailable')
        for i, arg in enumerate(args):
            if arg == '--label':
                key, value = args[i+1].split('=', 1)
                terms = [t for t in terms if t.get('listed_labels', t.get('labels', {})).get(key) == value]
        for t in terms: t.pop('labels', None)
        print(json.dumps(dict(terminals=terms)))
    elif args[0] == 'run':
        if '--model' in args:
            (root/'launched_model').write_text(args[args.index('--model') + 1])
        path.write_text(os.environ['TERMS'])
        print('{"address":"t1"}')
    elif args[0] == 'read':
        model_file = root/'launched_model'
        model = model_file.read_text().strip() if model_file.exists() else 'openai-codex/gpt-6.3-astra'
        prov, sep, mod = model.partition('/')
        if not sep:
            prov, mod = 'test', model
        print(f'({prov}) {mod} • medium\\n● Bifrost · pinned')
    elif args[0] == 'send':
        t = next(t for t in terms if t['address']==args[1])
        t['turn'] = t.get('turn', 0) + 1
        path.write_text(json.dumps(terms))
    elif args == ['get', 't9', '--json']: print('{"labels":{"role":"coordinator"}}')
    elif args[0] == 'get': print(json.dumps(next(t for t in terms if t['address']==args[1])))
    else:
        t = next(t for t in terms if t['address']==args[1])
        if t.get('labels', {}).get('role') == 'issue-chat':
            import fcntl
            lock = os.open('.git/objects', os.O_RDONLY)
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            os.close(lock)
        if args[0] == 'kill': t['state']='finished'
        elif args[0] == 'rm' and t['state']=='finished': terms.remove(t)
        else: sys.exit(98)
        path.write_text(json.dumps(terms))
'''


NONVISUAL = '## Design\nNone: nothing a user sees changes.\n'


def _run_post_pull_request(test, existing, previous_head, views, *, head, base, repo, linked):
    env = dict(test.env, VIEWS=json.dumps(views))
    (test.root / 'view-count').unlink(missing_ok=True)
    test.calls.write_text('')
    code = '''
import json, sys, types
sys.path.insert(0, sys.argv[1])
import closeout
now = [0.0]
sleeps = []
def sleep(seconds):
    sleeps.append(seconds)
    now[0] += seconds
a = types.SimpleNamespace(
    command='publish', design=None, tickets=['x-1'],
    existing=json.loads(sys.argv[2]), previous_head=json.loads(sys.argv[3]),
    base=sys.argv[4], branch='feat/demo', repo=sys.argv[5],
    title='Demo', body=sys.argv[6], head=sys.argv[7],
    linked=sys.argv[8] == '1', local_records=False, pending=None,
)
try:
    closeout.post_pull_request(a, sleep=sleep, monotonic=lambda: now[0])
    result = dict(ok=True, url=a.url, sleeps=sleeps, elapsed=now[0])
except ValueError as exc:
    result = dict(ok=False, error=str(exc), sleeps=sleeps, elapsed=now[0])
print(json.dumps(result))
'''
    p = subprocess.run(
        [sys.executable, '-S', '-c', code, str(SCRIPT.parent),
         json.dumps(existing), json.dumps(previous_head),
         base, repo, str(test.body), head, '1' if linked else '0'],
        cwd=test.repo, env=env, text=True, capture_output=True,
    )
    test.assertEqual(p.returncode, 0, p.stderr)
    return json.loads(p.stdout), int((test.root / 'view-count').read_text())


class CloseoutTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.repo = self.root / 'demo'
        self.tree = self.root / 'build'
        self.remote = self.root / 'origin.git'
        self.answer = dict(kind='confirm', pull=URL, evidence=[URL], status='answered', answer='accept')
        self.env = dict(os.environ, HOME=str(self.root), XDG_CONFIG_HOME=str(self.root), XDG_DATA_HOME=str(self.root),
                        GIT_CONFIG_NOSYSTEM='1', GIT_ALLOW_PROTOCOL='file', GH_REPO='unrelated/default',
                        EXPECTED_GH_REPO='test/demo', PATH=f'{self.root}:/usr/bin:/bin',
                        URL=URL, ANSWERS=json.dumps([self.answer]))
        self.env.pop('COORDINATOR_HARNESS', None)  # This fixture provides a pi stub.
        self.env.pop('HC_TERMINAL_ID', None)  # Never inherit the runner's real Herdr address.
        for name in ('docket', 'hc', 'devserve', 'gh', 'pi'):
            exe = self.root / name
            exe.write_text(f'#!{sys.executable}\n' + FAKE)
            exe.chmod(0o755)
        # Advertise GitHub identities while Git only transports to the local bare repo.
        git = self.root/'git'
        git.write_text('''#!/bin/sh
case "$*" in
    'remote get-url --all origin') echo "${ORIGIN-git@github.com:test/demo.git}" ;;
    'remote get-url --push --all origin')
        if [ -f "$HOME/redirect" ] && [ "$PWD" = "$HOME/build" ]; then
            echo git@github.com:other/demo.git
        else
            echo "${PUSH_ORIGIN-${ORIGIN-git@github.com:test/demo.git}}"
        fi ;;
    *) exec /usr/bin/git "$@" ;;
esac
''')
        git.chmod(0o755)
        self.config = self.root / 'docket-config/docket/config.toml'
        self.config.parent.mkdir(parents=True)
        self.env['XDG_CONFIG_HOME'] = str(self.config.parent.parent)
        self.config.write_text("repos = ['~/demo']\n")
        self.calls = self.root / 'calls'
        self.calls.touch()
        self.status = self.root / 'status'
        self.status.write_text('in_progress')
        self.terms = self.root / 'terms'
        self.terminals = [dict(address='t1', name='build', state='live', cwd=str(self.tree),
                               labels={'ticket': 'x-1'}),
                          dict(address='t2', parent='t1', state='finished')]
        self.terms.write_text(json.dumps(self.terminals))
        self.git(self.root, 'init', '-qb', 'main', '--bare', self.remote)
        self.git(self.root, 'init', '-qb', 'main', self.repo)
        self.git(self.repo, 'config', 'user.name', 'test')
        self.git(self.repo, 'config', 'user.email', 'test@example.org')
        self.git(self.repo, 'remote', 'add', 'origin', self.remote)
        (self.repo/'code').write_text('old')
        self.git(self.repo, 'add', '.')
        self.git(self.repo, 'commit', '-qm', 'start')
        self.git(self.repo, 'push', '-q', 'origin', 'main')
        self.git(self.repo, 'worktree', 'add', '-qb', 'feat/demo', self.tree)
        self.docs = self.repo / 'builds/x-1'
        self.docs.mkdir(parents=True)
        self.report = self.docs / 'report.md'
        self.report.write_text('tested')
        self.body = self.docs / 'pr.md'
        self.body.write_text(f'## Summary\nDemo\n## Evidence\nTests\n## Merge Danger\nLow\n{FOOTER}\n')
        (self.docs/'loop.md').write_text(f'''# Loop: x-1
- Ticket: x-1
- Build name: build
- Branch: feat/demo
- Worktree: {self.tree}
- Terminal: t1 (launched today)
- Report: {self.report}
''')

    def git(self, cwd, *args):
        return subprocess.check_output(['git', *args], cwd=cwd, env=self.env, text=True).strip()

    def cli(self, *args, code=0):
        # Dispatch must work on hosts with no third-party Python packages.
        p = subprocess.run([sys.executable, '-S', SCRIPT, *args], cwd=self.repo, env=self.env,
                           text=True, capture_output=True)
        output = p.stdout + p.stderr
        self.assertEqual(p.returncode, code, output)
        if code == 2:
            self.assertIn('refused', output.lower())
            self.assertNotIn('hc kill', self.calls.read_text())
            self.assertEqual(self.status.read_text(), 'in_progress')
        return output

    def publish(self, code=0):
        return self.cli(*PUBLISH, '--gate', 'test -f builds/x-1/report.md', code=code)

    def use_branch(self, branch):
        old = self.git(self.tree, 'branch', '--show-current')
        if old != branch:
            self.git(self.tree, 'branch', '-m', old, branch)
            loop = self.docs / 'loop.md'
            loop.write_text(loop.read_text().replace(f'- Branch: {old}', f'- Branch: {branch}'))

    def work_branch(self):
        self.use_branch('feat/x-1-demo')
        self.env['BRANCHES'] = '{"work_branch":"work","default_branch":"main"}'
        self.env['PR_HEAD_REF'] = 'feat/x-1-demo'
        self.git(self.repo, 'switch', '-qc', 'work')
        self.git(self.repo, 'commit', '-qm', 'integration', '--allow-empty')
        self.git(self.repo, 'push', '-q', 'origin', 'work')
        self.git(self.repo, 'switch', '-q', 'main')
        return self.git(self.repo, 'rev-parse', 'origin/work')

    def test_unsafe_origin_never_publishes(self):
        tip = self.git(self.tree, 'rev-parse', 'HEAD')
        for key, url in (
                ('PUSH_ORIGIN', 'git@github.com:parent/demo.git'),
                ('PUSH_ORIGIN', 'git@github.com:test/demo.git\nhttps://github.com/test/demo'),
                ('ORIGIN', 'https://github.com/test/demo\nhttps://github.com/other/demo'),
                ('ORIGIN', 'https://github.com.example/test/demo'),
                ('ORIGIN', 'https://github.com/test/..'),
                ('ORIGIN', 'https://github.com/--help/demo'),
                ('ORIGIN', 'https://github.com/test/demo?next=other'),
                ('ORIGIN', str(self.remote))):
            with self.subTest(key=key, url=url):
                self.env[key] = url
                self.assertIn('origin', self.publish(2))
                del self.env[key]
        self.assertEqual(self.git(self.tree, 'rev-parse', 'HEAD'), tip)
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/demo'))
        self.assertNotIn('gh pr', self.calls.read_text())

    def test_repo_redirect_blocks_push(self):
        self.env['GH_TARGET'] = 'https://github.com/other/demo'
        self.assertIn('gh target', self.publish(1))
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/demo'))

    def test_gate_changes_worktree_push_target(self):
        self.assertIn('origin changed', self.cli(*PUBLISH, '--gate', 'touch "$HOME/redirect"', code=1))
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/demo'))
        self.assertNotIn('gh pr create', self.calls.read_text())

    def test_unexpected_created_url_never_becomes_a_hold(self):
        self.env['URL'] = 'https://github.com/parent/demo/pull/1'
        self.assertIn('origin', self.publish(1))
        self.assertNotRegex(self.calls.read_text(), r'gh pr view|docket hold|docket step')

    def test_work_publish_retire(self):
        base = self.work_branch()
        main = self.git(self.repo, 'rev-parse', 'HEAD')
        self.assertIn(URL, self.publish())
        self.assertIn('gh pr create --base work --head feat/x-1-demo --repo test/demo', self.calls.read_text())
        self.assertEqual(json.loads((self.root/'holds').read_text())['x-1']['waits_on'], URL)
        self.assertNotIn('docket step create', self.calls.read_text())
        self.assertEqual(self.git(self.remote, 'merge-base', 'feat/x-1-demo', 'work'), base)
        self.assertIn('into work', self.cli(*RETIRE, code=2))
        self.env['PR_BASE'] = 'work'
        self.env['PR_HEAD_REF'] = 'feat/x-1-demo'
        self.git(self.remote, 'update-ref', 'refs/heads/work', 'feat/x-1-demo')
        self.git(self.tree, 'branch', '--unset-upstream')
        self.cli(*RETIRE)
        self.assertEqual(self.git(self.repo, 'rev-parse', 'HEAD'), main)
        self.assertFalse(self.tree.exists())

    def test_fork_approval(self):
        self.publish()
        head = self.git(self.remote, 'rev-parse', 'feat/demo')
        pr = dict(OPEN, headRefOid=head, statusCheckRollup=[])
        record = dict(json.loads(RECORD), pull=URL, approved_at='2026-12-17T01:00:00Z')
        self.env.update(PRS=json.dumps([pr]), VIEW=json.dumps(pr),
                        CHECKOUT=json.dumps(dict(checkout=str(self.repo), reason='tracked')),
                        RECORD=json.dumps(record))
        self.assertIn('press Approve', self.cli('approved', 'x-1', code=2))
        self.env['RECORD'] = json.dumps(dict(record, head=head))
        self.assertIn(f'--repo test/demo --match-head-commit {head}', self.cli('approved', 'x-1'))
        for wrong in (dict(pr, url=PULL), dict(pr, isCrossRepository=True)):
            self.env['VIEW'] = json.dumps(wrong)
            self.assertNotIn('gh pr merge', self.cli('approved', 'x-1', code=2))
        self.env['VIEW'] = json.dumps(pr)
        self.env['ORIGIN'] = 'git@github.com:other/demo.git'
        self.assertIn('origin', self.cli('approved', '--pull', URL, code=2))

    def test_work_approved(self):
        self.approval_build()
        base = self.work_branch()
        self.pr = dict(self.pr, headRefName='feat/x-1-demo')
        self.env.update(PRS=json.dumps([self.pr]), VIEW=json.dumps(self.pr))
        self.assertIn('different base', self.cli('approved', 'x-1', code=2))
        self.gated(base, 'work')
        self.env['PRS'] = json.dumps([dict(self.pr, baseRefName='work')])
        self.assertIn('gh pr merge', self.cli('approved', 'x-1'))

    def test_work_records(self):
        self.work_branch()
        self.cli(*RECORDS)
        self.assertIn('gh pr create --base work', self.calls.read_text())
        self.assertEqual(self.git(self.remote, 'rev-parse', 'chore/x-1-records^'),
                         self.git(self.remote, 'rev-parse', 'work'))
        self.git(self.remote, 'update-ref', 'refs/heads/work', 'chore/x-1-records')
        self.assertIn('nothing to publish', self.cli(*RECORDS, code=2))

    def test_records_again_after_merge(self):
        self.work_branch()
        self.env['PR_BASE'] = 'work'
        branch = 'chore/x-1-records'
        self.cli(*RECORDS)
        for suffix in ('-2', '-3'):
            tip = self.git(self.remote, 'rev-parse', branch)
            self.git(self.remote, 'update-ref', 'refs/heads/work', tip)
            self.report.write_text(suffix)
            self.cli(*RECORDS)
            for repo in (self.repo, self.remote):
                self.assertEqual(self.git(repo, 'rev-parse', branch), tip)
            branch = 'chore/x-1-records' + suffix
            self.assertEqual(self.git(self.remote, 'rev-parse', branch + '^'), tip)
            self.assertIn(f'gh pr create --base work --head {branch}', self.calls.read_text())

    def check_unfinished_records(self, state, base):
        self.work_branch()
        branch = 'chore/x-1-records'
        self.cli(*RECORDS)
        self.git(self.repo, 'branch', '-m', branch, 'saved')  # origin only
        self.git(self.remote, 'update-ref', 'refs/heads/work', branch)
        self.report.write_text('new')
        self.env.update(STATE=state, PR_BASE=base)
        self.assertIn(f'inspect existing branch {branch}', self.cli(*RECORDS, code=2))

    def test_records_again_open(self):
        self.check_unfinished_records('OPEN', 'work')

    def test_records_again_closed(self):
        self.check_unfinished_records('CLOSED', 'work')

    def test_records_again_fork(self):
        self.env['FORK'] = '1'
        self.check_unfinished_records('MERGED', 'work')

    def test_records_again_wrong_base(self):
        self.check_unfinished_records('MERGED', 'main')

    def test_records_again_refuses_unmerged_tip(self):
        self.work_branch()
        self.env['PR_BASE'] = 'work'
        branch = 'chore/x-1-records'
        self.cli(*RECORDS)
        self.git(self.remote, 'update-ref', 'refs/heads/work', branch)
        self.report.write_text('second')
        self.cli(*RECORDS)
        branch += '-2'
        self.git(self.repo, 'branch', '-f', branch, 'origin/work')
        self.assertIn(f'inspect existing branch {branch}', self.cli(*RECORDS, code=2))

    def test_work_mixed_records(self):
        self.work_branch()
        self.git(self.repo, 'switch', '-q', 'work')
        (self.docs/'remote.md').write_text('remote only')
        self.git(self.repo, 'add', 'builds')
        self.git(self.repo, 'commit', '-qm', 'integration records')
        self.git(self.repo, 'push', '-q', 'origin', 'work')
        self.git(self.repo, 'switch', '-q', 'main')
        self.docs.mkdir(parents=True, exist_ok=True)
        self.report.write_text('tested')
        self.body.write_text('changed')
        self.cli(*RECORDS)
        self.assertEqual(self.git(self.remote, 'diff', '--name-only', 'work', 'chore/x-1-records'),
                         'builds/x-1/pr.md')

    def test_work_round(self):
        self.git(self.tree, 'merge', '--ff-only', self.work_branch())
        self.mockups()
        self.cli('retire', 'x-1', '--design-round', '--discard-design-branch')
        self.assertFalse(self.tree.exists())

    def test_work_missing(self):
        self.work_branch()
        self.git(self.remote, 'update-ref', '-d', 'refs/heads/work')
        before = self.git(self.tree, 'rev-parse', 'HEAD')
        self.assertIn('origin/work', self.publish(2))
        self.assertEqual(self.git(self.tree, 'rev-parse', 'HEAD'), before)
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'))

    def test_work_capture(self):
        base = self.work_branch()
        self.git(self.tree, 'merge', '--ff-only', base)
        _, head, body, _, _ = self.design_body(base)
        self.body.write_text(body.replace(base, self.git(self.repo, 'rev-parse', 'HEAD')))
        self.assertIn(f'Captured: {base} {head}', self.publish(2))
        self.body.write_text(body)
        self.assertIn(URL, self.publish())

    def design_body(self, base):
        proposal = 'e' * 64
        line = f'x-1 x-q-1 {proposal} Keep colour'
        with (self.docs/'loop.md').open('a') as record:
            print('- Design:', line, file=record)
        assets = f'https://github.com/test/demo/blob/{HEAD}/x-1'
        changes = {name: [f'{assets}/{name}/plan.png?raw=true'] for name in ('badge', 'text')}
        question = dict(id='x-q-1', ticket='x-1', kind='design', status='answered', proposal=proposal,
                        answer={'pick': ['Keep colour']}, approved_option='Keep colour', design_approved=True,
                        options=['Keep colour'], design_options={'Keep colour': changes},
                        evidence=[urls[0] for urls in changes.values()])
        self.env['DESIGN'] = json.dumps(question)
        report = self.tree/'builds/x-1/report.md'
        report.parent.mkdir(parents=True)
        report.write_bytes(self.report.read_bytes())
        self.git(self.tree, 'add', '.')
        self.git(self.tree, 'commit', '-qm', 'report')
        head = self.git(self.tree, 'rev-parse', 'HEAD')
        summary = f'Tickets: x-1\nDesign: {line}'
        table = '| Change | Before | After |\n|---|---|---|'
        for name in changes:
            summary += f'\nVisual change: x-1/{name}: New colour'
            table += f'\n| x-1/{name} | ![]({assets}/{name}/old.png?raw=true) | ![]({assets}/{name}/new.png?raw=true) |'
        evidence = f'Captured: {base} {head}\n\n{table}'
        example = '```markdown\n## Summary\nTickets: example\n```\n\n'
        body = self.body.read_text().replace('Demo', example + summary).replace('Tests', evidence)
        return question, head, body, summary, table

    def pictures(self):
        evidence = self.docs/'evidence'
        evidence.mkdir()
        for name in ('before', 'after', 'detail'):
            (evidence/f'{name}.png').write_bytes(b'\x89PNG\r\n\x1a\n' + name.encode())
        rows = [{'change': 'x-1/badge', 'before': 'before.png', 'after': 'after.png', 'extra': ['detail.png']},
                {'change': 'x-1/text', 'before': 'new', 'after': str(evidence/'after.png')}]
        manifest = evidence/'manifest.json'
        manifest.write_text(json.dumps(rows))
        return manifest, rows

    def test_picture_publish(self):
        manifest, rows = self.pictures()
        self.publish()
        body = (self.root/'body').read_text()
        self.assertIn('| Change | Before | After |', body)
        tip = self.git(self.remote, 'rev-parse', 'pr-assets')
        self.assertEqual(self.git(self.remote, 'log', '-1', '--format=%B', tip), 'Evidence for x-1')
        base = f'https://github.com/test/demo/blob/{tip}/x-1'
        self.assertIn(f'| x-1/text | new | ![]({base}/text/after.png?raw=true) |', body)
        self.assertIn(f'![]({base}/badge/detail.png?raw=true)', body.split('| x-1/text |')[1])
        self.assertEqual(self.git(self.remote, 'ls-tree', '--name-only', tip), 'x-1')
        self.assertFalse((self.tree/'builds/x-1/evidence').exists())
        self.assertNotIn('github.com/test/demo', self.body.read_text())
        (manifest.parent/'after.png').write_bytes(b'\x89PNG\r\n\x1a\nupdated')
        rows[0].pop('extra')
        manifest.write_text(json.dumps(rows))
        self.publish()
        self.assertEqual(self.git(self.remote, 'rev-parse', 'pr-assets^'), tip)

    def docket_config(self, contents='local_design_pictures = true\n'):
        (self.repo/'docket.toml').write_text(contents)
        self.git(self.repo, 'add', 'docket.toml')
        self.git(self.repo, 'commit', '-qm', 'docket config')
        self.git(self.repo, 'push', '-q', 'origin', 'main')
        return self.git(self.repo, 'rev-parse', 'HEAD')

    def png(self, name):
        path = self.repo/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b'\x89PNG\r\n\x1a\n' + name.encode())
        return name

    def remote_files(self):
        refs = self.git(self.remote, 'for-each-ref', '--format=%(refname)').split()
        return refs, {file for ref in refs
                      for file in self.git(self.remote, 'ls-tree', '-r', '--name-only', ref).splitlines()}

    def assert_no_remote_pictures(self):
        refs, files = self.remote_files()
        self.assertNotIn('refs/heads/pr-assets', refs)
        self.assertFalse([file for file in files if file.lower().endswith('.png')])

    def test_local_design_round_retires_on_local_pictures(self):
        self.docket_config()
        self.mockups()
        retire = ('retire', 'x-1', '--design-round')
        good = self.png('builds/x-1/evidence/badge/blue.png')
        (self.root/'outside.png').write_bytes(b'\x89PNG\r\n\x1a\nout')
        (self.docs/'evidence/link.png').symlink_to(self.root/'outside.png')
        url = f'https://github.com/test/demo/blob/{HEAD}/x-1/badge/blue.png?raw=true'
        for bad in ('builds/x-1/evidence/missing.png', 'builds/x-1/../../../outside.png',
                    'builds/x-1/evidence/link.png', url, str(self.root/'outside.png'),
                    'builds/x-2/evidence/badge/blue.png'):
            with self.subTest(bad=bad):
                self.report.write_text(f'Image: {good}\nImage: {bad}\n')
                self.cli(*retire, code=2)
        self.report.write_text('No pictures\n')
        self.assertIn('for every ticket', self.cli(*retire, code=2))
        self.report.write_text(f'Blue: badge\nImage: {good}\n')
        self.cli(*retire)
        self.assertFalse(self.tree.exists())
        self.assertFalse(self.git(self.repo, 'branch', '--list', 'feat/demo'))
        self.assertEqual(self.status.read_text(), 'open')
        self.assertTrue((self.repo/good).is_file())
        self.assert_no_remote_pictures()

    def test_local_round_keeps_branch_checks(self):
        self.docket_config()
        self.git(self.tree, 'commit', '-qm', 'local base', '--allow-empty')
        base = self.git(self.tree, 'rev-parse', 'HEAD')
        self.mockups()
        good = self.png('builds/x-1/evidence/badge/blue.png')
        self.report.write_text(f'Image: {good}\n')
        self.assertIn(base, self.cli('retire', 'x-1', '--design-round', code=2))

    def local_design(self):
        base = self.docket_config()
        self.git(self.tree, 'merge', '-q', '--ff-only', base)
        (self.tree/'code').write_text('blue')
        self.git(self.tree, 'commit', '-qam', 'blue')
        head = self.git(self.tree, 'rev-parse', 'HEAD')
        proposal = 'e' * 64
        line = f'x-1 x-q-1 {proposal} Blue'
        with (self.docs/'loop.md').open('a') as record:
            print('- Design:', line, file=record)
        mockup = self.png('builds/x-1/evidence/badge/blue.png')
        options = {'Blue': {'badge': {'after': mockup}}, 'Neither': {}}
        self.env['DESIGN'] = json.dumps(dict(
            id='x-q-1', ticket='x-1', kind='design', status='answered', proposal=proposal,
            answer={'pick': ['Blue']}, approved_option='Blue', design_approved=True,
            options=list(options), design_options=options, evidence=[mockup]))
        before, after = (self.png(f'builds/x-1/evidence/{name}.png') for name in ('base', 'head'))
        body = (f'## Summary\nTickets: x-1\nDesign: {line}\nVisual change: x-1/badge: Blue\n'
                f'## Evidence\nCaptured: {base} {head}\n\n| Change | Before | After |\n|---|---|---|\n'
                f'| x-1/badge | ![before]({before}) | ![after]({after}) |\n## Merge Danger\nLow\n{FOOTER}\n')
        self.body.write_text(body)
        return body, mockup, before, after

    def test_local_design_publish(self):
        body, mockup, before, after = self.local_design()
        url = f'https://github.com/test/demo/blob/{HEAD}/x-1/badge/head.png?raw=true'
        for bad, rule in ((mockup, 'use new local pictures'), ('builds/x-1/evidence/missing.png', 'missing.png'),
                          (url, 'local'), ('../outside.png', 'outside.png'), (before, 'identical')):
            with self.subTest(bad=bad):
                self.body.write_text(body.replace(after, bad))
                self.assertIn(rule, self.publish(2))
        self.assertNotIn('gh pr create', self.calls.read_text())
        self.png('builds/x-1/stray.PNG')
        self.body.write_text(body)
        self.assertIn(URL, self.publish())
        self.assertIn(f'![after]({after})', (self.root/'body').read_text())
        self.assertIn('builds/x-1/report.md', self.remote_files()[1])
        self.assert_no_remote_pictures()

    def test_local_design_publish_new_screen(self):
        body, _, before, _ = self.local_design()
        self.body.write_text(body.replace(f'![before]({before})', 'new'))
        self.assertIn(URL, self.publish())
        self.assert_no_remote_pictures()

    def test_local_pictures_refuse_manifest(self):
        self.docket_config()
        self.pictures()
        self.assertIn('pr.md', self.publish(2))
        self.assert_no_remote_pictures()

    def test_local_pictures_without_design(self):
        self.docket_config()
        self.body.write_text(self.body.read_text().replace('Tests', '![after](builds/x-1/evidence/after.png)'))
        self.assertIn('after.png', self.publish(2))
        self.png('builds/x-1/evidence/after.png')
        self.assertIn(URL, self.publish())
        self.assert_no_remote_pictures()

    def test_local_pictures_specified(self):
        base = self.docket_config()
        self.git(self.tree, 'merge', '-q', '--ff-only', base)
        line = 'Specified: the owner described the look'
        self.env['SPECIFIED'] = 'x-1'
        with (self.docs/'loop.md').open('a') as record:
            print('- Design:', line, file=record)
        self.git(self.tree, 'commit', '--allow-empty', '-qm', 'move title')
        head = self.git(self.tree, 'rev-parse', 'HEAD')
        summary = f'Tickets: x-1\nDesign: {line}\nVisual change: x-1/title: Move left'
        empty = self.body.read_text().replace('Demo', summary).replace('Tests', f'Captured: {base} {head}')
        self.body.write_text(empty)
        self.assertIn('x-1: need a Before/After row', self.publish(2))
        before, after = (self.png(f'builds/x-1/evidence/{name}.png') for name in ('base', 'head'))
        table = (f'\n\n| Change | Before | After |\n|---|---|---|\n'
                 f'| x-1/title | ![before]({before}) | ![after]({after}) |')
        body = empty.replace(head, head + table)
        self.body.write_text(body.replace('Visual change:', 'Description:'))
        self.assertIn('Visual change:', self.publish(2))
        self.body.write_text(body)
        self.assertIn(URL, self.publish())
        self.assert_no_remote_pictures()

    def test_local_pictures_refuse_committed_png(self):
        self.docket_config()
        picture = self.tree/'builds/x-1/after.png'
        picture.parent.mkdir(parents=True)
        picture.write_bytes(b'\x89PNG\r\n\x1a\nafter')
        self.git(self.tree, 'add', '.')
        self.git(self.tree, 'commit', '-qm', 'picture')
        self.assertIn('builds/x-1/after.png', self.publish(2))
        self.git(self.tree, 'rm', '-q', 'builds/x-1/after.png')
        self.git(self.tree, 'commit', '-qm', 'remove picture')
        self.assertIn('builds/x-1/after.png', self.publish(2))
        self.assert_no_remote_pictures()

    def test_local_pictures_stay_out_of_records(self):
        self.docket_config()
        self.png('builds/x-1/badge/blue.png')
        self.assertNotIn('.png', self.cli('records', '--list'))
        self.env['NO_PR'] = 'yes'
        self.cli(*RECORDS)
        self.assertIn('builds/x-1/report.md', self.remote_files()[1])
        self.assert_no_remote_pictures()

    def test_pictures_unchanged_without_committed_setting(self):
        for name in ('uncommitted', 'false', 'other table', 'branch only'):
            with self.subTest(name=name):
                self.setUp()
                self.pictures()
                if name == 'uncommitted':
                    (self.repo/'docket.toml').write_text('local_design_pictures = true\n')
                elif name == 'false':
                    self.docket_config('local_design_pictures = false\n')
                elif name == 'other table':
                    self.docket_config('[demo]\nlocal_design_pictures = true\n')
                else:
                    (self.tree/'docket.toml').write_text('local_design_pictures = true\n')
                    self.git(self.tree, 'add', '.')
                    self.git(self.tree, 'commit', '-qm', 'setting')
                self.publish()
                pin = self.git(self.remote, 'rev-parse', 'pr-assets')
                self.assertIn(f'/blob/{pin}/x-1/badge/after.png', (self.root/'body').read_text())

    def test_unreadable_picture_setting_stops_before_push(self):
        self.pictures()
        refs = self.remote_files()[0]
        for contents in ('local_design_pictures = "yes"\n', 'local_design_pictures = 1\n',
                         'local_design_pictures = true\nbroken\n'):
            with self.subTest(contents=contents):
                self.docket_config(contents)
                self.assertIn('docket.toml', self.publish(2))
                self.assertIn('docket.toml', self.cli('records', '--list', code=2))
                self.assertEqual(self.remote_files()[0], refs)

    def test_config_without_setting_may_use_other_toml(self):
        # The Python 3.9 reader rejects this valid TOML; the project has no picture setting.
        self.docket_config('ratio = 1.5\nwhen = 2026-12-24\n')
        self.pictures()
        self.publish()
        self.assertTrue(self.git(self.remote, 'rev-parse', 'pr-assets'))

    def test_picture_setting_changed_during_gate(self):
        self.pictures()
        change = ('cd "$HOME/demo" && echo "local_design_pictures = true" > docket.toml && git add docket.toml '
                  '&& git commit -qm setting')
        self.assertIn('picture setting changed', self.cli(*PUBLISH, '--gate', change, code=1))
        self.assert_no_remote_pictures()

    def test_assets_cannot_update_work_branch(self):
        self.use_branch('feat/x-1-demo')
        self.env['BRANCHES'] = '{"work_branch":"pr-assets","default_branch":"main"}'
        tip = self.git(self.repo, 'rev-parse', 'HEAD')
        self.git(self.repo, 'push', '-q', 'origin', 'HEAD:pr-assets')
        self.pictures()
        self.assertIn('pr-assets', self.publish(2))
        self.assertEqual(self.git(self.remote, 'rev-parse', 'pr-assets'), tip)

    def test_specified_manifest(self):
        line = 'Specified: the owner described the look'
        self.env['SPECIFIED'] = 'x-1'
        with (self.docs/'loop.md').open('a') as record:
            print('- Design:', line, file=record)
        base = self.git(self.repo, 'rev-parse', 'HEAD')
        self.git(self.tree, 'commit', '--allow-empty', '-qm', 'move title')
        head = self.git(self.tree, 'rev-parse', 'HEAD')
        summary = f'Tickets: x-1\nDesign: {line}\nVisual change: x-1/title: Move left'
        body = self.body.read_text().replace('Demo', summary).replace('Tests', f'Captured: {base} {head}')
        self.body.write_text(body)
        self.assertIn('manifest', self.publish(2))
        manifest, rows = self.pictures()
        manifest.write_text(json.dumps([dict(rows[0], change='x-1/title')]))
        self.body.write_text(body.replace('Visual change:', 'Description:'))
        self.assertIn('Visual change:', self.publish(2))
        self.body.write_text(body)
        self.assertIn(URL, self.publish())
        self.assertIn('| x-1/title | ![](', (self.root/'body').read_text())
        self.assertNotIn('docket question show', self.calls.read_text())

    def test_specified_needs_evidence_for_each_ticket(self):
        line = 'Specified: the owner described the look'
        self.env['SPECIFIED'] = 'x-1 x-2'
        with (self.docs/'loop.md').open('a') as record:
            print(f'- Tickets: x-1 x-2\n- Design: {line}\n- Design: {line}', file=record)
        base = self.git(self.repo, 'rev-parse', 'HEAD')
        summary = f'Tickets: x-1 x-2\nDesign: {line}\nDesign: {line}\nVisual change: x-1/badge: Blue'
        self.body.write_text(self.body.read_text().replace('Demo', summary).replace('Tests', f'Captured: {base} {base}'))
        manifest, rows = self.pictures()
        manifest.write_text(json.dumps(rows[:1]))
        self.assertIn('x-2: need a Before/After row', self.publish(2))

    def test_design_manifest_checks_selected_changes(self):
        _, _, body, _, table = self.design_body(self.git(self.repo, 'rev-parse', 'HEAD'))
        self.body.write_text(body.replace(table, ''))
        manifest, rows = self.pictures()
        rows[1]['before'] = 'before.png'
        manifest.write_text(json.dumps(rows[:1]))
        self.assertIn('missing Before/After', self.publish(2))
        manifest.write_text(json.dumps(rows))
        self.cli(*PUBLISH, '--gate', 'false', code=1)
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'pr-assets'))
        self.publish()
        self.assertIn(self.git(self.remote, 'rev-parse', 'pr-assets'), (self.root/'body').read_text())

    def test_design_publish_merges_work_and_adds_documents_once(self):
        base = self.work_branch()
        (self.tree/'code').write_text('new')
        _, head, body, _, _ = self.design_body(base)
        self.body.write_text(body)
        self.report.write_text('final report')
        self.assertIn(URL, self.publish())
        self.assertEqual(self.git(self.remote, 'rev-parse', 'feat/x-1-demo~2'), head)
        self.assertEqual(self.git(self.remote, 'rev-parse', 'feat/x-1-demo~1^2'), base)
        self.assertEqual(self.git(self.remote, 'show', 'feat/x-1-demo:builds/x-1/report.md'), 'final report')
        # Docket's window requires Captured to name the pull request's actual head.
        final = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        self.assertEqual((self.root/'body').read_text(), body.replace(head, final))
        self.assertEqual(self.body.read_text(), body)
        self.assertFalse((self.root/'checked').exists())

    def test_design_publish_asks_docket_to_check_the_posted_body(self):
        base = self.work_branch()
        _, head, body, _, _ = self.design_body(base)
        self.body.write_text(body)
        self.report.write_text('final report')
        gap = dict(subject='x-1/badge', item='Captured', reason='stale or duplicate')
        self.env.update(CHECK_BODY=json.dumps(dict(version=1, complete=False, gaps=[gap])), CHECK_BODY_EXIT='1')
        failure = self.publish(1)
        self.assertIn('x-1/badge: Captured: stale or duplicate', failure)
        self.assertEqual(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'), '')
        self.assertFalse((self.root/'body').exists())
        for reply, code in (('{"version":1,"complete":true,"gaps":[]}', '1'), ('', '0'),
                            ('{"version":2,"complete":true,"gaps":[]}', '0')):
            self.env.update(CHECK_BODY=reply, CHECK_BODY_EXIT=code)
            self.assertIn('docket pull check-body', self.publish(1))
        self.env.update(CHECK_BODY='{"version":1,"complete":true,"gaps":[]}', CHECK_BODY_EXIT='0')
        self.assertIn(URL, self.publish())
        final = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        posted = body.replace(head, final)
        self.assertEqual((self.root/'checked').read_text(), f'{base} {final} x-1 --json\n{posted}')
        self.assertEqual((self.root/'body').read_text(), posted)

    def test_design_retry_after_documents(self):
        base = self.work_branch()
        _, _, body, _, _ = self.design_body(base)
        self.body.write_text(body)
        self.report.write_text('final report')
        self.assertIn('failed at gates', self.cli(*PUBLISH, '--gate', 'exit 9', code=1))
        final = self.git(self.tree, 'rev-parse', 'HEAD')
        self.assertIn(URL, self.publish())
        self.assertEqual(self.git(self.remote, 'rev-parse', 'feat/x-1-demo'), final)

    def test_design_merge_changes_product_requires_recapture(self):
        (self.repo/'code').write_text('changed on main')
        self.git(self.repo, 'commit', '-qam', 'change product')
        self.git(self.repo, 'push', '-q', 'origin', 'main')
        base = self.git(self.repo, 'rev-parse', 'HEAD')
        _, head, body, _, _ = self.design_body(base)
        self.body.write_text(body)
        self.report.write_text('final report')
        failure = self.cli(*PUBLISH, '--gate', 'exit 9', code=1)
        final = self.git(self.tree, 'rev-parse', 'HEAD')
        self.assertIn(f'Captured: {base} {final}', failure)
        self.assertIn('recapture', failure)
        self.assertEqual(self.git(self.remote, 'branch', '--list', 'feat/demo'), '')
        self.assertIn(f'Captured: {base} {final}', self.publish(2))
        self.body.write_text(body.replace(head, final))
        self.assertIn(URL, self.publish())

    def test_design_publish(self):
        base = self.git(self.repo, 'rev-parse', 'HEAD')
        question, head, body, summary, table = self.design_body(base)
        for bad in [body.replace(field, '') for field in summary.splitlines()] + [
                body.replace(table, '```\n' + table + '\n```'), body.replace(table, '<!--\n' + table + '\n-->'),
                body.replace(table, '### Not verified\n' + table), body.replace(head, base),
                body.replace('Visual change:', '> Visual change:'), body.replace('Design:', 'Design:\nDesign:'),
                body.replace('text/new.png', 'text/plan.png'), body.replace('![]', '[]', 1),
                body.replace('test/demo', 'other/demo'), body.replace('Tickets:', 'Tickets: x-1\nTickets:'),
                body.replace(table, table.rsplit('\n', 1)[0])]:
            with self.subTest(body=bad):
                self.body.write_text(bad)
                self.publish(2)
        last = table.splitlines()[-1]
        for bad, rule in [
                (body.replace(last, '~~~~markdown\n~~~\n' + last + '\n~~~~'), 'Before/After'),
                (body.replace(last, last + ' extra |'), 'three cells'),
                (body.replace(last, last.rsplit(' | ![]', 1)[0] + ' |'), 'three cells'),
                (body.replace('Tickets:', ' Tickets:'), 'Tickets:'),
                (body.replace('Design:', '- Design:'), 'Design:'),
                (body.replace('Design:', '> Example\nDesign:'), 'Design:'),
                (body.replace('Design:', '### Example\nDesign:'), 'Design:'),
                (body.replace('|---|---|---|', '|---|---|'), 'three cells'),
                (body.replace(table, '```md\n' + table), 'close the code fence'),
                (body.replace('Visual change:', '  Visual change:'), 'Visual change:'),
                (body.replace('Captured:', '    Captured:'), 'Captured:'),
                (body.replace('![]', '![one](x) ![]', 1), 'one image')]:
            with self.subTest(rule=rule, bad=bad):
                self.body.write_text(bad)
                self.assertIn(rule, self.publish(2))
        self.body.write_text(body)
        self.env['DESIGN'] = json.dumps(dict(question, design_approved=False))
        self.assertIn('pictured option', self.publish(2))
        self.assertNotIn('gh pr create', self.calls.read_text())
        self.env['DESIGN'] = json.dumps(question)
        self.assertIn('pictured option', self.cli(*PUBLISH, '--gate', 'touch "$HOME/reopened"', code=1))
        (self.root/'reopened').unlink()
        self.assertIn('pr.md changed', self.cli(*PUBLISH, '--gate', 'echo changed >> "$HOME/demo/builds/x-1/pr.md"', code=1))
        self.assertEqual(self.git(self.remote, 'branch', '--list', 'feat/demo'), '')
        self.body.write_text(body)
        self.assertIn(URL, self.publish())
        final = self.git(self.remote, 'rev-parse', 'feat/demo')
        self.assertEqual((self.root/'body').read_text(), body.replace(head, final))

    def test_named_design_publish(self):
        proposal = 'e' * 64
        line = f'x-1 x-q-1 {proposal} Red'
        with (self.docs/'loop.md').open('a') as record:
            print('- Design:', line, file=record)
        report = self.tree/'builds/x-1/report.md'
        report.parent.mkdir(parents=True)
        report.write_bytes(self.report.read_bytes())
        self.git(self.tree, 'add', '.')
        self.git(self.tree, 'commit', '-qm', 'report')
        base = self.git(self.repo, 'rev-parse', 'HEAD')
        head = self.git(self.tree, 'rev-parse', 'HEAD')
        assets = f'https://github.com/test/demo/blob/{HEAD}/x-1/badge'
        old, blue, red, before, after = (f'{assets}/{name}.png?raw=true' for name in
                                         ('old', 'blue', 'red', 'base', 'head'))
        body = (f'## Summary\nTickets: x-1\nDesign: {line}\nVisual change: x-1/badge: Colour\n'
                f'## Evidence\nCaptured: {base} {head}\n\n| Change | Before | After |\n|---|---|---|\n'
                f'| x-1/badge | ![]({before}) | ![]({after}) |\n## Merge Danger\nLow\n{FOOTER}\n')
        self.body.write_text(body)
        options = {'Blue': {'badge': {'before': old, 'after': blue}}, 'Red': {'badge': {'after': red}},
                   'Neither': {}}
        question = dict(id='x-q-1', ticket='x-1', kind='design', status='answered', proposal=proposal,
                        answer={'pick': ['Red']}, approved_option='Red', design_approved=True,
                        options=list(options), design_options=options, evidence=[old, blue, red])
        for bad in [{'before': old}, {'after': blue, 'extra': old}, {'after': 1}, {'after': ''},
                    {'before': None, 'after': blue}, {'before': '', 'after': blue}, [blue]]:
            with self.subTest(bad=bad):
                invalid = dict(options, Blue={'badge': bad})
                self.env['DESIGN'] = json.dumps(dict(question, design_options=invalid))
                self.assertIn('invalid change or images', self.publish(2))
        self.env['DESIGN'] = json.dumps(dict(question, design_options=dict(options, Red={})))
        self.assertIn('missing selected changes', self.publish(2))
        self.env['DESIGN'] = json.dumps(question)
        for mockup in (old, blue, red):
            with self.subTest(mockup=mockup):
                self.body.write_text(body.replace(after, mockup))
                self.assertIn('use new pr-assets captures', self.publish(2))
        self.body.write_text(body)
        self.assertIn(URL, self.publish())

    def test_design_loop(self):
        with (self.docs/'loop.md').open('a') as record:
            print('- Design: Approved: x-q-1', file=record)
        self.assertIn('TICKET QUESTION PROPOSAL OPTION', self.publish(2))

    def test_design_legacy(self):
        self.assertIn('warning: no Design', self.publish())

    def test_refused_documents_commit_is_retryable(self):
        report = self.tree / 'builds/x-1/report.md'
        report.parent.mkdir(parents=True)
        report.write_text('previous')
        self.git(self.tree, 'add', '.')
        self.git(self.tree, 'commit', '-qm', 'previous report')
        runtime = self.tree / '.pi/session'
        runtime.parent.mkdir()
        runtime.write_text('keep')
        before = self.git(self.tree, 'status', '--short')
        hook = self.repo / '.git/hooks/pre-commit'
        hook.write_text('#!/bin/sh\nif git diff --cached --name-only | grep -qx builds/x-1/pr.md; then\n'
                        '  echo "refused pr.md" >&2; exit 1\nfi\n')
        hook.chmod(0o755)
        self.assertIn('refused pr.md', self.publish(1))
        hook.unlink()
        after = self.git(self.tree, 'status', '--short')
        with self.subTest('clean'):
            self.assertEqual(after, before)
            self.assertEqual(report.read_text(), 'previous')
            self.assertEqual(runtime.read_text(), 'keep')
        self.publish()
        self.assertEqual(report.read_text(), 'tested')

    def test_publish_ignores_unrelated_records(self):
        self.work_branch()
        other = self.repo/'builds/x-2'
        other.mkdir()
        (other/'report.md').symlink_to(self.report)
        (self.repo/'tickets').mkdir()
        (self.repo/'tickets/x-2.md').write_text('---\nstatus: closed\n---\n')
        self.publish()
        self.assertNotIn('x-2', self.git(self.remote, 'ls-tree', '-r', 'feat/x-1-demo'))

    def test_publish_refuses_own_symlink(self):
        (self.docs/'report-2.md').symlink_to(self.report)
        self.assertIn('unsafe path', self.publish(code=1))

    def test_publish_new_epic(self):
        self.use_real_documents()
        self.env['LEGACY_LOOP'] = '1'
        tickets = self.repo/'tickets'
        fixture = next(tickets.glob('*.md'))
        template = fixture.read_text().replace(f'id: {fixture.stem}', 'id: x-1')
        specs = self.repo/'docs/specs'
        specs.mkdir(parents=True)
        (specs/'child.md').write_text('spec')
        (specs/'child.design.md').write_text('design')
        (tickets/'x-1.md').write_text(template.replace('parent: null', 'parent: x-2') + '\nSee docs/specs/child.md\n')
        epic = template.replace('id: x-1', 'id: x-2').replace('type: task', 'type: epic')
        (tickets/'x-2.md').write_text(epic)
        hook = self.repo/'.git/hooks/pre-commit'
        hook.write_text('#!/bin/sh\nexec docket check --all\n')
        hook.chmod(0o755)
        out = self.publish()
        self.assertEqual(out.count('Carrying parent ticket: x-2'), 1)
        self.assertEqual((self.tree/'tickets/x-2.md').read_text(), epic)
        self.assertEqual((self.tree/'docs/specs/child.md').read_text(), 'spec')
        self.assertEqual((self.tree/'docs/specs/child.design.md').read_text(), 'design')

    def test_publish_siblings_share_ancestors_and_specs(self):
        self.work_branch()
        tickets = self.repo/'tickets'
        tickets.mkdir()
        specs = self.repo/'docs/specs'
        specs.mkdir(parents=True)
        (specs/'demo.md').write_text(f'build at {self.tree}')
        (specs/'demo.design.md').write_text('pack')
        (specs/'private.md').write_text('draft')
        (tickets/'x-3.md').write_text('---\nparent: null\n---\nSee `docs/specs/demo.md`.')
        parent = tickets/'x-2.md'
        parent.write_text('---\nparent: x-3\n---\noriginal')
        child = '---\nparent: x-2\n---\n'
        (tickets/'x-4.md').write_text(child)
        first = self.repo/'builds/x-4'
        first.mkdir()
        self.use_branch('feat/x-4-demo')
        for file in self.docs.iterdir():
            (first/file.name).write_text(file.read_text().replace('x-1', 'x-4'))
        out = self.cli('publish', 'x-4', '--title', 'First', '--gate', 'true')
        for name in ('x-2', 'x-3'):
            self.assertEqual(out.count(f'Carrying parent ticket: {name}'), 1)
        for name in ('demo.md', 'demo.design.md'):
            self.assertEqual(out.count(f'Carrying spec: docs/specs/{name}'), 1)
        self.assertEqual((self.tree/'docs/specs/demo.md').read_text(), 'build at ~/build')
        self.assertEqual((self.tree/'docs/specs/demo.design.md').read_text(), 'pack')
        self.assertFalse((self.tree/'docs/specs/private.md').exists())

        self.git(self.remote, 'update-ref', 'refs/heads/work', 'feat/x-4-demo')
        self.use_branch('feat/x-1-demo')
        parent.write_text('---\nparent: x-3\n---\nedited')
        (specs/'demo.md').write_text('edited')
        (tickets/'x-1.md').write_text(child + 'See docs/specs/demo.md')
        out = self.publish()
        self.assertNotIn('Carrying parent ticket:', out)
        self.assertNotIn('Carrying spec:', out)
        self.assertTrue((self.tree/'tickets/x-2.md').read_text().endswith('original'))
        self.assertEqual((self.tree/'docs/specs/demo.md').read_text(), 'build at ~/build')

    def test_concurrent_publish_leaves_reserved_tickets(self):
        import time
        for ticket, name in [('x-2', 'carrier'), ('x-4', 'other')]:
            docs = self.repo/'builds'/ticket
            docs.mkdir()
            self.git(self.repo, 'worktree', 'add', '-qb', f'feat/{name}', self.root/name)
            for file in self.docs.iterdir():
                text = file.read_text().replace('x-1', ticket).replace('feat/demo', f'feat/{name}')
                (docs/file.name).write_text(text.replace(str(self.tree), str(self.root/name)))
        (self.repo/'tickets').mkdir()
        (self.repo/'tickets/x-3.md').write_text('---\nstatus: closed\n---\n')
        pending = self.repo/'.git/dispatch-closed'
        pending.write_text('x-3\n')
        hook = self.remote/'hooks/post-receive'
        hook.write_text('#!/bin/sh\ncp "$HOME/demo/.git/dispatch-closed" "$HOME/at-push"\n')
        hook.chmod(0o755)
        cmd = [sys.executable, '-S', SCRIPT, 'publish', 'x-2', '--title', 'Carrier',
               '--gate', 'touch "$HOME/entered"; read go']
        with subprocess.Popen(cmd, cwd=self.repo, env=self.env, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) as first:
            try:
                deadline = time.monotonic() + 10
                while not (self.root/'entered').exists():
                    self.assertIsNone(first.poll())
                    self.assertLess(time.monotonic(), deadline)
                    time.sleep(.02)
                second = self.cli('publish', 'x-4', '--title', 'Other', '--gate', 'true')
                notice = 'Closed tickets: left for a later publish (another publish holds the list)'
                self.assertEqual(second.splitlines().count(notice), 1)
                self.assertNotIn('waiting for closed tickets', second)
                self.assertNotIn('Carrying closed ticket', second)
                self.assertEqual(pending.read_text(), 'x-3\n')
                self.build_without_pr()
                self.cli(*RETIRE)
                self.assertEqual(pending.read_text(), 'x-3\nx-1\n')
            finally:
                out, _ = first.communicate('go\n', timeout=10)
            self.assertEqual(first.returncode, 0, out)
        self.assertIn('Carrying closed ticket: x-3', out)
        self.assertEqual(self.calls.read_text().count('gh pr create '), 2)
        self.assertTrue(self.git(self.remote, 'ls-tree', 'feat/carrier', '--', 'tickets/x-3.md'))
        self.assertFalse(self.git(self.remote, 'ls-tree', 'feat/other', '--', 'tickets/x-3.md'))
        self.assertEqual((self.root/'at-push').read_text(), 'x-3\nx-1\n')
        self.assertEqual(pending.read_text(), 'x-1\n')

    def test_publish_carries_pending_once(self):
        self.work_branch()
        (self.repo/'tickets').mkdir()
        (self.repo/'tickets/x-3.md').write_text('---\nstatus: closed\n---\n')
        pending = self.repo/'.git/dispatch-closed'
        pending.write_text('x-3\n')
        hook = self.remote/'hooks/pre-receive'
        hook.write_text('#!/bin/sh\nexit 1\n')
        hook.chmod(0o755)
        self.assertIn('failed at push', self.publish(code=1))
        self.assertEqual(pending.read_text(), 'x-3\n')
        hook.unlink()
        self.assertIn('Carrying closed ticket: x-3', self.publish())
        self.assertEqual(pending.read_text(), '')
        self.assertNotIn('Carrying closed ticket', self.publish())
        self.git(self.remote, 'update-ref', 'refs/heads/work', 'feat/x-1-demo')
        pending.write_text('x-3\n')
        self.assertNotIn('Carrying closed ticket', self.publish())
        self.assertEqual(pending.read_text(), '')

    def test_local_records_stay_in_main(self):
        base = self.closeout_config('local_records = true\n')
        self.git(self.tree, 'merge', '--ff-only', base)
        for checkout in (self.tree, self.repo):
            (checkout/'.agents/closeout.toml').write_text('local_records = false\n')
        (self.tree/'code').write_text('feature')
        self.git(self.tree, 'commit', '-qam', 'branch cannot opt out')
        tip = self.git(self.tree, 'rev-parse', 'HEAD')
        tickets = self.repo/'tickets'
        tickets.mkdir()
        (tickets/'x-1.md').write_text('---\nparent: x-2\n---\ndocs/specs/demo.md')
        (tickets/'x-2.md').write_text('parent')
        (tickets/'x-3.md').write_text('closed')
        specs = self.repo/'docs/specs'
        specs.mkdir(parents=True)
        (specs/'demo.md').write_text('private spec')
        (self.docs/'brief.md').write_text('private brief')
        pending = self.repo/'.git/dispatch-closed'
        pending.write_text('x-3\nx-4\n')
        self.assertIn(URL, self.cli(*PUBLISH, '--gate', 'test "$(cat code)" = feature'))
        self.assertEqual(self.git(self.remote, 'rev-parse', 'feat/demo'), tip)
        self.assertEqual(self.git(self.remote, 'ls-tree', '-r', '--name-only', 'feat/demo').splitlines(),
                         ['.agents/closeout.toml', 'code'])
        self.assertEqual(pending.read_text(), 'x-3\nx-4\n')
        self.assertEqual((self.root/'body').read_text(), self.body.read_text())
        receipt = json.loads((self.docs/'gates.json').read_text())
        self.assertEqual((receipt['base'], receipt['tip'], receipt['gates'][0]['exit']), (base, tip, 0))
        self.assertEqual(json.loads((self.root/'holds').read_text())['x-1']['waits_on'], URL)
        self.env['PRS'] = json.dumps([OPEN])
        self.body.write_text(self.body.read_text().replace('Demo', 'Corrected'))
        self.cli(*PUBLISH, '--gate', 'test ! -e builds')
        self.assertEqual((self.root/'body').read_text(), self.body.read_text())
        self.assertEqual(self.git(self.remote, 'rev-parse', 'feat/demo'), tip)
        self.assertEqual(pending.read_text(), 'x-3\nx-4\n')

    def test_local_records_refuse_records_pr(self):
        self.closeout_config('local_records = true\n')
        before = self.git(self.repo, 'show-ref')
        self.assertIn('records are local', self.cli(*RECORDS, code=2))
        listing = self.cli('records', '--list')
        self.assertIn('records are local', listing)
        self.assertIn('builds/x-1/report.md', listing)
        self.assertNotIn('gh pr', self.calls.read_text())
        self.assertEqual(self.git(self.repo, 'show-ref'), before)
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'chore/*'))

    def test_local_records_visual_evidence(self):
        base = self.closeout_config('local_records = true\n')
        self.git(self.tree, 'merge', '--ff-only', base)
        self.git(self.tree, 'commit', '-qm', 'title change', '--allow-empty')
        head = self.git(self.tree, 'rev-parse', 'HEAD')
        design = 'Specified: the owner described the look'
        self.env.update(SPECIFIED='x-1', CHECK_BODY='{"version":1,"complete":false,"gaps":[]}')
        with (self.docs/'loop.md').open('a') as loop:
            print('- Design:', design, file=loop)
        summary = f'Tickets: x-1\nDesign: {design}\nVisual change: x-1/title: Move left'
        self.body.write_text(self.body.read_text().replace('Demo', summary).replace('Tests', f'Captured: {base} {head}'))
        manifest, rows = self.pictures()
        manifest.write_text(json.dumps([dict(rows[0], change='x-1/title')]))
        self.assertIn('check-body', self.cli(*PUBLISH, '--gate', 'true', code=1))
        self.assertEqual(self.git(self.remote, 'branch', '--format=%(refname:short)'), 'main')
        self.env['CHECK_BODY'] = '{"version":1,"complete":true,"gaps":[]}'
        self.assertIn(URL, self.cli(*PUBLISH, '--gate', 'true'))
        self.assertEqual(self.git(self.remote, 'rev-parse', 'feat/demo'), head)
        pin = self.git(self.remote, 'rev-parse', 'pr-assets')
        posted = (self.root/'body').read_text()
        self.assertIn(f'test/demo/blob/{pin}/x-1/title/after.png', posted)
        self.assertEqual((self.root/'checked').read_text(), f'{base} {head} x-1 --json\n{posted}')

    def test_default_records_with_install_config(self):
        self.closeout_config('target = "demo"\ninstall = "true"\n')
        self.publish()
        self.assertEqual(self.git(self.remote, 'show', 'feat/demo:builds/x-1/report.md'), 'tested')
        self.closeout_config('local_records = false\n')
        self.report.write_text('retested')
        self.publish()
        self.assertEqual(self.git(self.remote, 'show', 'feat/demo:builds/x-1/report.md'), 'retested')

    def test_work_branch_checkout_publish_and_records(self):
        self.use_branch('feat/x-1-demo')
        prod_base = self.git(self.repo, 'rev-parse', 'main')
        self.git(self.remote, 'branch', '-m', 'main', 'production')
        self.git(self.remote, 'symbolic-ref', 'HEAD', 'refs/heads/production')
        self.git(self.repo, 'branch', '-m', 'main', 'production')
        self.git(self.repo, 'fetch', '-q', '--prune', 'origin')
        self.git(self.repo, 'branch', '-u', 'origin/production', 'production')
        self.git(self.repo, 'remote', 'set-head', 'origin', 'production')
        self.env['BRANCHES'] = '{"default_branch":"production","work_branch":"staging"}'
        self.git(self.repo, 'switch', '-qc', 'staging', prod_base)
        self.git(self.repo, 'commit', '-qm', 'staging commit', '--allow-empty')
        self.git(self.repo, 'push', '-q', 'origin', 'staging')
        staging_tip = self.git(self.repo, 'rev-parse', 'origin/staging')
        self.git(self.tree, 'merge', '--ff-only', staging_tip)
        self.assertIn(URL, self.publish())
        self.assertIn('--base staging', self.calls.read_text())
        self.assertEqual(self.git(self.remote, 'rev-parse', 'production'), prod_base)
        self.assertEqual(self.git(self.repo, 'branch', '--show-current'), 'staging')
        head = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        self.env['PRS'] = json.dumps([dict(OPEN, headRefName='feat/x-1-demo', baseRefName='staging', headRefOid=head,
                                           statusCheckRollup=[{'status': 'COMPLETED', 'conclusion': 'SUCCESS'}])])
        self.env['RECORD'] = json.dumps(dict(version=1, pull=URL, head=head, approved=True,
                                             reason='owner_approved'))
        self.assertIn('gh pr merge', self.cli('approved', 'x-1'))
        self.env['PRS'] = '[]'
        self.assertIn(URL, self.cli(*RECORDS))
        self.assertEqual(self.git(self.remote, 'rev-parse', 'production'), prod_base)

    def test_invalid_closeout_config(self):
        before = self.git(self.tree, 'rev-parse', 'HEAD')
        self.pictures()
        for data in ('unknown = true', 'local_records = 1', 'local_records = "true"',
                     'local_records =', 'target = "demo"', 'install = "true"'):
            with self.subTest(data=data):
                self.closeout_config(data)
                self.assertIn('closeout.toml', self.publish(2))
                self.assertIn('closeout.toml', self.cli(*RECORDS, code=2))
        config = self.repo/'.agents/closeout.toml'
        config.write_bytes(b'# invalid UTF-8 \xff')
        self.git(self.repo, 'commit', '-qam', 'invalid encoding')
        self.git(self.repo, 'push', '-q', 'origin', 'main')
        self.assertIn('closeout.toml', self.publish(2))
        config.unlink()
        config.symlink_to('../code')
        self.git(self.repo, 'commit', '-qam', 'symlink')
        self.git(self.repo, 'push', '-q', 'origin', 'main')
        self.assertIn('regular file', self.publish(2))
        self.assertEqual(self.git(self.tree, 'rev-parse', 'HEAD'), before)
        self.assertEqual(self.git(self.remote, 'branch', '--format=%(refname:short)'), 'main')
        self.assertNotIn('gh pr', self.calls.read_text())

    def test_closeout_policy_changed_during_gates(self):
        self.closeout_config('local_records = true')
        gate = ('cd "$HOME/demo"; echo "unknown = true" > .agents/closeout.toml; '
                'git commit -qm "change policy" .agents/closeout.toml')
        self.assertIn('closeout.toml', self.cli(*PUBLISH, '--gate', gate, code=1))
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/demo'))
        self.assertNotIn('gh pr', self.calls.read_text())

    def test_records_ride_publish_and_sync(self):
        tickets = self.repo/'tickets'
        tickets.mkdir()
        current = tickets/'x-1.md'
        current.write_text(f'---\nstatus: in_progress\n---\n{self.tree}\n')
        closed = tickets/'x-3.md'
        closed.write_text('---\nstatus: closed\n---\nretired\n')
        (tickets/'x-2.md').write_text('---\nstatus: open\n---\n')
        (self.docs/'brief.md').write_text(f'work at {self.tree}')
        (self.docs/'gate-fail-1.log').write_text('private')
        (self.repo/'.git/dispatch-closed').write_text('x-3\n')
        self.assertIn('Carrying closed ticket: x-3', self.publish())
        self.assertIn(str(self.tree), current.read_text())
        self.assertEqual(self.git(self.remote, 'show', 'feat/demo:builds/x-1/brief.md'), 'work at ~/build')
        self.assertTrue(self.git(self.remote, 'show', 'feat/demo:tickets/x-1.md').endswith('~/build'))
        self.assertEqual(self.git(self.remote, 'show', 'feat/demo:tickets/x-3.md'), closed.read_text().strip())
        self.assertFalse((self.tree/'tickets/x-2.md').exists())
        self.assertFalse((self.tree/'builds/x-1/gate-fail-1.log').exists())
        (tickets/'x-2.md').unlink()
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        out = subprocess.check_output([sys.executable, SCRIPT.with_name('sync-main.py'), '.'],
                                      cwd=self.repo, env=self.env, text=True)
        self.assertNotIn('kept ', out)
        self.assertIn('~/build', current.read_text())
        self.assertEqual(self.git(self.repo, 'diff', '--name-only'), '')
        self.cli(*RETIRE)

    def test_publish(self):
        (self.tree/'.pi').mkdir()
        (self.tree/'.pi/log').touch()
        nested = self.tree/'skills/dispatch/.pi/jev-lens.log'
        nested.parent.mkdir(parents=True)
        nested.touch()
        (self.repo/'code').write_text('new')
        self.git(self.repo, 'commit', '-qam', 'update')
        self.git(self.repo, 'push', '-q', 'origin', 'main')
        self.assertIn(URL, self.publish())
        self.assertEqual(self.git(self.remote, 'ls-tree', '-r', '--name-only', 'feat/demo').splitlines(),
                         ['builds/x-1/loop.md', 'builds/x-1/pr.md', 'builds/x-1/report.md', 'code'])
        self.assertEqual(self.git(self.remote, 'show', 'feat/demo:code'), 'new')
        self.assertEqual(self.git(self.remote, 'log', '-1', '--format=%B', 'feat/demo'),
                         'docs(x-1): publish change documents')
        self.assertEqual(self.calls.read_text().count('gh pr create'), 1)
        self.assertEqual((self.root/'body').read_bytes(), self.body.read_bytes())
        self.assertTrue((self.tree/'.pi/log').exists())
        self.assertTrue(nested.exists())
        self.assertFalse(any(line.startswith('docket ') and not line.startswith(('docket doc path ', 'docket doc show loop ',
                                                                 'docket check --all', 'docket guard paths --json',
                                                                 'docket show x-1 --json',
                                                                 'docket hold --list --json', 'docket hold x-1 --reason '))
                             for line in self.calls.read_text().splitlines()))

    def require_conventional_commits(self):
        hook = self.repo/'.git/hooks/commit-msg'
        hook.parent.mkdir(exist_ok=True)
        hook.write_text('#!/bin/sh\nhead -1 "$1" > "$HOME/subject"\ngrep -Eq "^(chore|docs)\\(.+\\): " "$1"\n')
        hook.chmod(0o755)

    def test_conventional_merge(self):
        for cwd in (self.repo, self.tree):
            self.git(cwd, 'commit', '-q', '--allow-empty', '-m', cwd.name)
        self.git(self.repo, 'push', '-q', 'origin', 'main')
        self.require_conventional_commits()
        self.publish()
        self.assertEqual(self.git(self.tree, 'log', '--merges', '--format=%s'),
                         'chore(x-1): merge main into feat/demo')

    def test_corrected_body(self):
        self.prepare('--self')
        self.cli(*PUBLISH, '--gate', 'true')
        self.calls.write_text('')
        pr = dict(OPEN, body=self.body.read_text())
        self.env['PRS'] = json.dumps([pr])
        self.body.write_text(pr['body'].replace('Demo', 'Corrected'))
        self.cli(*PUBLISH, '--gate', 'true')
        self.assertEqual((self.root/'body').read_bytes(), self.body.read_bytes())
        self.assertEqual(self.git(self.remote, 'show', 'feat/demo:builds/x-1/pr.md'), self.body.read_text().strip())
        self.env['PRS'] = json.dumps([dict(pr, body='human edit on GitHub')])
        self.cli(*PUBLISH, '--gate', 'true')
        calls = self.calls.read_text()
        self.assertEqual(calls.count('gh pr edit'), 1)
        self.assertIn(f'gh pr edit {URL} --body-file {self.tree}/builds/x-1/pr.md', calls)
        self.assertNotIn('gh pr create', calls)

    def test_retry_after_body_commit(self):
        self.prepare('--self')
        self.cli(*PUBLISH, '--gate', 'true')
        self.env['PRS'] = json.dumps([OPEN])
        self.body.write_text(self.body.read_text().replace('Demo', 'Corrected'))
        self.cli(*PUBLISH, '--gate', 'false', code=1)
        self.cli(*PUBLISH, '--gate', 'true')
        self.assertEqual((self.root/'body').read_bytes(), self.body.read_bytes())

    def test_existing_pr(self):
        self.env['PRS'] = json.dumps([OPEN])
        self.assertIn(URL, self.publish())
        self.assertNotIn('create', self.calls.read_text())

    def test_failed_create_retries_only_verified_head(self):
        self.env['GH_FAIL'] = 'create'
        self.assertIn('forge unavailable', self.publish(1))
        del self.env['GH_FAIL']
        self.env['PRS'] = json.dumps([OPEN])
        self.env['VIEW'] = json.dumps(dict(OPEN, headRefOid=HEAD))
        self.assertIn('head', self.publish(1))
        self.assertNotRegex(self.calls.read_text(), r'gh pr edit|docket hold')
        del self.env['VIEW']
        self.assertIn(URL, self.publish())
        self.assertEqual(self.calls.read_text().count('gh pr create'), 1)
        self.assertEqual(self.calls.read_text().count('gh pr edit'), 1)
        self.assertEqual(json.loads((self.root/'holds').read_text())['x-1']['waits_on'], URL)

    def test_mismatched_pull_blocks_both_pushes(self):
        self.pictures()
        for rows in ([dict(OPEN, url=URL.replace('test/', 'parent/'))],
                     [dict(OPEN, headRefName='other')], [dict(OPEN, baseRefName='other')],
                     [dict(OPEN, isCrossRepository=True)], [OPEN, OPEN]):
            with self.subTest(rows=rows):
                self.env['PRS'] = json.dumps(rows)
                self.publish(1)
                self.assertEqual(self.git(self.remote, 'branch', '--format=%(refname:short)'), 'main')
        self.assertNotRegex(self.calls.read_text(), r'gh pr (create|edit)|docket hold')

    def launch(self, *args):
        p = subprocess.run([sys.executable, SCRIPT.with_name('launch.py'), *args], cwd=self.repo,
                           env=self.env, capture_output=True, text=True, timeout=10)
        self.assertEqual(p.returncode, 0, p.stderr)
        return p.stdout.strip()

    def prepare(self, *args):
        if '--self' in args and '--design' not in args:
            args = (*args, '--design', 'none')
        (self.docs/'loop.md').unlink()
        self.report.unlink()
        self.terms.write_text('[]')
        self.terminals[0]['turn'] = 1
        self.env.update(HC_TERMINAL_ID='t9', TERMS=json.dumps(self.terminals))
        body = self.body.read_bytes()
        self.body.unlink()
        result = self.launch('prepare', 'x-1', '--name', 'build', '--worktree', self.tree,
                             '--branch', self.git(self.tree, 'branch', '--show-current'),
                             '--model', 'openai-codex/gpt-6.3-astra', *args)
        self.body.write_bytes(body)
        return result

    def mockups(self):
        self.env.update(DESIGN='{}', NO_PR='yes')
        brief = Path(self.prepare())
        brief.write_text('## Design\nDesign round: mockups only\n')
        self.launch('start', 'x-1')
        (self.tree/'code').write_text('prototype')
        self.git(self.tree, 'commit', '-qam', 'throwaway')

    def test_round_from_unmerged_origin_with_origin_merge(self):
        self.git(self.repo, 'worktree', 'remove', self.tree)
        self.git(self.repo, 'branch', '-d', 'feat/demo')
        for branch in ('look', 'viewer'):
            self.git(self.repo, 'switch', '-qc', branch, 'main')
            self.git(self.repo, 'commit', '-qm', branch, '--allow-empty')
            self.git(self.repo, 'push', '-q', 'origin', branch)
        self.git(self.repo, 'switch', '-q', 'main')
        self.git(self.repo, 'worktree', 'add', '-qb', 'feat/demo', self.tree, 'origin/look')
        self.env.update(DESIGN='{}', NO_PR='yes')
        Path(self.prepare()).write_text('## Design\nDesign round: mockups only\n')
        self.launch('start', 'x-1')
        self.git(self.tree, 'merge', '-q', '--no-edit', 'origin/viewer')
        self.git(self.tree, 'commit', '-qm', 'prototype', '--allow-empty')

        assets = self.root/'assets'
        self.git(self.repo, 'worktree', 'add', '--quiet', '--detach', assets)
        self.git(assets, 'switch', '-q', '--orphan', 'pr-assets')
        folder = assets/'x-1/look'
        folder.mkdir(parents=True)
        (folder/'plan.png').write_bytes(b'\x89PNG\r\n\x1a\nplan')
        self.git(assets, 'add', '.')
        self.git(assets, 'commit', '-qm', 'mockups')
        self.git(assets, 'push', '-q', 'origin', 'pr-assets')
        pin = self.git(assets, 'rev-parse', 'HEAD')
        self.report.write_text(f'Image: https://github.com/test/demo/blob/{pin}/x-1/look/plan.png?raw=true\n')
        self.cli('retire', 'x-1', '--design-round')
        self.assertFalse(self.tree.exists())
        self.assertFalse(self.git(self.repo, 'branch', '--list', 'feat/demo'))

    def test_round_local_base_even_with_prototype_remote(self):
        self.git(self.tree, 'commit', '-qm', 'local base', '--allow-empty')
        base = self.git(self.tree, 'rev-parse', 'HEAD')
        self.mockups()
        for extra in ((), ('--discard-design-branch',)):
            refusal = self.cli('retire', 'x-1', '--design-round', *extra, code=2)
            self.assertIn(base, refusal)
            self.assertIn('--discard-design-branch', refusal)
            self.assertTrue(self.tree.exists())

        self.git(self.tree, 'push', '-q', 'origin', 'feat/demo')
        refusal = self.cli('retire', 'x-1', '--design-round', '--discard-design-branch', code=2)
        self.assertIn(base, refusal)

    def test_round_local_merge_parent(self):
        self.git(self.repo, 'switch', '-qc', 'private')
        self.git(self.repo, 'commit', '-qm', 'private work', '--allow-empty')
        private = self.git(self.repo, 'rev-parse', 'HEAD')
        self.git(self.repo, 'switch', '-q', 'main')
        self.git(self.repo, 'commit', '-qm', 'new base', '--allow-empty')
        self.git(self.repo, 'push', '-q', 'origin', 'main')
        self.git(self.tree, 'merge', '-q', '--ff-only', 'main')
        self.mockups()
        self.git(self.tree, 'merge', '-q', '--no-edit', 'private')
        refusal = self.cli('retire', 'x-1', '--design-round', '--discard-design-branch', code=2)
        self.assertIn(private, refusal)
        self.assertIn('--discard-design-branch', refusal)
        self.assertTrue(self.tree.exists())

    def test_round_fetch_failure(self):
        self.mockups()
        # Origin still advertises HEAD, but fetching this branch must fail.
        self.git(self.repo, 'config', 'remote.origin.fetch', 'refs/heads/missing:refs/remotes/origin/missing')
        refusal = self.cli('retire', 'x-1', '--design-round', '--discard-design-branch', code=2)
        self.assertIn('fetch', refusal)
        self.assertTrue(self.tree.exists())

    def test_round_never_publishes(self):
        self.mockups()
        self.report.write_text('ready')
        for text in (self.body.read_text(), ''):
            self.body.write_text(text)
            self.assertIn('a design round never publishes', self.publish(2))
        self.assertIn('design round', self.cli(*RETIRE, code=2))
        self.assertNotIn('gh pr', self.calls.read_text())

    def test_self_round_discard(self):
        self.env['DESIGN'] = '{}'
        self.prepare('--self', '--design', 'round')
        self.assertIn('a design round never publishes', self.publish(2))
        self.cli('retire', 'x-1', '--design-round', code=2)
        self.cli('retire', 'x-1', '--design-round', '--discard-design-branch')
        self.assertFalse(self.tree.exists())
        self.assertEqual(self.status.read_text(), 'open')

    def test_round_retire_cannot_delete_reused_branch(self):
        self.mockups()
        retire = ('retire', 'x-1', '--design-round', '--discard-design-branch')
        self.cli(*retire)
        self.git(self.repo, 'branch', 'feat/demo', 'HEAD')
        self.calls.write_text('')
        self.status.write_text('in_progress')
        self.cli(*retire, code=2)
        self.assertTrue(self.git(self.repo, 'branch', '--list', 'feat/demo'))

    def test_round_to_publish(self):
        self.env['GH_REPO'] = 'upstream/unrelated'
        self.mockups()
        retire = ('retire', 'x-1', '--design-round')
        asset = self.root/'assets'
        self.git(self.repo, 'worktree', 'add', '--quiet', '--detach', asset)
        self.git(asset, 'switch', '-q', '--orphan', 'pr-assets')
        folder = asset/'x-1/badge'
        folder.mkdir(parents=True)
        (folder/'plan.png').write_bytes(b'\x89PNG\r\n\x1a\nplan')
        self.git(asset, 'add', '.')
        self.git(asset, 'commit', '-qm', 'mockups')
        pin = self.git(asset, 'rev-parse', 'HEAD')
        url = f'https://github.com/test/demo/blob/{pin}/x-1/badge/plan.png?raw=true'
        self.report.write_text(f'Image: {url}\n')
        self.cli(*retire, code=2)  # local only
        self.git(asset, 'push', '-q', 'origin', 'pr-assets')
        for bad in ('', url.replace('demo', 'other'), url.replace(pin, HEAD),
                    url + '\nOther: ' + url.replace('plan', 'missing'),
                    url + '\nImage: ' + url.replace('plan', 'missing')):
            self.report.write_text(f'Image: {bad}\n')
            self.cli(*retire, code=2)
        self.report.write_text(f'Keep colour: badge\nImage: {url}\n')
        self.cli(*retire)
        self.assertFalse(self.tree.exists())
        self.assertEqual(json.loads(self.terms.read_text()), [])
        self.assertEqual(self.status.read_text(), 'open')
        self.assertNotIn('gh pr', self.calls.read_text())
        self.assertFalse(self.git(self.repo, 'branch', '--list', 'feat/demo'))

        proposal = 'e' * 64
        line = f'x-1 x-q-1 {proposal} Keep colour'
        self.env['DESIGN'] = json.dumps(dict(id='x-q-1', ticket='x-1', kind='design', status='answered',
            proposal=proposal, design_approved=True, approved_option='Keep colour', answer={'pick': ['Keep colour']},
            design_options={'Keep colour': {'badge': [url]}}))
        brief = Path(self.launch('prepare', 'x-1', '--name', 'build', '--branch', 'feat/demo', '--model', 'openai-codex/gpt-6.3-astra'))
        brief.write_text(f'## Design\n{line}\n')
        self.launch('start', 'x-1')
        self.assertEqual((self.tree/'code').read_text(), 'old')
        report = self.docs/'report-r2.md'
        report.write_text('implemented')
        dest = self.tree/report.relative_to(self.repo)
        dest.parent.mkdir(parents=True)
        dest.write_bytes(report.read_bytes())
        (self.tree/'code').write_text('approved')
        self.git(self.tree, 'add', '.')
        self.git(self.tree, 'commit', '-qm', 'implement pick')
        base = self.git(self.repo, 'rev-parse', 'HEAD')
        head = self.git(self.tree, 'rev-parse', 'HEAD')
        before, after = (url.replace('plan', name) for name in ('old', 'new'))
        self.body.write_text(f'## Summary\nTickets: x-1\nDesign: {line}\nVisual change: x-1/badge: Colour\n'
                             f'## Evidence\nCaptured: {base} {head}\n\n| Change | Before | After |\n|---|---|---|\n'
                             f'| x-1/badge | ![]({before}) | ![]({after}) |\n## Merge Danger\nLow\n{FOOTER}\n')
        self.assertIn(URL, self.cli(*PUBLISH, '--gate', 'test -f builds/x-1/report-r2.md'))

    def test_self_closeout(self):
        self.assertEqual(self.prepare('--self'), str(self.tree))
        self.calls.write_text('')
        self.assertIn('gate', self.cli(*PUBLISH, code=2))
        self.assertIn(URL, self.cli(*PUBLISH, '--gate', 'test -f builds/x-1/pr.md'))
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        self.cli(*RETIRE)
        self.assertEqual([line for line in self.calls.read_text().splitlines() if line.startswith('hc ')],
                         ['hc ls --all --label role=issue-chat --label ticket=x-1 --json'])
        self.assertFalse(self.tree.exists())
        self.assertEqual(self.status.read_text(), 'closed')

    def test_launch_to_closeout(self):
        brief = Path(self.prepare('--also', 'x-2'))
        self.report.write_text('tested')
        self.assertIn('missing Terminal in loop.md', self.publish(2))
        self.assertIn('refused at check_retire x-1: missing Terminal in loop.md', self.cli(*RETIRE, code=2))
        brief.write_text(NONVISUAL)
        self.launch('start', 'x-1')
        result = self.publish()
        self.assertIn(URL, result)
        self.assertNotIn('warning: no Design', result)
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        self.cli(*RETIRE)
        self.assertEqual(self.status.read_text(), 'closed')
        self.assertIn('docket close x-2 --reason verified', self.calls.read_text())

    def use_real_documents(self):
        self.env['DOCKET_PATH'] = os.environ['PATH']
        subprocess.check_output(['docket', 'init', '--prefix', 'x'], cwd=self.repo)
        proposal = '''## For you
Verify close-out with real docket documents.
## Why now
A fix round could publish the wrong report.
## Touches
Scratch checkout and local Git remote.
## Leaves alone
Live builds and published branches.
## How to check
Run test_fix_round and verify only the corrected report is published.
## Risk or cost
Temporary disk space for test repositories.
## Visual change
No'''
        subprocess.check_output(['docket', 'new', 'Fixture', '--body', proposal], cwd=self.repo)
        self.git(self.repo, 'add', 'docket.toml', 'tickets')
        self.git(self.repo, 'commit', '-qm', 'init docket')
        self.git(self.repo, 'push', '-q', 'origin', 'main')

    def use_real_documents_with_stray_notes(self):
        self.use_real_documents()
        self.env['LEGACY_LOOP'] = '1'
        (self.tree / 'NOTES.md').write_text('unrelated')
        self.git(self.tree, 'add', 'NOTES.md')
        self.git(self.tree, 'commit', '-qm', 'unrelated notes')

    def test_publish_ignores_unrelated_document_errors(self):
        self.use_real_documents_with_stray_notes()
        self.assertIn(URL, self.publish())
        self.assertEqual((self.tree / 'NOTES.md').read_text(), 'unrelated')

    def test_publish_defers_to_hook_on_unexpected_check_output(self):
        self.env['CHECK_ALL'] = '{"valid":false,"errors":[{"file":"builds/x-1/pr.md"}]}'
        self.assertIn('skipping document pre-check', self.publish())

    def test_publish_checks_copied_paths_before_staging(self):
        self.use_real_documents_with_stray_notes()
        (self.docs / 'report-r1.md').write_text('bad path')
        out = self.publish(1)
        self.assertIn('builds/x-1/report-r1.md: not a document layout path', out)
        self.assertIn('docket doc path report x-1 --next', out)
        self.assertNotIn('NOTES.md', out)
        self.assertEqual(self.git(self.tree, 'status', '--short'), '')

    def test_publish_after_parked_round(self):
        self.use_real_documents()
        Path(self.prepare()).write_text(NONVISUAL)
        self.launch('start', 'x-1')
        self.report.write_text('obsolete')
        self.terms.write_text('[]')
        brief = Path(self.launch('round', 'x-1'))
        self.assertEqual(brief, self.docs/'brief-r2.md')
        brief.write_text(NONVISUAL)
        self.launch('start', 'x-1')
        (self.docs/'report-r2.md').write_text('verified')
        self.cli(*PUBLISH, '--gate', 'test -e builds/x-1/report.md')
        self.assertEqual(self.git(self.remote, 'show', 'feat/demo:builds/x-1/report-r2.md'), 'verified')

    def test_retire_rejects_invalid_docket_loop(self):
        self.env['LOOP'] = 'null'
        self.assertIn('invalid docket doc show', self.cli(*RETIRE, code=2))
        self.assertTrue(self.tree.exists())

    def test_fix_round(self):
        self.use_real_documents()
        brief = Path(self.prepare())
        brief.write_text(NONVISUAL)
        self.launch('start', 'x-1')
        self.report.write_text('obsolete')
        corrected = self.docs/'report-r2.md'
        corrected.write_text('verified')
        loop = self.docs/'loop.md'
        with loop.open('a') as record:
            record.write(f'- Report: {corrected}\n')
        # Only legacy docket permits an appended singleton override.
        self.env['LEGACY_LOOP'] = '1'
        self.cli(*PUBLISH, '--gate', 'test -e builds/x-1/report.md')
        self.assertEqual(self.git(self.remote, 'show', 'feat/demo:builds/x-1/report-r2.md'), 'verified')
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        self.cli(*RETIRE)
        self.assertFalse(self.tree.exists())
        next_brief = self.launch('prepare', 'x-1', '--name', 'another', '--branch', 'feat/another', '--model', 'openai-codex/gpt-6.3-astra')
        self.assertEqual(Path(next_brief), self.docs/'brief-r2.md')
        source = self.root/'sections.md'
        names = re.findall('<<FILL: (.*?)>>', Path(next_brief).read_text())
        source.write_text(''.join(f'## {name}\nupdated\n' for name in names))
        self.launch('fill', 'x-1', '--from', source)
        self.assertNotIn('<<FILL:', Path(next_brief).read_text())
        self.assertEqual(brief.read_text(), NONVISUAL)
        self.assertIn(f'- Report: {self.docs}/report-r3.md', loop.read_text())

    def test_report_must_belong_to_ticket(self):
        loop = self.docs/'loop.md'
        original = loop.read_text()
        for bad in ('../x-2/report-r2.md', 'nested/report.md', 'report-rx.md', 'pr.md'):
            loop.write_text(original.replace(str(self.report), str(self.docs/bad)))
            self.assertIn('unexpected report path', self.cli(*RETIRE, code=2))

    def test_second_change(self):
        self.use_real_documents()
        brief = Path(self.prepare())
        brief.write_text(NONVISUAL)
        self.launch('start', 'x-1')
        self.report.write_text('first')
        self.publish()
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        self.cli(*RETIRE)
        second = Path(self.launch('prepare', 'x-1', '--name', 'build', '--branch', 'feat/demo', '--model', 'openai-codex/gpt-6.3-astra'))
        second.write_text(NONVISUAL)
        self.launch('start', 'x-1')
        corrected = self.docs/'report-r2.md'
        corrected.write_text('second')
        self.body.write_text(self.body.read_text().replace('Demo', 'Second'))
        # Docket checks indexed paths, not untracked files.
        self.git(self.repo, 'add', 'builds')
        result = subprocess.run(['docket', 'check', '--json'], cwd=self.repo, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(json.loads(result.stdout)['valid'])
        self.git(self.repo, 'restore', '--staged', 'builds')
        self.assertIn(f'- Report: {corrected}', (self.docs/'loop.md').read_text())
        self.cli(*PUBLISH, '--gate', 'docket check')
        self.assertEqual((self.tree/'builds/x-1/report-r2.md').read_text(), 'second')
        self.assertEqual((self.root/'body').read_bytes(), self.body.read_bytes())
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        self.cli(*RETIRE)
        self.launch('prepare', 'x-1', '--self', '--design', 'none', '--name', 'third', '--branch', 'docs/third')
        self.assertIn('Author: coordinator', (self.docs/'loop.md').read_text())
        self.assertEqual(self.report.read_text(), 'first')
        self.assertEqual(sorted(p.name for p in self.docs.iterdir()),
                         ['brief-r2.md', 'brief.md', 'gates.json', 'loop.md', 'pr.md', 'report-r2.md', 'report.md'])
        receipt = json.loads((self.docs/'gates.json').read_text())
        self.assertEqual(receipt['tip'], self.git(self.repo, 'rev-parse', 'HEAD'))
        self.assertEqual(receipt['gates'][0]['command'], 'docket check')

    def test_keep_requires_one_form_before_any_calls(self):
        for args in [(), ('--step', 'Try', '--question', 'OK?'), ('--step', ' '),
                     ('--waits-on', 'owner'), ('--question', 'OK?', '--copy', 'run')]:
            with self.subTest(args=args):
                out = self.cli(*KEEP, *args, code=2)
                self.assertEqual(len(out.splitlines()), 1)
                self.assertRegex(out, '--step.*--question.*--waits-on')
                self.assertEqual(self.calls.read_text(), '')

    def test_keep_question_flags_require_question_before_any_calls(self):
        for flag in ('--recommend', '--evidence'):
            with self.subTest(flag=flag):
                out = self.cli(*KEEP, '--step', 'Try', flag, 'x-1', code=2)
                self.assertIn(flag, out)
                self.assertIn('--question', out)
                self.assertEqual(self.calls.read_text(), '')

    def test_keep_step_command_requires_machine_before_sync(self):
        for args in [('--copy', 'demo'), ('--action', 'Open', '--run', 'demo', '--expect', 'Green')]:
            with self.subTest(args=args):
                out = self.cli(*KEEP, '--step', 'Try demo', *args, code=2)
                self.assertIn('--machine work_mac', out)
                self.assertEqual(self.calls.read_text(), '')
                self.assertTrue(self.tree.exists())

    def test_keep_step(self):
        out = self.cli(*KEEP, '--step', 'Run demo; see green', '--copy', 'demo', '--then', 'Ship',
                       '--machine', 'ryanpc')
        self.assertIn('x-s-123', out)
        calls = self.calls.read_text()
        self.assertIn('docket step create Run demo; see green --ticket x-1 --then Ship '
                      '--copy demo --machine ryanpc --json', calls)
        self.assertNotIn('docket hold x-1', calls)
        self.assertIn('docket note x-1 needs review', calls)
        self.assertIn('open, waiting on the owner (x-s-123)', out)

    def test_keep_step_run_sheet(self):
        sheet = ('--machine', 'mac', '--note', 'Before starting', '--action', 'Open demo', '--run', 'demo',
                 '--expect', 'Green', '--note', 'Check color', '--action', 'Close', '--expect', 'Gone',
                 '--report', 'Color')
        self.cli(*KEEP, '--step', 'Try demo', '--then', 'Ship', *sheet)
        creates = [line for line in self.calls.read_text().splitlines() if line.startswith('docket step create')]
        self.assertEqual(creates, ['docket step create Try demo --ticket x-1 --then Ship ' + ' '.join(sheet) + ' --json'])

    def test_keep_step_does_not_reuse_a_different_sheet(self):
        details = dict(machine='mac', report=None, actions=[], context=dict(notes=[], warnings=[], images=[]))
        self.env['STEPS'] = json.dumps([dict(id='x-s-123', ticket='x-1', instruction='Try demo',
                                             then='Ship', copy=None, state='open', details=details)])
        args = (*KEEP, '--step', 'Try demo', '--then', 'Ship', '--machine')
        self.assertIn('reuse or finish', self.cli(*args, 'linux', code=2))
        self.assertIn('x-s-123', self.cli(*args, 'mac'))
        self.assertNotIn('step create', self.calls.read_text())

    def test_keep_step_invalid_before_sync(self):
        for args in [('x' * 121,), ('two\nlines',), ('Try', '--action', 'Open'),
                     ('Try', '--action', 'Open', '--action', 'Close', '--expect', 'Gone'),
                     ('Try', '--run', 'demo'), ('Try', '--copy', 'demo', '--action', 'Open', '--expect', 'Green')]:
            with self.subTest(args=args):
                self.cli(*KEEP, '--step', *args, code=2)
                self.assertEqual(self.calls.read_text(), '')
                self.assertTrue(self.tree.exists())

    def test_keep_note_failure_and_retry(self):
        self.env['FAIL_NOTE'] = '1'
        out = self.cli(*KEEP, '--step', 'Try demo', code=1)
        self.assertIn('note failed', out)
        self.assertIn('x-s-123', out)
        resume = 'Read the result and close or continue x-1.'
        self.assertIn(f'--then {resume} --json', self.calls.read_text())
        del self.env['FAIL_NOTE']
        self.env['STEPS'] = json.dumps([dict(id='x-s-123', ticket='x-1', instruction='Try demo',
                                             then=resume, copy=None, state='open')])
        self.assertIn('x-s-123', self.cli(*KEEP, '--step', 'Try demo'))
        self.assertEqual(self.calls.read_text().count('step create'), 1)

    def test_keep_confirm_defaults_evidence_to_primary_ticket(self):
        self.prepare('--self', '--also', 'x-2')
        self.assertIn('x-q-123', self.cli(*KEEP, '--question', 'Ready?'))
        for ticket in ('x-1', 'x-2'):
            self.assertIn(f'question new --ticket {ticket} --kind confirm --title Ready? '
                          '--ask Ready? --evidence x-1 --json', self.calls.read_text())

    def test_keep_choice(self):
        out = self.cli(*KEEP, '--question', 'Which?', '--option', 'One', '--option', 'Two',
                       '--recommend', 'Two', '--evidence', 'docs/demo.md', '--evidence', 'x-2')
        self.assertIn('x-q-123', out)
        calls = self.calls.read_text()
        self.assertIn('docket question new --ticket x-1 --kind choice --title Which? '
                      '--ask Which? --option One --option Two --recommend Two '
                      '--evidence docs/demo.md --evidence x-2 --json', calls)
        self.assertNotIn('docket hold x-1', calls)
        self.assertIn('docket note x-1 needs review', calls)
        self.assertIn('open, waiting on the owner (x-q-123)', out)

    def test_keep_replaces_owner_hold(self):
        self.env['HOLDS'] = json.dumps({'x-1': dict(waits_on='owner', reason='Try demo')})
        self.env['STEPS'] = json.dumps([dict(id='x-s-hold-x-1-abc', ticket='x-1', state='open')])
        self.cli(*KEEP, '--step', 'Try demo')
        calls = self.calls.read_text()
        self.assertIn('docket release x-1', calls)
        self.assertIn('docket step create Try demo', calls)
        self.assertNotIn('docket hold x-1', calls)

    def test_keep_reuses_question_and_releases_owner_hold(self):
        self.env['HOLDS'] = json.dumps({'x-1': dict(waits_on='owner')})
        question = dict(id='x-q-old', ticket='x-1', status='open', kind='confirm',
                        title='Ready?', ask='Ready?', options=[])
        self.env['ANSWERS'] = json.dumps([self.answer, question])
        self.assertIn('x-q-old', self.cli(*KEEP, '--question', 'Ready?'))
        self.assertNotIn('question new', self.calls.read_text())
        self.assertIn('docket release x-1', self.calls.read_text())

    def test_keep_refuses_other_open_ask(self):
        for flag in ('--step', '--question'):
            for source, record in [('ANSWERS', dict(id='x-q-old', status='open')),
                                   ('STEPS', dict(id='x-s-old', state='open'))]:
                with self.subTest(flag=flag, source=source):
                    self.env.update(ANSWERS=json.dumps([self.answer]), STEPS='[]')
                    records = [self.answer] if source == 'ANSWERS' else []
                    self.env[source] = json.dumps(records + [dict(record, ticket='x-1')])
                    out = self.cli(*KEEP, flag, 'New ask', code=2)
                    self.assertIn(record['id'], out)
                    self.assertIn('reuse or finish', out)
                    self.assertNotRegex(self.calls.read_text(), 'step create|question new|docket note')

    def test_keep_checks_secondary_ticket_before_creating_any_ask(self):
        self.prepare('--self', '--also', 'x-2')
        self.env['STEPS'] = json.dumps([dict(id='x-s-other', ticket='x-2', state='open')])
        self.assertIn('x-s-other', self.cli(*KEEP, '--question', 'Ready?', code=2))
        self.assertNotIn('question new', self.calls.read_text())

    def test_keep_rechecks_after_preflight(self):
        self.env['RACING_QUESTION'] = '[{"ticket":"x-1","id":"x-q-chat","status":"open"}]'
        self.assertIn('x-q-chat', self.cli(*KEEP, '--step', 'Try demo', code=1))
        self.assertNotIn('step create', self.calls.read_text())

    def test_pull_hold_follows_merge_before_owner_ask(self):
        self.publish()
        holds = self.root/'holds'
        self.assertTrue(holds.exists())
        self.assertEqual(json.loads(holds.read_text())['x-1']['waits_on'], URL)
        self.cli(*KEEP, '--step', 'Try demo', code=1)  # not in main yet
        self.assertIn('x-1', json.loads(holds.read_text()))
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        self.cli(*KEEP, '--step', 'Try demo')
        self.assertEqual(json.loads(holds.read_text()), {})

    def test_unrelated_hold_survives_publish_and_retire(self):
        holds = self.root/'holds'
        holds.write_text(json.dumps({'x-1': {'reason': 'dependency', 'waits_on': 'x-4'}}))
        self.publish()
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        self.cli(*KEEP, '--step', 'Try demo')
        self.assertEqual(json.loads(holds.read_text())['x-1']['waits_on'], 'x-4')

    def test_keep_refuses_open_pull(self):
        row = dict(id='x-1', accounted=dict(kind='in_review', pull=42))
        self.env['STALLED'] = json.dumps(dict(tickets=[row], skipped=[]))
        self.assertIn('reuse or finish 42', self.cli(*KEEP, '--question', 'Ready?', code=2))
        self.assertNotIn('question new', self.calls.read_text())

    def test_keep_question_refusal(self):
        self.env['REFUSE_PR'] = '1'
        self.assertIn('Use the Pull requests screen', self.cli(*KEEP, '--question', 'Merge '+URL, code=1))
        self.assertNotIn('docket hold x-1', self.calls.read_text())

    def test_keep_requires_live_dependency(self):
        for dep, error in [('x-3', 'closed'), ('x-404', 'ticket not found')]:
            with self.subTest(dep=dep):
                self.assertIn(error, self.cli(*KEEP, '--waits-on', dep, code=2))
                self.assertNotIn('docket hold', self.calls.read_text())

    def test_keep_waits_on_ticket_in_another_configured_repo(self):
        other = self.root / 'other'
        other.mkdir()
        self.env['OTHER_REPO'] = str(other.resolve())
        # Not configured: the other repo is never searched.
        self.assertIn('ticket not found', self.cli(*KEEP, '--waits-on', 'y-1', code=2))
        self.config.write_text(f"repos = ['~/demo', '{other.resolve()}']\n")
        self.assertIn('y-3 is closed', self.cli(*KEEP, '--waits-on', 'y-3', code=2))
        self.assertIn('ticket not found', self.cli(*KEEP, '--waits-on', 'x-404', code=2))
        self.assertNotIn('docket hold', self.calls.read_text())
        self.cli(*KEEP, '--waits-on', 'y-1')
        self.assertIn('docket hold x-1 --reason needs review --waits-on y-1', self.calls.read_text())

    def test_self_keep_all_after_preview_failure(self):
        self.prepare('--self', '--also', 'x-2')
        self.env['FAIL_PREVIEW'] = '1'
        self.env['HOLDS'] = json.dumps({'x-1': {'reason': 'more work', 'waits_on': None}})
        out = self.cli('retire', 'x-1', '--keep', 'more work', '--waits-on', 'x-4', code=1)
        self.assertNotIn('remove_terminals', out)
        for ticket in ('x-1', 'x-2'):
            self.assertIn(f'docket hold {ticket} --reason more work --waits-on x-4', self.calls.read_text())

    def test_only_primary(self):
        self.prepare('--self', '--also', 'x-2')
        self.cli(*RETIRE, '--only-primary')
        self.assertNotIn('docket close x-2', self.calls.read_text())

    def test_missing_loop_fields(self):
        loop = self.docs / 'loop.md'
        lines = loop.read_text().replace('Ticket:', 'Tickets:').splitlines(True)
        for field in ('Tickets', 'Build name', 'Terminal', 'Worktree', 'Branch', 'Report'):
            with self.subTest(field=field):
                loop.write_text(''.join(line for line in lines if not line.startswith(f'- {field}:')))
                self.assertIn(f'missing {field} in loop.md', self.cli(*RETIRE, code=2))

    def test_secondary_ticket_cannot_publish(self):
        loop = self.docs / 'loop.md'
        loop.write_text(loop.read_text().replace('Ticket: x-1', 'Tickets: x-2 x-1'))
        self.assertIn('wrong ticket in loop.md', self.publish(2))

    def test_missing_loop(self):
        (self.docs / 'loop.md').unlink()
        for args in (RETIRE, (*PUBLISH, '--gate', 'true')):
            with self.subTest(command=args[0]):
                output = self.cli(*args, code=2)
                self.assertIn('no build recorded for x-1: nothing to publish or retire', output)
                self.assertNotIn('[Errno', output)

    def test_missing_report(self):
        self.report.unlink()
        self.assertIn('report', self.publish(2))

    def test_bad_body(self):
        original = self.body.read_text()
        for bad in (original.replace('## Evidence', 'Evidence'), original + 'extra'):
            self.body.write_text(bad)
            self.assertIn('pr.md', self.publish(2))

    def test_publish_refuses_non_runtime_files(self):
        log = self.tree/'skills/dispatch/.pi/jev-lens.log'
        log.parent.mkdir(parents=True)
        log.touch()
        runtime = self.tree/'sub/.pi'
        runtime.parent.mkdir()
        runtime.symlink_to(log.parent)
        with self.subTest('symlink'):
            self.assertIn('?? sub/.pi', self.publish(2))
        runtime.unlink()
        other = self.tree/'sub/x.log'
        other.touch()
        with self.subTest('ordinary file'):
            self.assertIn('?? sub/x.log', self.publish(2))
        other.unlink()
        runtime.mkdir()
        (runtime/'config').touch()
        self.git(self.tree, 'add', 'sub/.pi/config')
        self.git(self.tree, 'commit', '-qm', 'track config')
        (runtime/'x.log').touch()
        self.assertIn('?? sub/.pi/x.log', self.publish(2))

    def test_dirty(self):
        (self.tree/'code').write_text('edit')
        self.publish(2)
        self.cli(*RETIRE, code=2)

    def test_default_branch(self):
        loop = self.docs / 'loop.md'
        loop.write_text(loop.read_text().replace('feat/demo', 'main').replace(str(self.tree), str(self.repo)))
        self.assertIn('default', self.publish(2))

    def test_publish_refuses_protected_or_force_refspec(self):
        self.work_branch()
        loop = self.docs/'loop.md'
        body = loop.read_text()
        for branch in ('work', 'master', '+feat/x-1-demo', 'feat/x-1-demo:other'):
            with self.subTest(branch=branch):
                loop.write_text(body.replace('feat/x-1-demo', branch))
                self.assertRegex(self.publish(2), 'default branch|invalid branch|check-ref-format')
        self.assertNotIn('gh pr', self.calls.read_text())

    def test_non_fast_forward_preserves_remote_tip(self):
        self.git(self.repo, 'switch', '-qc', 'saved')
        self.git(self.repo, 'commit', '--allow-empty', '-qm', 'other work')
        other = self.git(self.repo, 'rev-parse', 'HEAD')
        self.git(self.repo, 'push', '-q', 'origin', 'HEAD:feat/demo')
        self.git(self.repo, 'switch', '-q', 'main')
        self.assertIn('failed at push', self.publish(1))
        self.assertEqual(self.git(self.remote, 'rev-parse', 'feat/demo'), other)
        self.assertNotRegex(self.calls.read_text(), r'gh pr (create|edit)|docket hold')

    def test_no_gate(self):
        self.assertIn('gate', self.cli(*PUBLISH, code=2))

    def test_quiet_steps(self):
        self.prepare('--self')
        out = self.cli(*PUBLISH, '--gate', 'echo noise; echo warning >&2')
        self.assertEqual(list(self.docs.glob('gate-fail-*.log')), [])
        self.assertEqual(out.splitlines(), [
            'check_publish x-1: ok', 'merge main: ok', 'documents x-1: ok',
            'gates feat/demo: ok', 'push feat/demo: ok',
            f'Commits made in {self.tree} after this point are not in the pull request.',
            'pull_request feat/demo: ok',
            URL, f'Review in docket’s Pull requests screen: {URL}'])
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        self.assertEqual(self.cli(*RETIRE).splitlines(), [
            'check_retire x-1: ok', 'sync_main main: ok', 'verify_merged feat/demo: ok',
            'ticket x-1: closed', 'build_previews build: ok', 'try_it_previews try-it-x-1: ok',
            f'remove_tree {self.tree}: ok', 'remove_branch feat/demo: ok'])

    def test_failed_gate_diagnostics(self):
        self.prepare('--self')
        out = self.cli(*PUBLISH, '--gate', 'echo passed', '--gate',
                       'echo details; echo problem >&2; exit 3', code=1)
        self.assertNotIn('passed', out)
        self.assertIn('failed at gates feat/demo', out)
        self.assertIn('\ndetails\n', out)
        self.assertIn('\nproblem\n', out)

    def check_gate_names(self, *failures):
        (self.root/'output').write_text('\n'.join(failures) + '\n' + 'traceback detail\n' * 25)
        out = self.cli(*PUBLISH, '--gate', 'cat "$HOME/output" >&2; exit 1', code=1)
        for failure in failures:
            self.assertIn(failure.strip(), out)
        self.assertNotIn('traceback detail', out)

    def test_gate_unittest(self):
        self.check_gate_names('FAIL: test_load (demo.Tests.test_load)',
                              'ERROR: test_save (demo.Tests.test_save)')

    def test_gate_cargo(self):
        self.check_gate_names('test store::tests::load ... FAILED')

    def test_gate_exunit(self):
        self.check_gate_names('  1) test loads a record (StoreTest)')

    def test_gate_unknown_format_shows_last_twenty_lines(self):
        (self.root/'output').write_text(''.join(f'line {i}\n' for i in range(25)))
        out = self.cli(*PUBLISH, '--gate', 'cat "$HOME/output"; echo problem >&2; exit 2', code=1)
        self.assertNotIn('line 5\n', out)
        self.assertIn('line 6\n', out)
        self.assertIn('line 24\nproblem\n', out)

    def test_gate_logs_survive_retry(self):
        command = 'cat "$HOME/stdout"; cat "$HOME/stderr" >&2; exit 7'
        stdout = b'first\n' + b'progress\n' * 100 + b'last\xff\n'
        (self.root/'stdout').write_bytes(stdout)
        for n in (1, 2):
            stderr = f'problem {n}\n'.encode()
            (self.root/'stderr').write_bytes(stderr)
            out = self.cli(*PUBLISH, '--gate', command, code=1)
            path = self.docs/f'gate-fail-{n}.log'
            self.assertIn(str(path), out)
            data = path.read_bytes()
            self.assertIn(stdout, data)
            self.assertIn(stderr, data)
            self.assertIn(command.encode(), data)
            self.assertIn(b'exit: 7', data)
            self.assertIn(self.git(self.tree, 'rev-parse', 'HEAD').encode(), data)
            self.assertRegex(data, rb'time: \d{4}-\d\d-\d\dT\d\d:\d\d:')
            if n == 1:
                first = data
        self.assertEqual((self.docs/'gate-fail-1.log').read_bytes(), first)

    def closeout_config(self, contents):
        path = self.repo/'.agents/closeout.toml'
        path.parent.mkdir(exist_ok=True)
        path.write_text(contents)
        self.git(self.repo, 'add', '.agents/closeout.toml')
        self.git(self.repo, 'commit', '-qm', 'closeout policy')
        self.git(self.repo, 'push', '-q', 'origin', 'main')
        return self.git(self.repo, 'rev-parse', 'HEAD')

    def test_local_records_install(self):
        self.env['MERGED_SHA'] = self.closeout_config('local_records = true\n')
        self.assertIn('nothing to install', self.cli('install', 'x-1'))
        self.assertFalse((self.docs/'install.json').exists())
        tip = self.closeout_config('local_records = true\ntarget = "fixture"\ninstall = "touch $HOME/installed"\n')
        self.cli('install', 'x-1')
        self.assertTrue((self.root/'installed').exists())
        record = json.loads((self.docs/'install.json').read_text())
        self.assertEqual((record['target'], record['commit'], record['exit']), ('fixture', tip, 0))

    def test_install_without_declaration(self):
        self.env['MERGED_SHA'] = self.git(self.repo, 'rev-parse', 'HEAD')
        self.env['STATE'] = 'OPEN'
        self.assertIn('MERGED', self.cli('install', 'x-1', code=2))
        self.env['STATE'] = 'MERGED'
        (self.repo/'.agents').mkdir()
        (self.repo/'.agents/closeout.toml').write_text('target = "demo"\ninstall = "exit 1"\n')
        self.assertIn('nothing to install', self.cli('install', 'x-1'))
        self.assertFalse((self.docs/'install.json').exists())

    def declare_install(self, command):
        config = self.tree/'.agents/closeout.toml'
        config.parent.mkdir()
        config.write_text(f'target = "demo"\ninstall = "{command}"\n')
        self.git(self.tree, 'add', '.agents')
        self.git(self.tree, 'commit', '-qm', 'declare install')
        self.env['MERGED_SHA'] = self.git(self.tree, 'rev-parse', 'HEAD')
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')

    STOP = '- 2026-01-01 user: [instruction abc stop round 1 terminal t1] stop'

    def resume(self):
        with (self.root/'notes').open('a') as notes:
            notes.write('\n- 2026-01-02 user: [instruction def] resume\n')
            notes.write('- 2026-01-02 user: [instruction abc done] idle\n'
                        '- 2026-01-02 user: [instruction def done] resumed\n')

    def test_running_publish_is_not_unreported(self):
        board = dict(board='empty', stale_holds=[], finished_epics=[], go_outside_queue=[], needs_design=[],
                     needs_attention=[], skipped_builds=[], unreported=[{'id': 'x-1'}, {'id': 'x-2'}])
        self.env.pop('COORDINATOR_HARNESS', None)  # This fixture provides a pi stub.
        self.env.pop('HC_TERMINAL_ID', None)
        self.env.update(BOARD_TEST='1', STALLED=json.dumps(board))
        script = SCRIPT.with_name('go-state.py')
        gate = f'cd "$HOME/demo"; {sys.executable} {script} > "$HOME/result" || test $? = 4; exit 9'
        self.cli(*PUBLISH, '--gate', gate, code=1)
        self.assertEqual(json.loads((self.root/'result').read_text())['unreported'], [{'id': 'x-2'}])
        after = subprocess.run([sys.executable, script], cwd=self.repo, env=self.env, capture_output=True)
        self.assertEqual(json.loads(after.stdout)['unreported'], board['unreported'])

    def test_closeouts_serialize_and_sync_times_out(self):
        import time
        cmd = [sys.executable, SCRIPT, 'records', '--list']
        with subprocess.Popen(cmd, cwd=self.repo, env=dict(self.env, PAUSE_BRANCH='1'),
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE) as first:
            try:
                deadline = time.monotonic() + 5
                while not (self.root/'entered').exists():
                    self.assertLess(time.monotonic(), deadline)
                    time.sleep(.02)
                sync = subprocess.run([sys.executable, SCRIPT.with_name('sync-main.py')],
                                      cwd=self.repo, env=self.env, text=True, capture_output=True, timeout=10)
                self.assertEqual(sync.returncode, 2, sync.stdout)
                self.assertIn('checkout lock busy', sync.stderr)
                with subprocess.Popen(cmd, cwd=self.repo, env=self.env, stderr=subprocess.PIPE,
                                      stdout=subprocess.PIPE, text=True) as second:
                    try:
                        self.assertIn('waiting', second.stderr.readline())
                        self.assertIsNone(second.poll())
                    finally:
                        first.communicate(b'go\n', timeout=5)
                    out, err = second.communicate(timeout=5)
                    self.assertEqual(second.returncode, 0, out + err)
            finally:
                if first.poll() is None:
                    first.communicate(b'go\n', timeout=5)
            self.assertEqual(first.returncode, 0)

    def test_real_stop_and_sync_during_gate(self):
        self.env['SAVE_NOTES'] = '1'
        with (self.docs/'loop.md').open('a') as loop:
            print('- Tickets: x-1\n- Fix rounds: 0', file=loop)
        gate = (f'cd "$HOME/demo"; {sys.executable} {SCRIPT.with_name("sync-main.py")}; '
                f'{sys.executable} {SCRIPT.with_name("instruct.py")} new x-1 --stop --text pause')
        self.assertIn('blocks submission', self.cli(*PUBLISH, '--gate', gate, code=1))
        self.assertNotIn('feat/demo', self.git(self.remote, 'branch', '--list'))

    def test_stop_during_gate(self):
        gate = f'echo "{self.STOP}" > "$HOME/notes"'
        self.assertIn('stop abc', self.cli(*PUBLISH, '--gate', gate, code=1))
        self.assertNotIn('feat/demo', self.git(self.remote, 'branch', '--list'))
        self.assertIn('stop abc', self.publish(2))
        self.resume()
        self.publish()

    def test_stop_before_install(self):
        self.declare_install('touch $HOME/installed')
        self.git(self.repo, 'merge', '-q', '--ff-only', 'origin/main')
        (self.root/'notes').write_text(self.STOP)
        self.assertIn('stop abc', self.cli('install', 'x-1', code=2))
        self.assertFalse((self.root/'installed').exists())
        self.resume()
        self.cli('install', 'x-1')
        self.assertTrue((self.root/'installed').exists())

    def test_install_at_verified_checkout(self):
        self.declare_install('git rev-parse HEAD > $HOME/installed')
        self.assertIn('sync main', self.cli('install', 'x-1', code=2))
        self.git(self.repo, 'merge', '-q', '--ff-only', 'origin/main')
        self.git(self.repo, 'commit', '-qm', 'later', '--allow-empty')
        self.git(self.repo, 'push', '-q', 'origin', 'main')
        tip = self.git(self.repo, 'rev-parse', 'HEAD')
        self.cli('install', 'x-1')
        self.assertTrue((self.docs/'install.json').exists())
        record = json.loads((self.docs/'install.json').read_text())
        self.assertEqual((record['target'], record['commit'], record['exit']), ('demo', tip, 0))
        self.assertEqual((self.root/'installed').read_text().strip(), tip)

    def test_install_failure(self):
        self.declare_install('echo start >> $HOME/attempts; echo details; echo smoke >&2; exit 8')
        self.git(self.repo, 'merge', '-q', '--ff-only', 'origin/main')
        out = self.cli('install', 'x-1', code=1)
        log = self.docs/'gate-fail-1.log'
        self.assertIn(str(log), out)
        self.assertIn('stdout:\ndetails\n\nstderr:\nsmoke\n', log.read_text())
        record = json.loads((self.docs/'install.json').read_text())
        self.assertEqual((record['target'], record['commit'], record['exit'], record['log']),
                         ('demo', self.env['MERGED_SHA'], 8, log.name))
        self.assertEqual((self.root/'attempts').read_text(), 'start\n')
        self.assertEqual(self.status.read_text(), 'in_progress')
        self.assertNotIn('gh pr merge', self.calls.read_text())

    def test_gate_record(self):
        base = self.work_branch()
        self.cli(*PUBLISH, '--gate', 'echo $HOME', '--gate', 'true')
        path = self.docs/'gates.json'
        self.assertTrue(path.is_file())
        record = json.loads(path.read_text())
        self.assertEqual(record['base'], base)
        self.assertEqual(record['tip'], self.git(self.remote, 'rev-parse', 'feat/x-1-demo'))
        self.assertEqual([(g['command'], g['exit']) for g in record['gates']], [('echo $HOME', 0), ('true', 0)])
        self.assertTrue(all(g['time'] for g in record['gates']))
        self.assertNotIn(str(self.root), path.read_text())
        self.cli(*PUBLISH, '--gate', 'false', code=1)
        self.assertFalse(path.exists())

    def test_gate_failure(self):
        out = self.cli(*PUBLISH, '--gate', 'true', '--gate', 'false', code=1)
        self.assertIn('completed', out)
        self.assertNotIn('feat/demo', self.git(self.remote, 'branch'))
        self.assertFalse((self.docs/'gates.json').exists())
        self.publish()

    def approval_build(self):
        self.use_real_documents()
        brief = Path(self.prepare())
        brief.write_text(NONVISUAL)
        self.launch('start', 'x-1')
        self.pr = dict(OPEN, url=PULL, headRefOid=HEAD)
        self.env.update(PRS=json.dumps([self.pr]), URL=PULL, ANSWERS='[]', RECORD=RECORD)
        self.gated(self.git(self.repo, 'rev-parse', 'HEAD'), 'main')
        self.calls.write_text('')

    def gated(self, base, branch):
        self.view = dict(self.pr, baseRefOid=base, baseRefName=branch, statusCheckRollup=[])
        self.env['VIEW'] = json.dumps(self.view)
        self.receipt = self.docs/'gates.json'
        self.receipt.write_text(json.dumps(dict(base=base, tip=HEAD, gates=[
            dict(command='true', exit=0, time='2026-12-15T12:00:00+00:00')])))

    def advance_base(self, conflict=False):
        (self.tree/'code').write_text('feature')
        self.git(self.tree, 'commit', '-qam', 'feature')
        self.cli(*PUBLISH, '--gate', 'test "$(cat code)" = feature', '--gate', 'pwd > "$HOME/gated"')
        self.tip = self.git(self.tree, 'rev-parse', 'HEAD')
        stale = self.git(self.repo, 'rev-parse', 'origin/main')  # GitHub keeps the base it saw at the last push.
        (self.repo/('code' if conflict else 'other')).write_text('base')
        self.git(self.repo, 'add', 'code' if conflict else 'other')
        self.git(self.repo, 'commit', '-qm', 'other change')
        self.git(self.repo, 'push', '-q', 'origin', 'main')
        self.base = self.git(self.repo, 'rev-parse', 'HEAD')
        self.receipt = self.docs/'gates.json'
        self.worktrees = self.git(self.repo, 'worktree', 'list', '--porcelain')
        pr = dict(url=PULL, state='OPEN', headRefOid=self.tip, headRefName='feat/demo', baseRefName='main',
                  baseRefOid=stale, isCrossRepository=False, statusCheckRollup=[])
        approval = dict(json.loads(RECORD), head=self.tip, approved_at='2026-12-17T01:00:00Z')
        self.env.update(PRS=json.dumps([pr]), VIEW=json.dumps(pr), URL=PULL, RECORD=json.dumps(approval),
                        CHECKOUT=json.dumps(dict(checkout=str(self.repo), reason='tracked')))

    def test_receipt_transitions(self):
        import random
        from closeout import RECEIPT, receipt_step
        expected = {
            'missing': {'use': ('missing', 'request-gates'), 'regate': ('missing', 'keep'),
                        'pass': ('fresh', 'replace')},
            'fresh': {'use': ('fresh', 'accept'), 'regate': ('stale', 'mark')},
            'stale': {'use': ('stale', 'refuse'), 'regate': ('stale', 'keep'),
                      'pass': ('fresh', 'replace')},
        }
        self.assertEqual(set(RECEIPT), {(s, e) for s, row in expected.items() for e in row})
        for state, row in expected.items():
            for event in ('use', 'regate', 'pass'):
                self.assertEqual(receipt_step(state, event), row.get(event, ('invalid', 'refuse')))

        rng = random.Random(7)
        state = 'missing'
        for _ in range(100):
            event = rng.choice(list(expected[state]))
            state, _ = receipt_step(state, event)
            if event == 'regate':
                self.assertNotEqual(receipt_step(state, 'use')[1], 'accept')
            if event == 'pass':
                self.assertEqual(receipt_step(state, 'use')[1], 'accept')

    def test_queue_conventional_merge(self):
        self.advance_base()
        self.require_conventional_commits()
        self.assertIn(f'--match-head-commit {self.tip}', self.cli('queue', '--gate'))
        self.assertEqual((self.root/'subject').read_text().strip(), 'chore(x-1): merge feat/demo into main')

    def test_regate_preserves_approval(self):
        self.advance_base()
        self.require_conventional_commits()
        self.assertIn('closeout.py regate x-1', self.cli('approved', 'x-1', code=2))
        self.cli('regate', 'x-1')
        self.assertEqual((self.root/'subject').read_text().strip(), 'chore(x-1): merge main into feat/demo')
        record = json.loads(self.receipt.read_text())
        self.assertEqual(record['base'], self.base)
        self.assertEqual(record['tip'], self.tip)
        self.assertEqual(self.git(self.repo, 'show', record['tree'] + ':other'), 'base')
        self.assertEqual(self.git(self.repo, 'show', record['tree'] + ':code'), 'feature')
        self.assertEqual(len(record['gates']), 2)
        self.assertFalse(Path((self.root/'gated').read_text().strip()).exists())
        self.assertEqual(self.worktrees, self.git(self.repo, 'worktree', 'list', '--porcelain'))
        self.assertEqual(self.tip, self.git(self.remote, 'rev-parse', 'feat/demo'))
        self.assertIn(f'--match-head-commit {self.tip}', self.cli('approved', 'x-1'))

    def test_regate_legacy(self):
        self.advance_base()
        self.receipt.unlink()
        self.assertIn('--gate', self.cli('regate', 'x-1', code=2))
        self.cli('regate', 'x-1', '--gate', 'test -f other')
        self.assertEqual(json.loads(self.receipt.read_text())['gates'][0]['command'], 'test -f other')
        self.assertIn(f'--match-head-commit {self.tip}', self.cli('approved', 'x-1'))

    def test_regate_failed_checkout(self):
        self.advance_base()
        previous = json.loads(self.receipt.read_text())
        hook = self.repo/'.git/hooks/post-checkout'
        hook.parent.mkdir(exist_ok=True)
        hook.write_text('#!/bin/sh\nexit 1\n')
        hook.chmod(0o755)
        self.cli('regate', 'x-1', code=1)
        self.assertEqual(self.worktrees, self.git(self.repo, 'worktree', 'list', '--porcelain'))
        self.assert_stale_receipt(previous)

    def test_regate_conflict(self):
        self.advance_base(conflict=True)
        previous = json.loads(self.receipt.read_text())
        out = self.cli('regate', 'x-1', code=1)
        self.assertEqual(self.worktrees, self.git(self.repo, 'worktree', 'list', '--porcelain'))
        log = self.docs/'gate-fail-1.log'
        self.assertIn(str(log), out)
        self.assertIn('CONFLICT', log.read_text())
        self.assert_stale_receipt(previous)

    @contextmanager
    def running_regate(self):
        import time
        cmd = [sys.executable, '-S', SCRIPT, 'regate', 'x-1', '--gate', 'touch "$HOME/entered"; read go; exit 7']
        with subprocess.Popen(cmd, cwd=self.repo, env=dict(self.env, TMPDIR=str(self.root)),
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT) as trial:
            try:
                deadline = time.monotonic() + 10
                while not (self.root/'entered').exists():
                    self.assertIsNone(trial.poll())
                    self.assertLess(time.monotonic(), deadline)
                    time.sleep(.02)
                yield trial
            finally:
                if trial.poll() is None:
                    trial.kill()
                    trial.communicate(timeout=10)

    def test_regate_interrupted(self):
        self.advance_base()
        previous = json.loads(self.receipt.read_text())
        with self.running_regate() as trial:
            trial.kill()
            trial.communicate(timeout=10)
        self.assertEqual(trial.returncode, -signal.SIGKILL)
        self.assert_stale_receipt(previous)

    def test_regate_refuses_overlapping_writers(self):
        self.advance_base()
        previous = json.loads(self.receipt.read_text())
        with self.running_regate() as trial:
            self.assertEqual(json.loads(self.receipt.read_text()), dict(previous, stale=True))
            for args in [('regate', 'x-1'), (*PUBLISH, '--gate', 'true')]:
                self.assertIn('already running for x-1', self.cli(*args, code=2))
            out, _ = trial.communicate(b'go\n', timeout=10)
        self.assertEqual(trial.returncode, 1, out)
        self.assert_stale_receipt(previous)

    def assert_stale_receipt(self, previous):
        self.assertTrue(self.receipt.is_file())
        self.assertEqual(json.loads(self.receipt.read_text()), dict(previous, stale=True))
        for args in [('approved', 'x-1'), ('queue', '--gate')]:
            with self.subTest(args=args):
                out = self.cli(*args, code=2)
                self.assertIn('stale', out)
                self.assertIn('closeout.py regate x-1', out)
                self.assertNotIn('gh pr merge', out)

    def test_regate_failure(self):
        self.advance_base()
        self.cli('regate', 'x-1')
        previous = json.loads(self.receipt.read_text())
        out = self.cli('regate', 'x-1', '--gate', 'touch dirt; echo failed >&2; exit 7', code=1)
        self.assertEqual(self.worktrees, self.git(self.repo, 'worktree', 'list', '--porcelain'))
        self.assertIn('stderr:\nfailed', (self.docs/'gate-fail-1.log').read_text())
        self.assert_stale_receipt(previous)
        self.assertIn('closeout.py regate x-1', out)
        self.cli('regate', 'x-1')
        self.assertIn(f'--match-head-commit {self.tip}', self.cli('approved', 'x-1'))

    def test_regate_changed_head(self):
        self.advance_base()
        self.git(self.tree, 'commit', '-qm', 'changed', '--allow-empty')
        self.git(self.tree, 'push', '-q', 'origin', 'feat/demo')
        pr = dict(json.loads(self.env['VIEW']), headRefOid=self.git(self.tree, 'rev-parse', 'HEAD'))
        self.env.update(PRS=json.dumps([pr]), VIEW=json.dumps(pr))
        self.assertIn('publish again', self.cli('regate', 'x-1', '--gate', 'true', code=2))
        self.assertIn('publish again', self.cli('approved', 'x-1', code=2))

    def test_approved_requires_current_gates(self):
        self.approval_build()
        self.env['VIEW'] = json.dumps(dict(self.view, headRefOid='b'*40))
        self.assertIn('publish again', self.cli('approved', 'x-1', code=2))
        # GitHub's baseRefOid goes stale when the base moves; only the fetched tip counts.
        self.env['VIEW'] = json.dumps(dict(self.view, baseRefOid='b'*40))
        self.assertIn('gh pr merge', self.cli('approved', 'x-1'))
        self.env['VIEW'] = json.dumps(self.view)
        good = self.receipt.read_text()
        self.receipt.write_text(json.dumps(dict(json.loads(good), base='b'*40)))
        self.assertIn('closeout.py regate x-1', self.cli('approved', 'x-1', code=2))
        self.receipt.write_text(good)
        self.receipt.write_text(json.dumps(dict(base=self.view['baseRefOid'], tip='b'*40, gates=[
            dict(command='true', exit=0, time='2026-12-15T12:00:00+00:00')])))
        self.assertIn('publish again', self.cli('approved', 'x-1', code=2))
        self.receipt.unlink()
        self.assertIn('closeout.py regate x-1 --gate', self.cli('approved', 'x-1', code=2))

    def test_approved_checks(self):
        self.approval_build()
        for check in (dict(status='IN_PROGRESS'), dict(status='COMPLETED', conclusion='FAILURE'),
                      dict(state='PENDING')):
            self.env['VIEW'] = json.dumps(dict(self.view, statusCheckRollup=[check]))
            self.assertIn('checks', self.cli('approved', 'x-1', code=2))
        self.env['VIEW'] = json.dumps(dict(self.view, statusCheckRollup=[
            dict(status='COMPLETED', conclusion='SUCCESS'), dict(state='SUCCESS')]))
        self.assertIn('gh pr merge', self.cli('approved', 'x-1'))

    def test_queue_transitions(self):
        from merge_queue import QUEUE, step
        expected = {
            'open': {'own': 'candidate', 'handed-over': 'candidate', 'not-handed-over': 'waiting'},
            'candidate': {'approved': 'queued', 'unapproved': 'waiting'},
            'queued': {'list': 'listed', 'gate': 'checking'},
            'checking': {'pass': 'ready', 'fail': 'returned'},
        }
        pairs = {(state, event) for state, events in expected.items() for event in events}
        self.assertEqual(set(QUEUE), pairs)
        states = set(expected).union(*(events.values() for events in expected.values()))
        for state in states:
            for event in {event for _, event in pairs}:
                target, effects = step(state, event)
                self.assertEqual(target, expected.get(state, {}).get(event, 'invalid'))
                self.assertEqual('command' in effects, target == 'ready')
                self.assertEqual('advance' in effects, target == 'ready')

    def queue_builds(self, breaks=False):
        pulls = []
        times = {}
        base = self.git(self.repo, 'rev-parse', 'HEAD')
        for n in (1, 2, 3):
            ticket = f'x-{n}'
            branch = f'feat/{ticket}'
            tree = self.root/ticket
            self.git(self.repo, 'worktree', 'add', '-qb', branch, tree)
            (tree/ticket).touch()
            self.git(tree, 'add', ticket)
            self.git(tree, 'commit', '-qm', ticket)
            self.git(tree, 'push', '-q', 'origin', branch)
            tip = self.git(tree, 'rev-parse', 'HEAD')
            docs = self.docs.parent/ticket
            docs.mkdir(exist_ok=True)
            scope = f'- Coordinator scope: epic-{n}\n' if n != 3 else ''
            (docs/'loop.md').write_text(f'# Loop: {ticket}\n- Tickets: {ticket}\n- Author: coordinator\n'
                                       f'- Build name: {ticket}\n- Branch: {branch}\n- Worktree: {tree}\n{scope}')
            check = 'test ! -e x-1 || test ! -e x-2' if breaks and n == 2 else 'true'
            if n == 3:
                check = 'test -e x-2 && test ! -e x-1' if breaks else 'test -e x-1 && test -e x-2'
            (docs/'gates.json').write_text(json.dumps(dict(base=base, tip=tip, gates=[
                dict(command=check, exit=0, time='2026-12-17T01:00:00Z')])))
            url = PULL[:-1] + str(n)
            pulls.append(dict(url=url, state='OPEN', headRefName=branch, headRefOid=tip,
                              baseRefName='main', isCrossRepository=False, statusCheckRollup=[]))
            times[url] = '2026-12-17T01:00:00.00000000' + {1: '2', 2: '1', 3: '3'}[n] + 'Z'
            labels = dict(role='coordinator')
            if n != 3:
                labels['scope'] = f'epic-{n}'
            self.terminals.append(dict(address=f't{n+2}', state='live', cwd=str(self.repo), labels=labels))
        self.terms.write_text(json.dumps(self.terminals))
        self.env.update(QUEUE=json.dumps(pulls), PRS=json.dumps(pulls), APPROVED_AT=json.dumps(times),
                        SAVE_NOTES='1', HC_TERMINAL_ID='t5')
        return pulls

    def hand_over(self):
        for n in (1, 2):
            self.env['HC_TERMINAL_ID'] = f't{n+2}'
            self.assertNotIn('gh pr merge', self.cli('hand-over', f'x-{n}'))
        self.env['HC_TERMINAL_ID'] = 't5'

    def test_hand_over_ignores_issue_chat_as_repo_peer(self):
        self.queue_builds()
        chat = dict(address='t6', state='live', cwd=str(self.repo), labels=dict(role='issue-chat', ticket='x-1'),
                    listed_labels=dict(role='coordinator'))  # role changed between ls and get
        self.terms.write_text(json.dumps(self.terminals + [chat]))
        self.hand_over()
        calls = self.calls.read_text()
        self.assertIn('hc get t6', calls)
        self.assertNotIn('hc send t6', calls)
        self.assertEqual(calls.count('hc send t5 '), 2)

    def test_queue_order_and_pins(self):
        one, two, own = self.queue_builds()
        self.assertNotIn(one['url'], self.cli('queue'))
        self.hand_over()
        self.assertEqual(self.calls.read_text().count('hc send t5 '), 2)
        before = self.calls.read_text().count('docket pull show ')
        listed = self.cli('queue')
        self.assertEqual(self.calls.read_text().count('docket pull show ') - before, 3)
        self.assertNotIn('gh pr merge', listed)
        self.assertLess(listed.index(two['headRefOid']), listed.index(one['headRefOid']))
        before = self.git(self.repo, 'worktree', 'list', '--porcelain')
        output = self.cli('queue', '--gate')
        self.assertEqual([s for s in output.splitlines() if s.startswith('gh pr merge')], [
            f"gh pr merge {n} --merge --repo test/demo --match-head-commit {pr['headRefOid']}"
            for n, pr in [(2, two), (1, one), (3, own)]])
        self.assertNotIn('gh pr merge', self.calls.read_text())
        self.assertEqual(self.git(self.repo, 'worktree', 'list', '--porcelain'), before)

    def test_queue_combined_failure(self):
        one, two, own = self.queue_builds(breaks=True)
        self.hand_over()
        output = self.cli('queue', '--gate')
        self.assertIn('gh pr merge 2 ', output)
        self.assertNotIn('gh pr merge 1 ', output)
        self.assertIn('gh pr merge 3 ', output)
        self.assertLess(output.index('gh pr merge 2 '), output.index('breaks'))
        self.assertLess(output.index('breaks'), output.index('gh pr merge 3 '))
        log = self.docs/'gate-fail-1.log'
        self.assertIn('test ! -e x-1', log.read_text())
        self.assertIn(str(log), (self.root/'notes').read_text())
        self.assertEqual(self.calls.read_text().count('hc send t3 '), 1)

    def test_queue_refuses_changed_gate_plan_before_printing_commands(self):
        self.queue_builds()
        self.hand_over()
        gates = self.docs/'gates.json'
        record = json.loads(gates.read_text())
        replacement = json.loads(gates.read_text())
        replacement['gates'][0]['command'] = 'false'
        (self.root/'replacement').write_text(json.dumps(replacement))
        record['gates'][0]['command'] = 'cp "$HOME/replacement" "$HOME/demo/builds/x-1/gates.json"'
        gates.write_text(json.dumps(record))
        output = self.cli('queue', '--gate', code=2)
        self.assertIn('gates changed', output)
        self.assertNotIn('gh pr merge', output)

    def test_queue_rechecks_approval_after_gates(self):
        self.queue_builds()
        self.hand_over()
        gates = self.docs/'gates.json'
        record = json.loads(gates.read_text())
        for change in ('revoked', 'reapproved'):
            with self.subTest(change=change):
                record['gates'][0]['command'] = f'touch "$HOME/{change}"'
                gates.write_text(json.dumps(record))
                output = self.cli('queue', '--gate', code=2)
                (self.root/change).unlink()
                self.assertIn('approval changed', output)
                self.assertNotIn('gh pr merge', output)

    def test_queue_handover_is_head_specific_and_survives_lost_prompt(self):
        one, two, own = self.queue_builds()
        self.terms.write_text(json.dumps(self.terminals[:-1]))
        self.hand_over()
        self.assertNotIn('hc send', self.calls.read_text())
        self.terms.write_text(json.dumps(self.terminals))
        notes = self.root/'notes'
        notes.write_text(notes.read_text().replace(one['headRefOid'], HEAD))
        output = self.cli('queue')
        self.assertNotIn(one['url'], output)
        self.assertIn(two['url'], output)

    def test_queue_requires_live_verdict(self):
        one, two, own = self.queue_builds()
        self.env['HC_TERMINAL_ID'] = 't3'
        self.assertIn('hand-over', self.cli('approved', 'x-1', code=2))
        self.assertIn('hand-over', self.cli('approved', '--pull', one['url'], code=2))
        self.assertIn('outside coordinator scope', self.cli('hand-over', 'x-2', code=2))
        self.assertIn('hand-over', self.cli('queue', '--gate', code=2))
        self.env['DENIED'] = one['url']
        self.assertIn('Approve', self.cli('hand-over', 'x-1', code=2))
        self.assertNotIn('docket note', self.calls.read_text())
        del self.env['DENIED']
        self.hand_over()
        self.env['DENIED'] = two['url']
        self.assertNotIn(two['headRefOid'], self.cli('queue'))

    def test_queue_requires_valid_approved_at(self):
        _, _, own = self.queue_builds()
        url = own['url']
        for times in ({url: None}, {}, {url: 'yesterday'}, {url: '2026-02-30T01:00:00Z'}):
            with self.subTest(times=times):
                self.env['APPROVED_AT'] = json.dumps(times)
                output = self.cli('queue', code=2)
                self.assertIn(url, output)
                self.assertIn('approved_at', output)

    def test_retire_ended_initiative(self):
        self.env.update(EPIC='x-0', SIBLING='closed', HC_TERMINAL_ID='t9')
        with (self.docs/'loop.md').open('a') as loop:
            print('- Coordinator: t8\n- Coordinator scope: x-0', file=loop)
        self.assertIn('README', self.cli(*RETIRE))
        self.assertNotIn('hc send', self.calls.read_text())
        self.assertFalse(self.tree.exists())

    def test_approved(self):
        self.approval_build()
        old = dict(self.pr, state='MERGED', url=URL+'0')
        self.env['PRS'] = json.dumps([old, self.pr])
        self.assertEqual(self.cli('approved', 'x-1'),
                         f'approved {PULL}\ngh pr merge 7 --merge --repo test/demo --match-head-commit {HEAD}\n')
        calls = self.calls.read_text()
        self.assertIn(f'docket pull show {PULL} --json', calls)
        self.assertNotIn('question ls', calls)
        self.assertNotIn('gh pr merge', calls)

    def test_approved_optional_timestamp(self):
        self.approval_build()
        record = json.loads(RECORD)
        for fields in ({}, {'approved_at': None}, {'approved_at': '2026-12-17T10:00:00.123456789Z'}):
            with self.subTest(fields=fields):
                self.env['RECORD'] = json.dumps(dict(record, **fields))
                self.assertIn('gh pr merge 7 ', self.cli('approved', 'x-1'))
        for at in ('yesterday', False, '2026-12-17T10:00:00'):
            with self.subTest(at=at):
                self.env['RECORD'] = json.dumps(dict(record, approved_at=at))
                output = self.cli('approved', 'x-1', code=2)
                self.assertIn('approved_at', output)
                self.assertIn(PULL, output)
                self.assertNotIn('gh pr merge', output)

    def test_approved_refusals(self):
        self.approval_build()
        answer = dict(self.answer, pull=PULL, evidence=[PULL], history=[dict(action='accept', head=HEAD)])
        self.env['ANSWERS'] = json.dumps([answer])
        record = json.loads(RECORD)
        cases = {
            'no record': '', 'false': dict(record, approved=False), 'numeric': dict(record, approved=1),
            'null': dict(record, head=None), 'short': dict(record, head='abc'),
            'uppercase': dict(record, head='A' * 40),
            'mismatch': dict(record, head='b' * 40),
            'stale': dict(record, head='b' * 40, approved=False, reason='stale'),
            'missing': dict(record, approved=False, reason='missing'),
            'wrong url': dict(record, pull=PULL+'0'), 'v2': dict(record, version=2),
            'string': dict(record, version='1'), 'boolean': dict(record, version=True),
            'float': dict(record, version=1.0), 'reason': dict(record, reason='missing'),
            'extra': dict(record, other=True), 'missing key': {k: v for k, v in record.items() if k != 'reason'},
            'duplicate': '{"approved":false,' + RECORD[1:], 'two': RECORD + RECORD,
            'trailing': RECORD + ' ok', 'legacy': dict(approved=True, verdict=record),
            'array': [record],
        }
        for case, value in cases.items():
            with self.subTest(case=case):
                self.env['RECORD'] = value if isinstance(value, str) else json.dumps(value)
                error = self.cli('approved', 'x-1', code=2)
                self.assertIn("press Approve on docket's Pull requests tab for the current head", error)
                self.assertIn(PULL, error)
                self.assertNotIn('gh pr merge', error)
        self.assertNotIn('docket question', self.calls.read_text())

    def test_approved_failed_lookup(self):
        self.approval_build()
        for key in ('ERROR', 'EXIT', 'HANG'):
            with self.subTest(key=key):
                self.env[key] = '2'
                error = self.cli('approved', 'x-1', code=2)
                del self.env[key]
                self.assertNotIn('gh pr merge', error)
                self.assertIn('lookup failed', error)

    def test_approved_pr_state(self):
        self.approval_build()
        self.env['PRS'] = '[]'
        self.assertIn('no pull request', self.cli('approved', 'x-1', code=2))
        self.env.update(PRS=json.dumps([dict(self.pr, state='MERGED')]), ANSWERS='[]')
        self.assertEqual(self.cli('approved', 'x-1'), f'already merged {PULL}\n')

    def test_guard_config_path(self):
        self.env['GUARD'] = json.dumps(dict(config='relative'))
        self.assertIn('config', self.publish(2))
        self.env['GUARD'] = json.dumps(dict(config=str(self.root/'absent.toml')))
        self.assertIn('Outside docket config', self.publish())

    def test_docket_pull_checkout(self):
        self.approval_build()
        for path, reason in ((None, 'watch_only'), (str(self.repo), 'ambiguous'),
                             (str(self.tree), 'tracked'), ('.', 'tracked')):
            self.env['CHECKOUT'] = json.dumps(dict(checkout=path, reason=reason))
            self.assertNotIn('gh pr merge', self.cli('approved', 'x-1', code=2))
        self.assertNotIn('pull show', self.calls.read_text())
        self.env['CHECKOUT'] = json.dumps(dict(checkout=str(self.repo), reason='tracked'))
        self.env['ORIGIN'] = 'not parsed'
        self.assertIn('origin', self.cli('approved', 'x-1', code=2))
        del self.env['ORIGIN']
        self.assertIn(f'--match-head-commit {HEAD}', self.cli('approved', 'x-1'))
        self.assertIn(f'docket pull show {PULL} --json', self.calls.read_text())

    def test_approved_checkout(self):
        self.approval_build()
        for config in ('repos = []', "watch = ['~/demo']"):
            self.config.write_text(config)
            self.assertIn('configured', self.cli('approved', 'x-1', code=2))
        self.config.write_text("repos = ['~/demo']\nwatch = ['~/demo']")
        self.env.update(ORIGIN='https://github.com/demo/other', EXPECTED_GH_REPO='demo/other')
        self.assertIn('pull request does not match checkout origin', self.cli('approved', 'x-1', code=2))
        self.assertIn('gh pr list --repo demo/other', self.calls.read_text())
        self.env.update(ORIGIN='git@github.com:test/demo.git\nother', EXPECTED_GH_REPO='test/demo')
        self.assertIn('single supported GitHub origin', self.cli('approved', 'x-1', code=2))
        self.assertNotIn('pull show', self.calls.read_text())
        self.env['ORIGIN'] = 'ssh://git@github.com/Test/Demo.git'
        self.assertIn(f'--repo Test/Demo --match-head-commit {HEAD}', self.cli('approved', 'x-1'))

    def test_approved_refuses_redirected_explicit_repo(self):
        self.approval_build()
        self.env['GH_TARGET'] = 'https://github.com/other/alpha'
        for target in (('x-1',), ('--pull', PULL)):
            with self.subTest(target=target):
                self.assertIn('gh target', self.cli('approved', *target, code=2))
        self.assertNotIn('pull show', self.calls.read_text())

    def test_approved_records(self):
        self.approval_build()
        (self.docs/'loop.md').unlink()
        self.receipt.unlink()
        self.assertEqual(self.cli('approved', '--pull', PULL),
                         f'approved {PULL}\ngh pr merge 7 --merge --repo test/demo --match-head-commit {HEAD}\n')
        self.env['RECORD'] = RECORD + ' garbage'
        self.assertIn('press Approve', self.cli('approved', '--pull', PULL, code=2))
        for url in (PULL+'/', PULL+'?x', PULL[:-1]+'07', PULL.replace('https:', 'http:')):
            self.assertIn('invalid pull', self.cli('approved', '--pull', url, code=2))
        self.assertIn('gh pr view 7 --repo test/demo', self.calls.read_text())
        self.assertNotIn('gh pr merge', self.calls.read_text())

    def test_unconfigured_owner_line(self):
        self.config.write_text('repos = []')
        self.assertIn('Outside docket config: add this repo to docket, then press Approve on its Pull requests tab.',
                      self.publish())

    def test_unmerged(self):
        for state in ('OPEN', 'CLOSED'):
            self.env['STATE'] = state
            self.assertIn('MERGED', self.cli(*RETIRE, code=2))

    def test_retire_merged_needs_no_open_approval(self):
        self.env['ANSWERS'] = '[]'
        self.cli(*RETIRE)
        self.assertNotIn('question ls', self.calls.read_text())
        self.assertNotIn('pull show', self.calls.read_text())

    def test_keep_still_checks_open_questions(self):
        self.config.write_text('repos = []')
        self.cli(*KEEP, '--step', 'Try demo')
        self.assertEqual(self.status.read_text(), 'open')
        self.assertIn('docket note x-1 needs review', self.calls.read_text())
        self.assertIn('question ls', self.calls.read_text())

    def test_close_removes_only_local_issue_chat_after_close(self):
        chat = dict(address='t3', state='live', cwd=str(self.repo), labels=dict(role='issue-chat', ticket='x-1'))
        kept = [dict(chat, address='far/t3'), dict(chat, address='t4', cwd=str(self.tree)),
                dict(chat, address='t5', labels=dict(role='issue-chat', ticket='x-2'))]
        self.terms.write_text(json.dumps(self.terminals + [chat] + kept))
        out = self.cli(*RETIRE)
        self.assertIn('remove_issue_chats x-1: ok removed t3', out)
        self.assertEqual(json.loads(self.terms.read_text()), kept)
        calls = self.calls.read_text()
        self.assertLess(calls.index('docket close x-1'), calls.index('hc kill t3'))
        self.assertLess(calls.index('hc kill t3'), calls.index('hc rm t3'))

    def test_keep_preserves_issue_chats_including_children_and_scratch(self):
        labels = dict(role='issue-chat', ticket='x-1')
        kept = [dict(address='t3', state='live', cwd=str(self.repo), labels=labels, parent='t1'),
                dict(address='t4', state='finished', labels=dict(labels, scratch='1'))]
        self.terms.write_text(json.dumps(self.terminals + kept))
        self.cli(*KEEP, '--waits-on', 'x-2')
        self.assertEqual(json.loads(self.terms.read_text()), kept)

    def test_finished_scratch(self):
        labels = dict(ticket='x-1', scratch='1')
        self.terminals[1]['labels'] = labels  # also a child: remove only once
        self.terminals.extend(dict(address=t, state='finished', labels=labels) for t in ('t3', 't4'))
        kept = [dict(address='t5', state='live', labels=labels),
                dict(address='t6', state='finished', labels=dict(ticket='x-2')),
                dict(address='t7', state='finished', labels=dict(ticket='x-2', scratch='1'))]
        self.terms.write_text(json.dumps(self.terminals + kept))
        out = self.cli(*RETIRE)
        self.assertEqual(json.loads(self.terms.read_text()), kept)
        self.assertIn('live scratch terminal t5', out)
        self.assertLess(out.index('remove_terminals t1: ok removed t2 t1'),
                        out.index('remove_scratch x-1: ok removed t3 t4'))

    def test_unreadable_scratch_listing(self):
        self.env['FAIL_SCRATCH_LS'] = '1'
        out = self.cli(*RETIRE)
        self.assertIn('cannot list scratch terminals for x-1', out)
        self.assertFalse(self.tree.exists())
        self.assertEqual(self.status.read_text(), 'closed')

    def test_secondary_scratch(self):
        loop = self.docs/'loop.md'
        loop.write_text(loop.read_text().replace('Ticket: x-1', 'Tickets: x-1 x-2'))
        other = dict(address='t3', state='finished', labels=dict(ticket='x-2', scratch='1'))
        self.terms.write_text(json.dumps(self.terminals + [other]))
        self.cli(*RETIRE, '--only-primary')
        self.assertEqual(json.loads(self.terms.read_text()), [other])
        self.cli(*RETIRE)
        self.assertEqual(json.loads(self.terms.read_text()), [])

    def test_scratch_requires_both_labels_at_get(self):
        # Labels changed since the filtered listing. Neither terminal is ours.
        listed = dict(ticket='x-1', scratch='1')
        unrelated = [dict(address='t3', state='finished', listed_labels=listed, labels=dict(ticket='x-1')),
                     dict(address='t4', state='live', listed_labels=listed, labels=dict(scratch='1')),
                     dict(address='t5', state='finished')]
        self.terms.write_text(json.dumps(self.terminals + unrelated))
        self.cli(*RETIRE)
        self.assertEqual(json.loads(self.terms.read_text()), unrelated)

    def test_live_child(self):
        self.terminals[1]['state'] = 'live'
        self.terms.write_text(json.dumps(self.terminals))
        self.assertIn('t2', self.cli(*RETIRE, code=2))

    def test_wrong_terminal(self):
        self.terminals[0]['labels']['ticket'] = 'x-2'
        self.terms.write_text(json.dumps(self.terminals))
        self.assertIn('t1', self.cli(*RETIRE, code=2))

    def test_untracked(self):
        (self.tree/'.pi').symlink_to(self.repo)
        self.cli(*RETIRE, code=2)
        self.publish(2)
        (self.tree/'.pi').unlink()
        (self.tree/'notes').touch()
        self.cli(*RETIRE, code=2)
        self.publish(2)

    def build_without_pr(self):
        with (self.docs/'loop.md').open('a') as loop:
            print('- Base SHA:', self.git(self.tree, 'rev-parse', 'HEAD'), file=loop)
        self.env.update(NO_PR='1', ANSWERS='[]')

    def assert_retired_without_changes(self, out):
        self.assertIn('retired a build with no changes', out)
        self.assertNotIn('gh pr', self.calls.read_text())
        self.assertNotIn('verify_merged', out)
        self.assertIn('sync_main main: ok', out)
        self.assertIn('build_previews build: ok', out)
        self.assertIn('try_it_previews try-it-x-1: ok', out)
        self.assertEqual(self.terms.read_text(), '[]')
        self.assertFalse(self.tree.exists())
        self.assertNotIn('feat/demo', self.git(self.repo, 'branch'))

    def test_no_pr_close_at_base(self):
        self.build_without_pr()
        (self.tree/'.pi').mkdir()
        (self.tree/'.pi/log').touch()
        nested = self.tree/'skills/dispatch/.pi/jev-lens.log'
        nested.parent.mkdir(parents=True)
        nested.touch()
        self.assert_retired_without_changes(self.cli(*RETIRE))
        self.assertEqual(self.status.read_text(), 'closed')
        self.assertEqual((self.repo/'.git/dispatch-closed').read_text(), 'x-1\n')

    def test_close_clears_leftover_go_mark(self):
        self.build_without_pr()
        self.cli(*RETIRE)
        self.assertIn('docket check --clean-closed x-1\n', self.calls.read_text())

    def test_failed_mark_cleanup_does_not_undo_retire(self):
        self.build_without_pr()
        self.env['FAIL_CLEAN'] = '1'
        out = self.cli(*RETIRE)
        self.assertIn('could not clear the Go mark of x-1', out)
        self.assertEqual(self.status.read_text(), 'closed')
        self.assertFalse(self.tree.exists())

    def test_keep_leaves_go_mark(self):
        self.build_without_pr()
        self.cli(*KEEP, '--question', 'Proceed?')
        self.assertNotIn('--clean-closed', self.calls.read_text())

    def test_no_pr_keep_at_base(self):
        self.build_without_pr()
        out = self.cli(*KEEP, '--question', 'Proceed?')
        self.assert_retired_without_changes(out)
        self.assertEqual(self.status.read_text(), 'open')
        self.assertIn('x-1: x-q-123', out)
        calls = self.calls.read_text()
        self.assertEqual(calls.count('docket question new'), 1)
        self.assertNotIn('docket step create', calls)
        self.assertNotIn('docket hold x-1', calls)
        self.assertIn('docket note x-1 needs review', calls)

    def test_no_pr_refuses_even_empty_commit(self):
        self.build_without_pr()
        self.git(self.tree, 'commit', '-q', '--allow-empty', '-m', 'new commit')
        self.assertIn('no pull requests found', self.cli(*RETIRE, code=2))

    def test_no_pr_refuses_dirty_tree(self):
        self.build_without_pr()
        (self.tree/'code').write_text('unsaved')
        self.assertIn('dirty worktree', self.cli(*RETIRE, code=2))

    def test_retire_defers_to_docket_for_open_grandchild(self):
        self.env.update(EPIC='x-0', SIBLING='closed', STALLED='{"finished_epics":[]}')
        self.assertNotIn('finished_epic', self.cli(*RETIRE))

    def test_retire_announces_last_child_once(self):
        self.env.update(EPIC='x-0', SIBLING='closed')
        self.assertIn('finished_epic x-0: all 2 children closed', self.cli(*RETIRE).splitlines())
        self.assertNotIn('finished_epic', self.cli(*RETIRE))
        self.assertNotIn('docket close x-0', self.calls.read_text())

    def test_failed_epic_lookup_does_not_interrupt_retire(self):
        self.env.update(EPIC='x-0', FAIL_LS='1')
        self.assertIn('could not check finished epics', self.cli(*RETIRE))
        self.assertFalse(self.tree.exists())

    def test_retire_with_open_sibling(self):
        self.env.update(EPIC='x-0', SIBLING='open')
        self.assertNotIn('finished_epic', self.cli(*RETIRE))

    def test_retire(self):
        (self.tree/'.pi').mkdir()
        (self.tree/'.pi/log').touch()
        self.publish()
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        out = self.cli(*RETIRE)
        self.assertNotIn('finished_epic', out)
        self.assertIn('build_previews build: ok', out)
        self.assertIn('try_it_previews try-it-x-1: ok', out)
        self.assertIn('remove_terminals t1: ok removed t2 t1', out.splitlines())
        self.assertFalse(self.tree.exists())
        self.assertNotIn('feat/demo', self.git(self.repo, 'branch'))
        self.assertEqual(self.terms.read_text(), '[]')
        self.assertEqual(self.status.read_text(), 'closed')
        self.assertEqual(self.git(self.repo, 'rev-parse', 'HEAD'), self.git(self.remote, 'rev-parse', 'main'))
        self.cli(*RETIRE)
        self.assertEqual(self.calls.read_text().count('docket close'), 1)

    def test_retry(self):
        self.env['FAIL_PREVIEW'] = '1'
        self.assertIn('remaining', self.cli(*RETIRE, code=1))
        self.assertEqual(self.status.read_text(), 'closed')
        self.assertNotIn('hc kill', self.calls.read_text())
        del self.env['FAIL_PREVIEW']
        self.cli(*RETIRE)
        self.assertFalse(self.tree.exists())
        self.assertEqual(self.calls.read_text().count('docket close'), 1)

    def test_hidden_edit(self):
        self.git(self.tree, 'update-index', '--assume-unchanged', 'code')
        (self.tree/'code').write_text('private edit')
        self.cli(*RETIRE, code=2)
        self.assertEqual((self.tree/'code').read_text(), 'private edit')

    def merge_published(self):
        self.publish()
        self.env['PR_HEAD'] = self.git(self.remote, 'rev-parse', 'feat/demo')
        self.base = self.root/'base'
        self.git(self.repo, 'worktree', 'add', '-q', '--detach', self.base, 'main')
        self.git(self.base, 'merge', '-q', '--no-ff', '-m', 'merge PR', 'feat/demo')
        self.env['MERGED_SHA'] = self.git(self.base, 'rev-parse', 'HEAD')
        self.git(self.base, 'push', '-q', 'origin', 'HEAD:main')

    def advance_main(self):
        (self.base/'code').write_text('advanced')
        self.git(self.base, 'commit', '-qam', 'advance main')
        self.git(self.base, 'push', '-q', 'origin', 'HEAD:main')

    def merge_base_locally(self):
        self.git(self.tree, 'merge', '-q', '--no-ff', '-m', 'sync', 'origin/main')
        return self.git(self.tree, 'rev-parse', 'HEAD')

    def test_retire_local_base_merge(self):
        self.merge_published()
        self.advance_main()
        tip = self.merge_base_locally()
        out = self.cli(*RETIRE)
        self.assertEqual(out.count(tip), 1)
        self.assertFalse(self.tree.exists())
        self.assertNotIn('feat/demo', self.git(self.repo, 'branch'))

    def test_retire_two_local_base_merges(self):
        self.merge_published()
        first = self.merge_base_locally()
        self.advance_main()
        second = self.merge_base_locally()
        out = self.cli(*RETIRE)
        self.assertCountEqual([line for line in out.splitlines() if 'accepted local merge' in line],
                              [f'accepted local merge {first}', f'accepted local merge {second}'])
        self.assertFalse(self.tree.exists())

    def assert_local_work_preserved(self):
        tip = self.git(self.tree, 'rev-parse', 'HEAD')
        out = self.cli(*RETIRE, code=1)
        self.assertIn('feat/demo tip not merged into main', out)
        self.assertNotIn('accepted local merge', out)
        self.assertEqual(self.git(self.tree, 'rev-parse', 'HEAD'), tip)
        self.assertEqual(self.status.read_text(), 'in_progress')
        self.assertNotIn('hc kill', self.calls.read_text())

    def test_retire_local_file_change(self):
        self.merge_published()
        (self.tree/'code').write_text('private')
        self.git(self.tree, 'commit', '-qam', 'unpublished')
        self.assert_local_work_preserved()

    def test_retire_local_merge_unpublished_parent(self):
        self.merge_published()
        self.git(self.base, 'commit', '-qm', 'private', '--allow-empty')
        private = self.git(self.base, 'rev-parse', 'HEAD')
        self.git(self.tree, 'merge', '-q', '--no-ff', '-m', 'sync', private)
        self.assert_local_work_preserved()

    def test_retire_local_merge_unrelated_parent(self):
        self.merge_published()
        private = self.git(self.base, 'commit-tree', 'HEAD^{tree}', '-m', 'unrelated')
        self.git(self.tree, 'merge', '-q', '--allow-unrelated-histories', '-m', 'sync', private)
        self.assert_local_work_preserved()

    def test_retire_local_merge_after_empty_commit(self):
        self.merge_published()
        self.git(self.tree, 'commit', '-qm', 'private', '--allow-empty')
        self.merge_base_locally()
        self.assert_local_work_preserved()

    def test_retire_local_merge_new_content(self):
        self.merge_published()
        self.merge_base_locally()
        (self.tree/'code').write_text('private')
        self.git(self.tree, 'commit', '-qa', '--amend', '--no-edit')
        self.assert_local_work_preserved()

    def test_post_merge_commit(self):
        self.publish()
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        self.git(self.tree, 'commit', '-q', '--allow-empty', '-m', 'not merged')
        self.assertIn('not merged', self.cli(*RETIRE, code=1))
        self.assertEqual(self.status.read_text(), 'in_progress')
        self.assertNotIn('hc kill', self.calls.read_text())
        self.assertTrue(self.tree.exists())

    def test_merge_conflict_stays_in_tree(self):
        for repo, value in [(self.repo, 'default'), (self.tree, 'build')]:
            (repo/'code').write_text(value)
            self.git(repo, 'commit', '-qam', value)
        self.git(self.repo, 'push', '-q', 'origin', 'main')
        self.assertIn('failed at merge', self.publish(1))
        self.assertIn('UU code', self.git(self.tree, 'status', '--porcelain'))
        self.assertNotIn('feat/demo', self.git(self.remote, 'branch'))

    def test_sync_failure_keeps_ticket_and_terminal(self):
        (self.tree/'code').write_text('remote')
        self.git(self.tree, 'commit', '-qam', 'remote')
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        (self.repo/'code').write_text('local')
        self.assertIn('failed at sync_main', self.cli(*RETIRE, code=1))
        self.assertEqual(self.status.read_text(), 'in_progress')
        self.assertNotIn('hc kill', self.calls.read_text())

    def test_records_scrub_and_sync(self):
        files = ['questions/q', 'steps/s.json', 'tickets/x-1.md', 'builds/x-1/report.md']
        for name in files:
            path = self.repo/name
            path.parent.mkdir(exist_ok=True)
            path.write_text(f'"{self.tree}"')
        self.cli(*RECORDS)
        for name in files:
            self.assertEqual(self.git(self.remote, 'show', f'chore/x-1-records:{name}'), '"~/build"')
            self.assertEqual((self.repo/name).read_text(), f'"{self.tree}"')
        self.git(self.remote, 'update-ref', 'refs/heads/main', 'chore/x-1-records')
        subprocess.check_output([sys.executable, SCRIPT.with_name('sync-main.py'), '.'],
                                cwd=self.repo, env=self.env)
        self.assertEqual(self.git(self.repo, 'status', '--porcelain'), '')
        for name in files:
            self.assertEqual((self.repo/name).read_text(), '"~/build"')
        (self.repo/files[0]).write_text(f'"{self.tree}"')
        self.assertNotIn(files[0], self.cli('records', '--list'))

    def test_records_list_is_read_only(self):
        self.work_branch()
        (self.repo/'tickets').mkdir()
        (self.repo/'tickets/x-1.md').write_text('ticket')
        (self.repo/'steps').mkdir()
        (self.repo/'steps/s.json').write_text('{}')
        (self.repo/'.git/FETCH_HEAD').unlink(missing_ok=True)

        def snapshot():
            return {p: p.read_bytes() for root in (self.repo, self.remote)
                    for p in root.rglob('*') if p.is_file()}

        before = snapshot()
        out = self.cli('records', '--list', '--folder', 'tickets', '--folder', 'steps')
        self.assertEqual(snapshot(), before)
        self.assertNotIn('gh pr', self.calls.read_text())
        self.assertEqual([line for line in out.splitlines() if '/' in line],
                         ['steps/s.json', 'tickets/x-1.md'])
        for count in ('tickets: 1', 'steps: 1'):
            self.assertIn(count, out)

    def test_records_docs_only_specs(self):
        specs = self.repo/'docs/specs'
        specs.mkdir(parents=True)
        (specs/'demo.md').write_text(f'build at {self.tree}')
        (specs.parent/'other.md').write_text('local')
        out = self.cli('records', '--list', '--folder', 'docs')
        self.assertEqual([line for line in out.splitlines() if '/' in line], ['docs/specs/demo.md'])
        self.assertIn('docs: 1', out)
        self.cli(*RECORDS, '--folder', 'docs')
        self.assertEqual(self.git(self.remote, 'diff', '--name-only', 'main', 'chore/x-1-records'),
                         'docs/specs/demo.md')
        self.git(self.remote, 'update-ref', 'refs/heads/main', 'chore/x-1-records')
        out = subprocess.check_output([sys.executable, SCRIPT.with_name('sync-main.py'), '.'],
                                      cwd=self.repo, env=self.env, text=True)
        self.assertIn('dropped docs/specs/demo.md', out)
        self.assertNotIn('other.md', out)
        self.assertEqual((specs/'demo.md').read_text(), 'build at ~/build')

    def test_records_folder(self):
        self.work_branch()
        (self.docs/'link').symlink_to(self.report)
        (self.repo/'tickets').mkdir()
        (self.repo/'tickets/x-1.md').write_text('ticket')
        self.cli(*RECORDS, '--folder', 'tickets')
        self.assertEqual(self.git(self.remote, 'diff', '--name-only', 'work', 'chore/x-1-records'),
                         'tickets/x-1.md')
        body = (self.root/'body').read_text()
        self.assertIn('tickets: 1', body)
        self.assertNotIn('builds: 3', body)

    def test_no_records(self):
        self.git(self.repo, 'add', 'builds')
        self.git(self.repo, 'commit', '-qm', 'records')
        self.git(self.repo, 'push', '-q', 'origin', 'main')
        self.assertIn('nothing', self.cli(*RECORDS, code=2))

    def test_records(self):
        (self.repo / 'steps').mkdir()
        (self.repo / 'steps/s.json').write_text('{"state":"done"}')
        for filename in ('tickets/x-1.md', 'questions/q', 'builds/x-1/evidence/private', 'other'):
            path = self.repo / filename
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('---\nid: x-1\nstatus: closed\n---\n')
        (self.repo/'code').write_text('local')
        before = self.git(self.repo, 'status', '--porcelain')
        self.assertIn(URL, self.cli(*RECORDS))
        self.assertEqual(self.git(self.repo, 'status', '--porcelain'), before)
        self.assertEqual(self.git(self.remote, 'log', '-1', '--format=%B', 'chore/x-1-records'),
                         'docs(x-1): coordinator records')
        self.assertEqual(self.git(self.remote, 'diff', '--name-only', 'main', 'chore/x-1-records').splitlines(),
                         ['builds/x-1/loop.md', 'builds/x-1/pr.md', 'builds/x-1/report.md',
                          'questions/q', 'steps/s.json', 'tickets/x-1.md'])
        body = (self.root/'body').read_text()
        for text in ('## Summary', '## Evidence', '## Merge Danger', 'x-1', 'builds: 3', 'steps: 1'):
            self.assertIn(text, body)
        self.assertTrue(body.rstrip().endswith(FOOTER))
        self.assertEqual(self.git(self.repo, 'worktree', 'list').count('\n'), 1)

    def test_open_pull_records_previous_head(self):
        old = '1' * 40
        env = dict(self.env, PRS=json.dumps([dict(OPEN, headRefOid=old)]))
        code = ('import json, sys, types; sys.path.insert(0, sys.argv[1]); import closeout; '
                'a = types.SimpleNamespace(repo="test/demo", branch="feat/demo", base="main", linked=False); '
                'url = closeout.open_pull(a); '
                'print(json.dumps(dict(url=url, previous_head=getattr(a, "previous_head", None))))')
        p = subprocess.run([sys.executable, '-S', '-c', code, str(SCRIPT.parent)],
                           cwd=self.repo, env=env, text=True, capture_output=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout), dict(url=URL, previous_head=old))

    def test_post_pull_request_waits_for_late_head(self):
        old, new = '1' * 40, '2' * 40
        result, reads = _run_post_pull_request(
            self, URL, old, [dict(OPEN, headRefOid=old), dict(OPEN, headRefOid=new)],
            head=new, base='main', repo='test/demo', linked=False)
        self.assertTrue(result['ok'], result)
        self.assertEqual(reads, 2)
        self.assertEqual(len(result['sleeps']), 1)
        self.assertGreater(result['elapsed'], 0)

    def test_post_pull_request_never_updates_head_fails(self):
        old, new = '1' * 40, '2' * 40
        result, reads = _run_post_pull_request(
            self, URL, old, [dict(OPEN, headRefOid=old)],
            head=new, base='main', repo='test/demo', linked=False)
        self.assertFalse(result['ok'])
        self.assertEqual(result['error'], 'wrong PR head')
        self.assertGreater(reads, 1)
        self.assertLessEqual(result['elapsed'], 30)
        self.assertGreaterEqual(result['elapsed'], 28)

    def test_post_pull_request_unexpected_head_and_branch_fail_immediately(self):
        old, new, other = '1' * 40, '2' * 40, '3' * 40
        for label, views, expected_reads, expected_sleeps in (
            ('unexpected first', [dict(OPEN, headRefOid=other)], 1, 0),
            ('unexpected after old', [dict(OPEN, headRefOid=old), dict(OPEN, headRefOid=other)], 2, 1),
            ('changed branch', [dict(OPEN, headRefName='other', headRefOid=old)], 1, 0),
        ):
            with self.subTest(label):
                result, reads = _run_post_pull_request(
                    self, URL, old, views,
                    head=new, base='main', repo='test/demo', linked=False)
                self.assertFalse(result['ok'])
                self.assertEqual(result['error'], 'wrong PR head')
                self.assertEqual(reads, expected_reads)
                self.assertEqual(len(result['sleeps']), expected_sleeps)

    def test_post_pull_request_new_pr_does_not_wait(self):
        old, new = '1' * 40, '2' * 40
        result, reads = _run_post_pull_request(
            self, None, None, [dict(OPEN, headRefOid=old), dict(OPEN, headRefOid=new)],
            head=new, base='main', repo='test/demo', linked=False)
        self.assertFalse(result['ok'])
        self.assertEqual(result['error'], 'wrong PR head')
        self.assertEqual(reads, 1)
        self.assertEqual(result['sleeps'], [])
        result, reads = _run_post_pull_request(
            self, None, None, [dict(OPEN, headRefOid=new)],
            head=new, base='main', repo='test/demo', linked=False)
        self.assertTrue(result['ok'], result)
        self.assertEqual(reads, 1)
        self.assertEqual(result['sleeps'], [])


class LinkedPublishTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.repo = self.root / 'demo'
        self.code_repo = self.root / 'code'
        self.code_tree = self.root / 'code-build'
        self.code_remote = self.root / 'code-origin.git'
        self.url = 'https://github.com/test/code/pull/1'
        self.env = dict(os.environ, HOME=str(self.root), XDG_CONFIG_HOME=str(self.root), XDG_DATA_HOME=str(self.root),
                        GIT_CONFIG_NOSYSTEM='1', GIT_ALLOW_PROTOCOL='file', GH_REPO='unrelated/default',
                        EXPECTED_GH_REPO='test/code', ORIGIN_GIT=str(self.code_remote),
                        PATH=f'{self.root}:/usr/bin:/bin', URL=self.url, ANSWERS='[]',
                        BRANCHES=json.dumps(dict(work_branch='develop', default_branch='main',
                                                 code_repo=str(self.code_repo))))
        self.env.pop('COORDINATOR_HARNESS', None)
        self.env.pop('HC_TERMINAL_ID', None)
        for name in ('docket', 'hc', 'devserve', 'gh', 'pi'):
            exe = self.root / name
            exe.write_text(f'#!{sys.executable}\n' + FAKE)
            exe.chmod(0o755)
        git = self.root / 'git'
        git.write_text('''#!/bin/sh
case "$*" in
    'remote get-url --all origin')
        case "$PWD" in
            "$HOME/code"|"$HOME/code-build") echo "${CODE_ORIGIN-git@github.com:test/code.git}" ;;
            *) echo "error: No such remote 'origin'" >&2; exit 2 ;;
        esac ;;
    'remote get-url --push --all origin')
        case "$PWD" in
            "$HOME/code"|"$HOME/code-build") echo "${CODE_PUSH_ORIGIN-${CODE_ORIGIN-git@github.com:test/code.git}}" ;;
            *) echo "error: No such remote 'origin'" >&2; exit 2 ;;
        esac ;;
    push\ *)
        echo "$*" >> "$HOME/pushes"
        exec /usr/bin/git "$@" ;;
    *) exec /usr/bin/git "$@" ;;
esac
''')
        git.chmod(0o755)
        self.config = self.root / 'docket-config/docket/config.toml'
        self.config.parent.mkdir(parents=True)
        self.env['XDG_CONFIG_HOME'] = str(self.config.parent.parent)
        self.config.write_text("repos = ['~/demo']\n")
        self.calls = self.root / 'calls'
        self.calls.touch()
        self.status = self.root / 'status'
        self.status.write_text('in_progress')
        self.terms = self.root / 'terms'
        self.terms.write_text(json.dumps([dict(address='t1', name='build', state='live',
                                               cwd=str(self.code_tree), labels={'ticket': 'x-1'})]))
        # Ticket repo: NO remote at all.
        self.git(self.root, 'init', '-qb', 'main', self.repo)
        self.git(self.repo, 'config', 'user.name', 'test')
        self.git(self.repo, 'config', 'user.email', 'test@example.org')
        (self.repo / 'docket.toml').write_text(f'code_repo = "{self.code_repo}"\nwork_branch = "develop"\n')
        (self.repo / 'tickets').mkdir()
        (self.repo / 'tickets/x-1.md').write_text('---\nid: x-1\nstatus: in_progress\n---\n')
        self.git(self.repo, 'add', '.')
        self.git(self.repo, 'commit', '-qm', 'ticket init')
        # Code repo with bare origin, main + develop, and feature worktree.
        self.git(self.root, 'init', '-qb', 'main', '--bare', self.code_remote)
        self.git(self.root, 'init', '-qb', 'main', self.code_repo)
        self.git(self.code_repo, 'config', 'user.name', 'test')
        self.git(self.code_repo, 'config', 'user.email', 'test@example.org')
        self.git(self.code_repo, 'remote', 'add', 'origin', self.code_remote)
        (self.code_repo / 'app.txt').write_text('base\n')
        self.git(self.code_repo, 'add', '.')
        self.git(self.code_repo, 'commit', '-qm', 'init')
        self.git(self.code_repo, 'push', '-q', 'origin', 'main')
        self.git(self.code_repo, 'switch', '-qc', 'develop')
        (self.code_repo / 'dev.txt').write_text('develop\n')
        self.git(self.code_repo, 'add', '.')
        self.git(self.code_repo, 'commit', '-qm', 'develop base')
        self.git(self.code_repo, 'push', '-q', 'origin', 'develop')
        self.git(self.code_repo, 'switch', '-q', 'main')
        self.git(self.code_repo, 'worktree', 'add', '-qb', 'feat/x-1-demo', self.code_tree, 'develop')
        (self.code_tree / 'feature.txt').write_text('feature\n')
        self.git(self.code_tree, 'add', '.')
        self.git(self.code_tree, 'commit', '-qm', 'feature work')
        # Build docs live in the ticket repo.
        self.docs = self.repo / 'builds/x-1'
        self.docs.mkdir(parents=True)
        self.report = self.docs / 'report.md'
        self.report.write_text('tested')
        self.body = self.docs / 'pr.md'
        self.body.write_text(f'## Summary\nDemo\n## Evidence\nTests\n## Merge Danger\nLow\n{FOOTER}\n')
        (self.docs / 'loop.md').write_text(f'''# Loop: x-1
- Ticket: x-1
- Build name: build
- Branch: feat/x-1-demo
- Worktree: {self.code_tree}
- Terminal: t1 (launched today)
- Report: {self.report}
''')

    def git(self, cwd, *args):
        return subprocess.check_output(['git', *args], cwd=cwd, env=self.env, text=True).strip()

    def cli(self, *args, code=0):
        p = subprocess.run([sys.executable, '-S', SCRIPT, *args], cwd=self.repo, env=self.env,
                           text=True, capture_output=True)
        output = p.stdout + p.stderr
        self.assertEqual(p.returncode, code, output)
        if code == 2:
            self.assertIn('refused', output.lower())
        return output

    def resolve(self, branches=None):
        env = dict(self.env)
        if branches is None:
            env.pop('BRANCHES', None)
        else:
            env['BRANCHES'] = branches
        code = ('import json, sys; sys.path.insert(0, sys.argv[1]); import closeout; '
                't = closeout.resolve_publish_target(); '
                'print(json.dumps(None if t is None else {k: str(v) for k, v in t.items()}))')
        return subprocess.run([sys.executable, '-S', '-c', code, str(SCRIPT.parent)],
                              cwd=self.repo, env=env, text=True, capture_output=True)

    def test_resolve_publish_target(self):
        # Legacy docket (no branch command) and unlinked docket return None.
        p = self.resolve(None)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout), None)
        p = self.resolve(json.dumps(dict(work_branch='develop', default_branch='main')))
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout), None)
        # Linked docket returns code_repo, default_branch, work_branch.
        p = self.resolve(self.env['BRANCHES'])
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout),
                         dict(code_repo=str(self.code_repo), default_branch='main', work_branch='develop'))
        # Missing work_branch or relative code_repo is refused.
        for bad in (
            json.dumps(dict(default_branch='main', code_repo=str(self.code_repo))),
            json.dumps(dict(work_branch='', default_branch='main', code_repo=str(self.code_repo))),
            json.dumps(dict(work_branch='develop', default_branch='main', code_repo='relative/path')),
        ):
            p = self.resolve(bad)
            self.assertNotEqual(p.returncode, 0, bad)

    def test_linked_refuses_regate_and_pull_approval(self):
        for args in (
            ('regate', 'x-1', '--gate', 'true'),
            ('approved', '--pull', self.url),
        ):
            out = self.cli(*args, code=2)
            self.assertIn('sk-18v' if args[0] == 'regate' else 'build with a gate run', out)
        self.assertNotIn('gh ', self.calls.read_text())

    def verdict(self, **fields):
        return dict(dict(version=1, pull=self.url, head=self.head, approved=True, reason='owner_approved',
                         approved_at='2026-12-17T01:00:00Z'), **fields)

    def publish_linked(self):
        # A gated, pushed, open linked pull request that docket has approved for its head.
        self.cli(*PUBLISH, '--gate', 'true')
        self.head = self.git(self.code_tree, 'rev-parse', 'HEAD')
        self.pull = dict(url=self.url, state='OPEN', baseRefName='develop', headRefName='feat/x-1-demo',
                         headRefOid=self.head, isCrossRepository=False, statusCheckRollup=[])
        self.env.update(PRS=json.dumps([self.pull]), PR_HEAD_REF='feat/x-1-demo',
                        RECORD=json.dumps(self.verdict()))
        self.calls.write_text('')

    def merge_on_origin(self):
        other = self.root / 'merger'
        self.git(self.root, 'clone', '-qb', 'develop', self.code_remote, other)
        self.git(other, 'config', 'user.name', 'other')
        self.git(other, 'config', 'user.email', 'other@example.org')
        self.git(other, 'merge', '-q', '--no-ff', '-m', 'merge feat/x-1-demo', 'origin/feat/x-1-demo')
        self.git(other, 'push', '-q', 'origin', 'develop')
        return self.git(self.code_remote, 'rev-parse', 'refs/heads/develop')

    def test_linked_approved_prints_pinned_command(self):
        self.publish_linked()
        command = f'gh pr merge 1 --merge --repo test/code --match-head-commit {self.head}'
        self.assertEqual(self.cli('approved', 'x-1'), f'approved {self.url}\n{command}\n')
        calls = self.calls.read_text()
        self.assertIn(f'docket pull show {self.url} --json', calls)
        self.assertNotIn('gh pr merge', calls)

    def test_linked_approval_refusals_name_the_reason(self):
        self.publish_linked()
        base_env = dict(self.env)
        receipt = json.loads((self.docs / 'gates.json').read_text())
        cases = {
            'changed target': (dict(PRS=json.dumps([dict(self.pull, baseRefName='main')])), 'target branch changed'),
            'unrecorded': (dict(RECORD=json.dumps(self.verdict(approved=False, reason='unrecorded'))),
                           'not recorded in docket'),
            'new commit': (dict(RECORD=json.dumps(self.verdict(head='b' * 40))), 'new commit after approval'),
            'stale approval': (dict(RECORD=json.dumps(self.verdict(approved=False, reason='stale'))),
                               'approval is stale'),
            'missing approval': (dict(RECORD=json.dumps(self.verdict(approved=False, reason='missing'))),
                                 'approval is missing'),
            'checks failed': (dict(PRS=json.dumps([dict(self.pull, statusCheckRollup=[
                dict(status='COMPLETED', conclusion='FAILURE')])])), 'PR checks missing, pending or failed'),
            'github error': (dict(GH_VIEW_FAIL='1'), 'GitHub error reading'),
        }
        for name, (env, expected) in cases.items():
            with self.subTest(name):
                self.env = dict(base_env, **env)
                error = self.cli('approved', 'x-1', code=2)
                self.assertIn(expected, error)
                self.assertNotIn('gh pr merge', error)
        gate_cases = {
            'no gate run': (None, 'no gate run for'),
            'failed gate': (dict(receipt, gates=[dict(receipt['gates'][0], exit=7)]), 'invalid gates'),
            'stale gate': (dict(receipt, stale=True), 'gate run is stale'),
        }
        for name, (gates, expected) in gate_cases.items():
            with self.subTest(name):
                self.env = dict(base_env)
                if gates is None:
                    (self.docs / 'gates.json').unlink()
                else:
                    (self.docs / 'gates.json').write_text(json.dumps(gates))
                error = self.cli('approved', 'x-1', code=2)
                self.assertIn(expected, error)
                self.assertNotIn('gh pr merge', error)
        (self.docs / 'gates.json').write_text(json.dumps(receipt))
        self.env = dict(base_env)
        self.advance_remote_work()
        error = self.cli('approved', 'x-1', code=2)
        self.assertIn('work branch moved since the gate run', error)
        self.assertNotIn('gh pr merge', error)

    def test_linked_queue_prints_pinned_command(self):
        self.publish_linked()
        self.env['RECORD'] = json.dumps(self.verdict())
        out = self.cli('queue', '--gate')
        self.assertIn(f'gh pr merge 1 --merge --repo test/code --match-head-commit {self.head}', out)
        # An unrecorded pull request is skipped, not allowed to abort the queue.
        self.env['RECORD'] = json.dumps(self.verdict(approved=False, reason='unrecorded'))
        self.assertNotIn('gh pr merge', self.cli('queue', '--gate'))

    def retire_merged(self, *, base='develop', merged=None):
        self.publish_linked()
        merge = self.merge_on_origin() if merged is None else merged
        self.env.update(PR_BASE=base, PR_HEAD=self.head, MERGED_SHA=merge)
        self.calls.write_text('')

    def test_linked_retire_closes_after_merge(self):
        self.retire_merged()
        self.cli(*RETIRE)
        self.assertEqual(self.status.read_text(), 'closed')
        self.assertNotIn('step create', self.calls.read_text())
        self.assertFalse(self.code_tree.exists())
        self.assertFalse(self.git(self.code_repo, 'branch', '--list', 'feat/x-1-demo'))
        self.assertIn('gh pr view feat/x-1-demo --repo test/code', self.calls.read_text())

    def test_linked_retire_refusals_leave_ticket_open(self):
        self.retire_merged()
        base_env = dict(self.env)
        cases = {
            'not merged': (dict(STATE='OPEN'), 'need a MERGED pull request'),
            'changed target': (dict(PR_BASE='main'), 'target branch changed'),
            'merge not on work branch': (dict(MERGED_SHA='d' * 40), 'merge commit is not on origin/develop'),
            'merged head not in merge': (dict(PR_HEAD='c' * 40), 'merged head is not in the merge commit'),
            'github error': (dict(GH_VIEW_FAIL='1'), 'GitHub error reading feat/x-1-demo'),
        }
        for name, (env, expected) in cases.items():
            with self.subTest(name):
                self.env = dict(base_env, **env)
                error = self.cli(*RETIRE, code=2)
                self.assertIn(expected, error)
                self.assertNotEqual(self.status.read_text(), 'closed')
                self.assertNotIn('docket close', self.calls.read_text())
                self.assertTrue(self.code_tree.exists())

    def test_linked_retire_files_staging_step_from_pr_body(self):
        self.retire_merged()
        self.body.write_text(f'## Summary\nDemo\n## Evidence\nTests\n'
                             f'## Staging check\nOpen checkout on staging and confirm the new total.\n'
                             f'## Merge Danger\nLow\n{FOOTER}\n')
        self.cli(*RETIRE)
        calls = self.calls.read_text()
        self.assertIn('step create Staging check: Open checkout on staging and confirm the new total.', calls)
        self.assertEqual(self.status.read_text(), 'closed')

    def test_linked_retire_files_staging_step_from_ticket_body(self):
        self.retire_merged()
        (self.root / 'notes').write_text('## Staging check\nCheck the receipt emails on staging.\n## Touches\nEmails\n')
        self.cli(*RETIRE)
        self.assertIn('step create Staging check: Check the receipt emails on staging.', self.calls.read_text())
        self.assertEqual(self.status.read_text(), 'closed')

    def test_linked_retire_no_step_when_staging_is_none(self):
        self.retire_merged()
        self.body.write_text(f'## Summary\nDemo\n## Evidence\nTests\n## Staging check\nNone.\n'
                             f'## Merge Danger\nLow\n{FOOTER}\n')
        self.cli(*RETIRE)
        self.assertNotIn('step create', self.calls.read_text())
        self.assertEqual(self.status.read_text(), 'closed')

    def advance_remote_work(self, filename='upstream.txt', content='from develop\n'):
        # Advance origin/develop via a separate clone so code_repo does not have it yet.
        other = self.root / 'other-clone'
        if not other.exists():
            self.git(self.root, 'clone', '-qb', 'develop', self.code_remote, other)
            self.git(other, 'config', 'user.name', 'other')
            self.git(other, 'config', 'user.email', 'other@example.org')
        (other / filename).write_text(content)
        self.git(other, 'add', filename)
        self.git(other, 'commit', '-qm', f'advance {filename}')
        self.git(other, 'push', '-q', 'origin', 'develop')
        return self.git(self.code_remote, 'rev-parse', 'refs/heads/develop')

    def test_linked_publish_happy_path(self):
        origin_dev = self.advance_remote_work()
        origin_main = self.git(self.code_remote, 'rev-parse', 'refs/heads/main')
        code_head_before = self.git(self.code_repo, 'rev-parse', 'HEAD')
        code_dev_ref_before = self.git(self.code_repo, 'rev-parse', 'refs/remotes/origin/develop')
        feature_tip = self.git(self.code_tree, 'rev-parse', 'HEAD')
        (self.root / 'pushes').unlink(missing_ok=True)
        gate = ('test -f upstream.txt && test -f feature.txt '
                '&& test ! -e tickets/x-1.md && test ! -e builds/x-1/pr.md '
                '&& pwd > "$HOME/gate-cwd"')
        out = self.cli(*PUBLISH, '--gate', gate)
        self.assertIn(self.url, out)
        # Feature branch gained no merge commit; pushed tip equals feature_tip.
        self.assertEqual(self.git(self.code_tree, 'rev-parse', 'HEAD'), feature_tip)
        self.assertEqual(self.git(self.code_remote, 'rev-parse', 'refs/heads/feat/x-1-demo'), feature_tip)
        # Only the feature branch was pushed, never with force, and work/default branches are untouched.
        pushes = (self.root / 'pushes').read_text().splitlines()
        self.assertEqual(len(pushes), 1, pushes)
        self.assertIn('feat/x-1-demo', pushes[0])
        self.assertNotIn('--force', pushes[0])
        self.assertNotIn(' -f', pushes[0])
        self.assertNotIn('+', pushes[0])
        self.assertEqual(self.git(self.code_remote, 'rev-parse', 'refs/heads/develop'), origin_dev)
        self.assertEqual(self.git(self.code_remote, 'rev-parse', 'refs/heads/main'), origin_main)
        # No ticket or build files reached the code repo.
        files = self.git(self.code_remote, 'ls-tree', '-r', '--name-only', 'refs/heads/feat/x-1-demo').splitlines()
        self.assertEqual(sorted(files), ['app.txt', 'dev.txt', 'feature.txt'])
        # code_repo stayed read-only (HEAD and origin/develop tracking ref unchanged).
        self.assertEqual(self.git(self.code_repo, 'rev-parse', 'HEAD'), code_head_before)
        self.assertEqual(self.git(self.code_repo, 'rev-parse', 'refs/remotes/origin/develop'), code_dev_ref_before)
        # Throwaway worktree was outside both repos and removed afterwards.
        gate_cwd = Path((self.root / 'gate-cwd').read_text().strip()).resolve()
        self.assertNotIn(self.repo, gate_cwd.parents)
        self.assertNotIn(self.code_repo, gate_cwd.parents)
        self.assertFalse(gate_cwd.exists())
        self.assertEqual(len(self.git(self.code_repo, 'worktree', 'list', '--porcelain').split('\n\n')), 2)
        # PR opened in code repo against develop with pr.md body; records stay in ticket folder.
        self.assertIn('gh pr create --base develop --head feat/x-1-demo --repo test/code', self.calls.read_text())
        self.assertEqual((self.root / 'body').read_text(), self.body.read_text())
        receipt = json.loads((self.docs / 'gates.json').read_text())
        self.assertEqual(receipt['base'], origin_dev)
        self.assertEqual(receipt['tip'], feature_tip)
        self.assertEqual(receipt['gates'][0]['exit'], 0)
        self.assertEqual(json.loads((self.root / 'holds').read_text())['x-1']['waits_on'], self.url)

    def test_linked_publish_conflict_stops_before_push_and_names_files(self):
        self.advance_remote_work('app.txt', 'from develop\n')
        self.advance_remote_work('dev.txt', 'develop changed\n')
        (self.code_tree / 'app.txt').write_text('from feature\n')
        (self.code_tree / 'dev.txt').write_text('feature changed\n')
        self.git(self.code_tree, 'add', 'app.txt', 'dev.txt')
        self.git(self.code_tree, 'commit', '-qm', 'conflicting edits')
        feature_tip = self.git(self.code_tree, 'rev-parse', 'HEAD')
        (self.root / 'pushes').unlink(missing_ok=True)
        out = self.cli(*PUBLISH, '--gate', 'true', code=1)
        self.assertIn('app.txt', out)
        self.assertIn('dev.txt', out)
        self.assertFalse((self.root / 'pushes').exists())
        self.assertFalse(self.git(self.code_remote, 'branch', '--list', 'feat/demo'))
        self.assertNotIn('gh pr create', self.calls.read_text())
        self.assertFalse((self.docs / 'gates.json').exists())
        self.assertTrue((self.docs / 'gate-fail-1.log').is_file())
        self.assertEqual(self.git(self.code_tree, 'rev-parse', 'HEAD'), feature_tip)
        self.assertEqual(len(self.git(self.code_repo, 'worktree', 'list', '--porcelain').split('\n\n')), 2)

    def test_linked_publish_refuses_evidence_manifest(self):
        evidence = self.docs / 'evidence'
        evidence.mkdir()
        (evidence / 'manifest.json').write_text('[]')
        (self.root / 'pushes').unlink(missing_ok=True)
        out = self.cli(*PUBLISH, '--gate', 'true', code=2)
        self.assertIn('sk-w5j', out)
        self.assertFalse((self.root / 'pushes').exists())
        self.assertNotIn('gh pr', self.calls.read_text())

    def write_body(self, picture):
        self.body.write_text(f'## Summary\nDemo\n## Evidence\n![after]({picture})\n## Merge Danger\nLow\n{FOOTER}\n')

    def test_linked_publish_keeps_local_pictures_out_of_pr_assets(self):
        (self.docs / 'after.png').write_bytes(b'\x89PNG\r\n\x1a\nafter')
        self.write_body('builds/x-1/after.png')
        (self.root / 'pushes').unlink(missing_ok=True)
        self.cli(*PUBLISH, '--gate', 'true')
        # Only the feature branch is pushed; no pr-assets branch, file or upload exists anywhere.
        pushes = (self.root / 'pushes').read_text().splitlines()
        self.assertEqual(len(pushes), 1, pushes)
        self.assertIn('feat/x-1-demo', pushes[0])
        self.assertFalse(self.git(self.code_remote, 'branch', '--list', 'pr-assets'))
        self.assertNotIn('pr-assets', self.git(self.code_remote, 'for-each-ref', '--format=%(refname)'))
        self.assertNotIn('after.png', self.git(self.code_remote, 'ls-tree', '-r', '--name-only', 'refs/heads/feat/x-1-demo'))
        # The picture stays in the ticket checkout, uncommitted, and the posted body names it by path.
        self.assertNotIn('builds/x-1/after.png', self.git(self.repo, 'ls-files'))
        self.assertEqual((self.root / 'body').read_text(), self.body.read_text())
        self.assertIn('gh pr create', self.calls.read_text())

    def test_linked_publish_missing_local_picture_stops_and_names_path(self):
        self.write_body('builds/x-1/missing.png')
        (self.root / 'pushes').unlink(missing_ok=True)
        out = self.cli(*PUBLISH, '--gate', 'true', code=2)
        self.assertIn('builds/x-1/missing.png', out)
        self.assertFalse((self.root / 'pushes').exists())
        self.assertNotIn('gh pr', self.calls.read_text())

    def test_linked_publish_refuses_url_and_escaping_pictures(self):
        (self.docs / 'after.png').write_bytes(b'\x89PNG\r\n\x1a\nafter')
        (self.root / 'outside.png').write_bytes(b'\x89PNG\r\n\x1a\nout')
        url = f'https://github.com/test/code/blob/{"a" * 40}/x-1/badge/after.png?raw=true'
        for bad in (url, '../outside.png', 'builds/../../outside.png', '/etc/hosts.png',
                    'builds/x-1/after.jpg', 'builds\\x-1\\after.png', 'builds/x-1/my after.png',
                    'file:///tmp/after.png'):
            self.write_body(bad)
            (self.root / 'pushes').unlink(missing_ok=True)
            self.cli(*PUBLISH, '--gate', 'true', code=2)
            self.assertFalse((self.root / 'pushes').exists(), bad)
            self.assertNotIn('gh pr', self.calls.read_text())
        self.body.write_text(f'## Summary\nDemo\n## Evidence\n<img src="builds/x-1/after.png">\n## Merge Danger\nLow\n{FOOTER}\n')
        self.cli(*PUBLISH, '--gate', 'true', code=2)

    def test_linked_verify_images_checks_local_paths_only(self):
        (self.docs / 'look').mkdir()
        (self.docs / 'look/after.png').write_bytes(b'\x89PNG\r\n\x1a\nlook')
        report = self.docs / 'design-report.md'
        (self.root / 'pushes').unlink(missing_ok=True)
        code = ('import sys, types; sys.path.insert(0, sys.argv[1]); import closeout; '
                'a = types.SimpleNamespace(report="builds/x-1/design-report.md", tickets=["x-1"]); '
                'closeout.verify_images(a); print("ok")')
        def verify(text):
            report.write_text(text)
            return subprocess.run([sys.executable, '-S', '-c', code, str(SCRIPT.parent)], cwd=self.repo,
                                  env=self.env, text=True, capture_output=True)
        p = verify('Image: builds/x-1/look/after.png\n')
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn('ok', p.stdout)
        self.assertFalse((self.root / 'pushes').exists())
        p = verify('Image: builds/x-1/look/missing.png\n')
        self.assertNotEqual(p.returncode, 0)
        self.assertIn('builds/x-1/look/missing.png', p.stderr)
        p = verify('Image: https://github.com/test/code/blob/' + 'b' * 40 + '/x-1/look/after.png?raw=true\n')
        self.assertNotEqual(p.returncode, 0)

    def test_linked_publish_gate_failure_cleans_up_trial_worktree(self):
        (self.docs / 'gates.json').write_text('{"stale":true}\n')
        (self.root / 'pushes').unlink(missing_ok=True)
        out = self.cli(*PUBLISH, '--gate', 'pwd > "$HOME/gate-cwd"; exit 7', code=1)
        self.assertIn('gate-fail-1.log', out)
        self.assertFalse((self.docs / 'gates.json').exists())
        self.assertTrue((self.docs / 'gate-fail-1.log').is_file())
        self.assertFalse((self.root / 'pushes').exists())
        self.assertNotIn('gh pr create', self.calls.read_text())
        gate_cwd = Path((self.root / 'gate-cwd').read_text().strip()).resolve()
        self.assertFalse(gate_cwd.exists())
        self.assertEqual(len(self.git(self.code_repo, 'worktree', 'list', '--porcelain').split('\n\n')), 2)

    def test_linked_publish_refuses_work_or_default_branch(self):
        (self.root / 'pushes').unlink(missing_ok=True)
        for bad_branch in ('develop', 'main'):
            (self.docs / 'loop.md').write_text(f'''# Loop: x-1
- Ticket: x-1
- Build name: build
- Branch: {bad_branch}
- Worktree: {self.code_tree}
- Terminal: t1 (launched today)
- Report: {self.report}
''')
            out = self.cli(*PUBLISH, '--gate', 'true', code=2)
            self.assertIn('default branch or work branch', out)
        self.assertFalse((self.root / 'pushes').exists())
        self.assertNotIn('gh pr', self.calls.read_text())

    def test_linked_publish_updates_existing_pr(self):
        self.cli(*PUBLISH, '--gate', 'true')
        feature_tip = self.git(self.code_tree, 'rev-parse', 'HEAD')
        pr = dict(url=self.url, state='OPEN', baseRefName='develop',
                  headRefName='feat/x-1-demo', headRefOid=feature_tip, isCrossRepository=False)
        self.env['PRS'] = json.dumps([pr])
        self.calls.write_text('')
        updated = f'## Summary\nUpdated body\n## Evidence\nTests\n## Merge Danger\nLow\n{FOOTER}\n'
        self.body.write_text(updated)
        self.cli(*PUBLISH, '--gate', 'true')
        calls = self.calls.read_text()
        self.assertNotIn('gh pr create', calls)
        self.assertIn(f'gh pr edit {self.url}', calls)
        self.assertEqual((self.root / 'body').read_text(), updated)

    def test_linked_publish_never_force_pushes_diverged_branch(self):
        # Create a divergent commit on origin/feat/x-1-demo.
        other = self.root / 'diverge-clone'
        self.git(self.root, 'clone', '-qb', 'develop', self.code_remote, other)
        self.git(other, 'config', 'user.name', 'other')
        self.git(other, 'config', 'user.email', 'other@example.org')
        self.git(other, 'switch', '-qc', 'feat/x-1-demo')
        (other / 'other.txt').write_text('remote only\n')
        self.git(other, 'add', 'other.txt')
        self.git(other, 'commit', '-qm', 'remote diverge')
        self.git(other, 'push', '-q', 'origin', 'feat/x-1-demo')
        remote_tip = self.git(self.code_remote, 'rev-parse', 'refs/heads/feat/x-1-demo')
        self.cli(*PUBLISH, '--gate', 'true', code=1)
        self.assertEqual(self.git(self.code_remote, 'rev-parse', 'refs/heads/feat/x-1-demo'), remote_tip)
        self.assertNotIn('gh pr create', self.calls.read_text())

    def test_linked_publish_rejects_moved_work_branch_before_push(self):
        # Advance origin/develop while the gate runs.
        other = self.root / 'mover-clone'
        self.git(self.root, 'clone', '-qb', 'develop', self.code_remote, other)
        self.git(other, 'config', 'user.name', 'other')
        self.git(other, 'config', 'user.email', 'other@example.org')
        (self.root / 'pushes').unlink(missing_ok=True)
        gate = (f'echo moved > "{other}/moved.txt" '
                f'&& /usr/bin/git -C "{other}" add moved.txt '
                f'&& /usr/bin/git -C "{other}" commit -qm moved '
                f'&& /usr/bin/git -C "{other}" push -q origin develop')
        out = self.cli(*PUBLISH, '--gate', gate, code=1)
        self.assertIn('base moved', out)
        self.assertFalse((self.root / 'pushes').exists())
        self.assertFalse(self.git(self.code_remote, 'branch', '--list', 'feat/x-1-demo'))
        self.assertNotIn('gh pr create', self.calls.read_text())

    def test_linked_post_pull_request_waits_for_late_head(self):
        old, new = '1' * 40, '2' * 40
        base_open = dict(url=self.url, state='OPEN', baseRefName='develop',
                         headRefName='feat/demo', isCrossRepository=False)
        result, reads = _run_post_pull_request(
            self, self.url, old, [dict(base_open, headRefOid=old), dict(base_open, headRefOid=new)],
            head=new, base='develop', repo='test/code', linked=True)
        self.assertTrue(result['ok'], result)
        self.assertEqual(reads, 2)
        self.assertEqual(len(result['sleeps']), 1)
        self.assertGreater(result['elapsed'], 0)
        self.assertIn(f'gh pr edit {self.url}', self.calls.read_text())

    def test_linked_post_pull_request_never_unexpected_branch_and_new(self):
        old, new, other = '1' * 40, '2' * 40, '3' * 40
        base_open = dict(url=self.url, state='OPEN', baseRefName='develop',
                         headRefName='feat/demo', isCrossRepository=False)
        with self.subTest('never updates'):
            result, reads = _run_post_pull_request(
                self, self.url, old, [dict(base_open, headRefOid=old)],
                head=new, base='develop', repo='test/code', linked=True)
            self.assertFalse(result['ok'])
            self.assertEqual(result['error'], 'wrong PR head')
            self.assertGreater(reads, 1)
            self.assertLessEqual(result['elapsed'], 30)
            self.assertGreaterEqual(result['elapsed'], 28)
        with self.subTest('unexpected head'):
            result, reads = _run_post_pull_request(
                self, self.url, old, [dict(base_open, headRefOid=other)],
                head=new, base='develop', repo='test/code', linked=True)
            self.assertFalse(result['ok'])
            self.assertEqual(result['error'], 'wrong PR head')
            self.assertEqual(reads, 1)
            self.assertEqual(result['sleeps'], [])
        with self.subTest('changed branch'):
            result, reads = _run_post_pull_request(
                self, self.url, old, [dict(base_open, headRefName='other', headRefOid=old)],
                head=new, base='develop', repo='test/code', linked=True)
            self.assertFalse(result['ok'])
            self.assertEqual(result['error'], 'wrong PR head')
            self.assertEqual(reads, 1)
            self.assertEqual(result['sleeps'], [])
        with self.subTest('new pr'):
            result, reads = _run_post_pull_request(
                self, None, None, [dict(base_open, headRefOid=old), dict(base_open, headRefOid=new)],
                head=new, base='develop', repo='test/code', linked=True)
            self.assertFalse(result['ok'])
            self.assertEqual(result['error'], 'wrong PR head')
            self.assertEqual(reads, 1)
            self.assertEqual(result['sleeps'], [])
            result, reads = _run_post_pull_request(
                self, None, None, [dict(base_open, headRefOid=new)],
                head=new, base='develop', repo='test/code', linked=True)
            self.assertTrue(result['ok'], result)
            self.assertEqual(reads, 1)
            self.assertEqual(result['sleeps'], [])

    def test_linked_publish_refuses_unrecognized_and_unrecorded_branch(self):
        self.git(self.code_tree, 'branch', '-m', 'feat/x-1-demo', 'feat/demo')
        loop = self.docs / 'loop.md'
        loop.write_text(loop.read_text().replace('- Branch: feat/x-1-demo', '- Branch: feat/demo'))
        (self.root / 'pushes').unlink(missing_ok=True)
        gate_marker = self.root / 'gate-ran'
        gate = f'touch "{gate_marker}"'
        # No PR open yet.
        self.env['PRS'] = '[]'
        out = self.cli(*PUBLISH, '--gate', gate, code=2)
        self.assertIn('<kind>/<ticket-id>-<slug>', out)
        self.assertIn('fix/x-1-my-change', out)
        self.assertFalse(gate_marker.exists())
        self.assertFalse((self.root / 'pushes').exists())
        self.assertNotIn('gh pr create', self.calls.read_text())

        # Open PR exists, but Docket reports it unrecorded.
        feature_tip = self.git(self.code_tree, 'rev-parse', 'HEAD')
        pr = dict(url=self.url, state='OPEN', baseRefName='develop',
                  headRefName='feat/demo', headRefOid=feature_tip, isCrossRepository=False)
        self.env['PRS'] = json.dumps([pr])
        self.env['URL'] = self.url
        self.env['RECORD'] = json.dumps(dict(
            version=1, pull=self.url, head=feature_tip, approved=False, reason='unrecorded'))
        out = self.cli(*PUBLISH, '--gate', gate, code=2)
        self.assertIn('<kind>/<ticket-id>-<slug>', out)
        self.assertIn('fix/x-1-my-change', out)
        self.assertFalse(gate_marker.exists())
        self.assertFalse((self.root / 'pushes').exists())

    def test_linked_publish_allows_already_recorded_pull(self):
        self.git(self.code_tree, 'branch', '-m', 'feat/x-1-demo', 'feat/demo')
        loop = self.docs / 'loop.md'
        loop.write_text(loop.read_text().replace('- Branch: feat/x-1-demo', '- Branch: feat/demo'))
        feature_tip = self.git(self.code_tree, 'rev-parse', 'HEAD')
        pr = dict(url=self.url, state='OPEN', baseRefName='develop',
                  headRefName='feat/demo', headRefOid=feature_tip, isCrossRepository=False)
        self.env['PRS'] = json.dumps([pr])
        self.env['URL'] = self.url
        self.env['RECORD'] = json.dumps(dict(
            version=1, pull=self.url, head=feature_tip, approved=False, reason='missing'))
        self.cli(*PUBLISH, '--gate', 'true')
        self.assertIn(f'gh pr edit {self.url}', self.calls.read_text())

    def setup_stacked_pr(self, *, branch='feat/stacked', number=2, filename='stacked.txt',
                         content='stacked\n', start_ref='origin/feat/x-1-demo', gate='test -f feature.txt && test -f stacked.txt',
                         reason='missing', approved=False):
        other = self.root / 'stacked-clone'
        if not other.exists():
            self.git(self.root, 'clone', '-q', self.code_remote, other)
            self.git(other, 'config', 'user.name', 'stacked')
            self.git(other, 'config', 'user.email', 'stacked@example.org')
        self.git(other, 'fetch', '-q', 'origin')
        self.git(other, 'switch', '-qc', branch, start_ref)
        (other / filename).write_text(content)
        self.git(other, 'add', filename)
        self.git(other, 'commit', '-qm', f'stacked {filename}')
        self.git(other, 'push', '-q', 'origin', branch)
        head = self.git(other, 'rev-parse', 'HEAD')
        url = f'https://github.com/test/code/pull/{number}'
        pr = dict(url=url, number=number, state='OPEN', title='Stacked feature', body='Stacked body',
                  baseRefName='feat/x-1-demo', headRefName=branch, headRefOid=head, isCrossRepository=False)
        docs = self.repo / 'builds/x-2'
        docs.mkdir(parents=True, exist_ok=True)
        (docs / 'loop.md').write_text(f'# Loop: x-2\n- Ticket: x-2\n- Branch: {branch}\n')
        (docs / 'pr.md').write_text(f'## Summary\nStacked\n## Evidence\nTests\n## Merge Danger\nLow\n{FOOTER}\n')
        (docs / 'gates.json').write_text(json.dumps(dict(
            base='0' * 40, tip=head, tree='1' * 40,
            gates=[dict(command=gate, exit=0, time='2026-12-17T00:00:00+00:00')])))
        verdict = dict(version=1, pull=url, head=head, approved=approved, reason=reason)
        return pr, head, url, docs, verdict, other

    def assert_safe_pushes(self):
        pushes_file = self.root / 'pushes'
        if not pushes_file.exists():
            return []
        pushes = pushes_file.read_text().splitlines()
        for line in pushes:
            self.assertNotIn('--force', line, pushes)
            self.assertNotIn(' -f', line, pushes)
            self.assertNotIn('refs/heads/develop', line, pushes)
            self.assertNotIn('refs/heads/main', line, pushes)
            self.assertNotRegex(line, r'\b(develop|main)\b', pushes)
            self.assertNotIn(':+', line, pushes)
            self.assertNotIn(' +', line, pushes)
        return pushes

    def test_stacked_retarget_and_regate_after_lower_merge(self):
        self.retire_merged()
        pr, head, url, docs, verdict, _ = self.setup_stacked_pr()
        self.env.update(PRS=json.dumps([self.pull, pr]), RECORDS=json.dumps({url: verdict}))
        (self.root / 'pushes').unlink(missing_ok=True)
        out = self.cli(*RETIRE)
        self.assertEqual(self.status.read_text(), 'closed')
        calls = self.calls.read_text()
        self.assertIn('gh pr edit 2 --repo test/code --base develop', calls)
        self.assertNotIn('gh pr create', calls)
        self.assertNotIn('gh pr close', calls)
        self.assertEqual(self.assert_safe_pushes(), [])
        receipt = json.loads((docs / 'gates.json').read_text())
        self.assertEqual(receipt['base'], self.git(self.code_remote, 'rev-parse', 'refs/heads/develop'))
        self.assertEqual(receipt['tip'], head)
        self.assertEqual(receipt['gates'][0]['exit'], 0)
        self.assertIn('approve', out.lower())

    def test_stacked_conflict_cherry_picks_to_replacement_pr(self):
        # Create an amended version of feat/x-1-demo (same patch as lower PR) and base feat/stacked on it,
        # while editing shared.txt differently on origin/develop so a 3-way merge conflicts but
        # cherry-picking feat/stacked's own commit onto origin/develop succeeds cleanly.
        self.git(self.code_tree, 'commit', '--allow-empty', '-qm', 'lower marker')
        (self.code_tree / 'shared.txt').write_text('from-lower\n')
        self.git(self.code_tree, 'add', 'shared.txt')
        self.git(self.code_tree, 'commit', '-qm', 'lower shared')
        self.publish_linked()
        # Before merging, build a clone with the same lower patch as a separate commit SHA (simulating amend/rebase).
        stacked_clone = self.root / 'stacked-clone'
        self.git(self.root, 'clone', '-qb', 'develop', self.code_remote, stacked_clone)
        self.git(stacked_clone, 'config', 'user.name', 'stacked')
        self.git(stacked_clone, 'config', 'user.email', 'stacked@example.org')
        (stacked_clone / 'feature.txt').write_text('feature\n')
        self.git(stacked_clone, 'add', 'feature.txt')
        self.git(stacked_clone, 'commit', '-qm', 'lower v1')
        (stacked_clone / 'shared.txt').write_text('from-lower\n')
        self.git(stacked_clone, 'add', 'shared.txt')
        self.git(stacked_clone, 'commit', '-qm', 'lower shared v1')
        # Now stacked commit adds its own file cleanly (does not touch shared.txt).
        self.git(stacked_clone, 'switch', '-qc', 'feat/stacked')
        (stacked_clone / 'stacked.txt').write_text('stacked\n')
        self.git(stacked_clone, 'add', 'stacked.txt')
        self.git(stacked_clone, 'commit', '-qm', 'stacked own commit')
        self.git(stacked_clone, 'push', '-q', 'origin', 'feat/stacked')
        stacked_head = self.git(stacked_clone, 'rev-parse', 'HEAD')
        # Merge origin/feat/x-1-demo into origin/develop, then change shared.txt on develop so merge conflicts.
        merge_sha = self.merge_on_origin()
        merger = self.root / 'merger'
        (merger / 'shared.txt').write_text('from-develop\n')
        self.git(merger, 'add', 'shared.txt')
        self.git(merger, 'commit', '-qm', 'develop edits shared')
        self.git(merger, 'push', '-q', 'origin', 'develop')
        dev_tip = self.git(self.code_remote, 'rev-parse', 'refs/heads/develop')
        url = 'https://github.com/test/code/pull/2'
        replacement_url = 'https://github.com/test/code/pull/3'
        pr = dict(url=url, number=2, state='OPEN', title='Stacked feature', body='Original body',
                  baseRefName='feat/x-1-demo', headRefName='feat/stacked', headRefOid=stacked_head,
                  isCrossRepository=False)
        docs = self.repo / 'builds/x-2'
        docs.mkdir(parents=True, exist_ok=True)
        (docs / 'loop.md').write_text('# Loop: x-2\n- Ticket: x-2\n- Branch: feat/stacked\n')
        (docs / 'pr.md').write_text(f'## Summary\nStacked\n## Evidence\nTests\n## Merge Danger\nLow\n{FOOTER}\n')
        (docs / 'gates.json').write_text(json.dumps(dict(
            base='0' * 40, tip=stacked_head, tree='1' * 40,
            gates=[dict(command='test -f stacked.txt && test -f feature.txt',
                        exit=0, time='2026-12-17T00:00:00+00:00')])))
        verdict = dict(version=1, pull=url, head=stacked_head, approved=True, reason='owner_approved')
        self.env.update(PR_BASE='develop', PR_HEAD=self.head, MERGED_SHA=merge_sha,
                        PRS=json.dumps([self.pull, pr]), RECORDS=json.dumps({url: verdict}),
                        REPLACEMENT_URL=replacement_url)
        self.calls.write_text('')
        (self.root / 'pushes').unlink(missing_ok=True)
        out = self.cli(*RETIRE)
        self.assertEqual(self.status.read_text(), 'closed')
        pushes = self.assert_safe_pushes()
        self.assertEqual(len(pushes), 1, pushes)
        self.assertIn('refs/heads/feat/stacked-rebased', pushes[0])
        calls = self.calls.read_text()
        self.assertIn('gh pr create --base develop --head feat/stacked-rebased --repo test/code', calls)
        self.assertIn('gh pr close 2 --repo test/code --comment', calls)
        self.assertIn(replacement_url, calls)
        self.assertNotIn('gh pr edit 2', calls)
        body = (self.root / 'body').read_text()
        self.assertIn(url, body)
        self.assertIn('no approval', body.lower())
        receipt = json.loads((docs / 'gates.json').read_text())
        self.assertEqual(receipt['base'], dev_tip)
        new_head = self.git(self.code_remote, 'rev-parse', 'refs/heads/feat/stacked-rebased')
        self.assertEqual(receipt['tip'], new_head)
        self.assertIn(replacement_url, out)

    def test_stacked_conflict_un_cherry_pickable_stops_and_closes_old_pr(self):
        # Create a shared file in develop, touch it differently on both develop (after merge) and stacked.
        (self.code_tree / 'shared.txt').write_text('lower\n')
        self.git(self.code_tree, 'add', 'shared.txt')
        self.git(self.code_tree, 'commit', '-qm', 'add shared')
        self.publish_linked()
        pr, head, url, docs, verdict, _ = self.setup_stacked_pr(
            filename='shared.txt', content='stacked-conflict\n',
            start_ref=self.head, gate='true')
        merge_sha = self.merge_on_origin()
        merger = self.root / 'merger'
        (merger / 'shared.txt').write_text('develop-conflict\n')
        self.git(merger, 'add', 'shared.txt')
        self.git(merger, 'commit', '-qm', 'develop conflict')
        self.git(merger, 'push', '-q', 'origin', 'develop')
        self.env.update(PR_BASE='develop', PR_HEAD=self.head, MERGED_SHA=merge_sha,
                        PRS=json.dumps([self.pull, pr]), RECORDS=json.dumps({url: verdict}))
        self.calls.write_text('')
        (self.root / 'pushes').unlink(missing_ok=True)
        out = self.cli(*RETIRE, code=1)
        self.assertEqual(self.status.read_text(), 'closed')
        self.assertIn('shared.txt', out)
        self.assertEqual(self.assert_safe_pushes(), [])
        calls = self.calls.read_text()
        self.assertIn('gh pr close 2 --repo test/code --comment', calls)
        self.assertIn('shared.txt', calls)
        self.assertNotIn('gh pr create', calls)
        self.assertNotIn('gh pr edit 2', calls)

    def test_stacked_unrecorded_pr_is_skipped(self):
        self.retire_merged()
        pr, head, url, docs, verdict, _ = self.setup_stacked_pr(reason='unrecorded', approved=False)
        self.env.update(PRS=json.dumps([self.pull, pr]), RECORDS=json.dumps({url: verdict}))
        (self.root / 'pushes').unlink(missing_ok=True)
        self.cli(*RETIRE)
        calls = self.calls.read_text()
        self.assertNotIn('gh pr edit 2', calls)
        self.assertNotIn('gh pr create', calls)
        self.assertNotIn('gh pr close', calls)
        self.assertEqual(self.assert_safe_pushes(), [])
