import argparse
from contextlib import contextmanager
import json
import os
import re
import shlex
import shutil
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

import closeout
from factory_fixture import use_test_models

SCRIPT = Path(__file__).with_name('closeout.py').resolve()
URL = 'https://github.com/test/demo/pull/1'
HEAD = 'a' * 40
PULL = 'https://github.com/demo/alpha/pull/7'
RECORD = ('{"version":1,"pull":"https://github.com/demo/alpha/pull/7",'
          '"head":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","approved":true,"reason":"owner_approved"}')
FOOTER = '🤖 Generated with [Claude Code](https://claude.com/claude-code)'
PUBLISH = ('publish', 'x-1', '--title', 'Demo')
RETIRE = ('retire', 'x-1', '--close', 'verified')
KEEP = ('retire', 'x-1', '--keep', 'needs review')
RECORDS = ('records', '--ticket', 'x-1', '--title', 'Records')

FAKE = '''
import json, os, sys
from pathlib import Path
root = Path.home()
tool = Path(sys.argv[0]).name
args = sys.argv[1:]
if tool == 'gh' and 'CODE_CWD' in os.environ:
    assert os.getcwd() == os.environ['CODE_CWD']
if tool == 'docket' and args[:1] == ['slot']:
    with (root/'slot-calls').open('a') as calls:
        print(' '.join(args), file=calls)
    if args == ['slot', '--help']:
        sys.exit(0 if os.getenv('SLOT') else 2)
    if args[:3] == ['slot', 'ask', 'x-1'] and args[3:] in (['fix_round', '--json'], ['after_pick', '--json']):
        print(os.environ['SLOT_REPLY'])
        sys.exit(0)
    if args[1] == 'release':
        sys.exit(int(os.getenv('SLOT_RELEASE_EXIT', '0')))
    job = os.getenv('SLOT_JOB', 'new')
    if os.getenv('SLOT') and args[:5] == ['slot', 'redeem', 'x-1', job, '42']:
        if args[5:] == ['--self', '--json']:
            print(json.dumps(dict(ticket='x-1', job='self', id=42, state='running')))
            sys.exit(0)
        if args[5:] == ['--json']:
            print(json.dumps(dict(ticket='x-1', job=job, state='launching',
                                  launch=dict(ticket='x-1', job=job, id=42))))
            sys.exit(0)
    sys.exit(2)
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
            if args[2] == os.getenv('RECORDS_ONLY'):
                verdict['reason'] = 'records_only'
                print(json.dumps(verdict))
                sys.exit()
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
    # Every call names its repo; the rest of this stand-in reads the command without it.
    if args[0] == 'repo':
        assert '/' in args.pop(2), args
    elif args[:2] != ['pr', 'view'] or 'VIEW' not in os.environ:
        at = args.index('--repo')
        del args[at:at + 2]
    if 'GH_ERROR' in os.environ and ' '.join(args[:2]) == os.getenv('GH_FAIL_COMMAND', 'pr list'):
        if 'GH_ERROR_STDOUT' in os.environ:
            print(os.environ['GH_ERROR_STDOUT'])
        print(os.environ['GH_ERROR'], file=sys.stderr)
        sys.exit(1)
    if args == ['repo','view','--json','nameWithOwner','--jq','.nameWithOwner']:
        print('test/demo')
    elif args == ['repo','view','--json','url','--jq','.url']:
        print(os.getenv('GH_TARGET', 'https://github.com/demo/alpha'))
    elif args[:2] == ['pr','list']:
        if os.getenv('HOLD_ASK_LOCK'):
            import subprocess
            holder = subprocess.Popen(
                [sys.executable, '-c',
                 'import fcntl, os, sys, time; '
                 'fd = os.open(sys.argv[1], os.O_WRONLY | os.O_CREAT, 0o600); '
                 'fcntl.flock(fd, fcntl.LOCK_EX); '
                 'print("locked", flush=True); sys.stdout.close(); '
                 'time.sleep(float(sys.argv[2]))',
                 str(Path(os.getcwd())/'.git/dispatch-ask.lock'), os.environ['HOLD_ASK_LOCK']],
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                start_new_session=True, text=True)
            assert holder.stdout.readline().strip() == 'locked'
            holder.stdout.close()
        if '--head' in args and '--limit' in args and 'PRS' not in os.environ:
            print(json.dumps([] if os.getenv('NO_PR') else [
                dict(headRefName='feat/x-1-demo', state=os.getenv('STATE', 'MERGED'))]))
        else:
            print(os.getenv('PRS','[]'))
    elif args[:2] in (['pr','create'], ['pr','edit']):
        (root/'body').write_bytes(Path(args[args.index('--body-file')+1]).read_bytes())
        print(os.environ['URL'])
    elif args[:2] == ['pr','view']:
        if 'VIEW' in os.environ:
            assert args[2:5] == ['7', '--repo', 'demo/alpha']
            print(os.environ['VIEW'])
            sys.exit(0)
        if os.getenv('NO_PR'): sys.exit('no pull requests found for branch')
        print(json.dumps(dict(url=os.environ['URL'],state=os.getenv('STATE','MERGED'),
                              headRefName=args[2] if args[2].startswith('chore/x-1-records') else 'feat/x-1-demo',
                              headRefOid=os.getenv('PR_HEAD') if 'headRefOid' in args[-1] else None,
                              mergeCommit=dict(oid=os.getenv('MERGED_SHA')),
                              isCrossRepository=bool(os.getenv('FORK')),baseRefName=os.getenv('PR_BASE','main'))))
    else: sys.exit(95)
elif tool == 'docket':
    if args == ['repo', 'review-routing', '--json']:
        assert Path.cwd() == root/'demo'
        if (root/'review-now-required').exists():
            print('{"project_type":"production","needs_review":true}')
        else:
            print(os.getenv('REVIEW_ROUTING', '{"project_type":null,"needs_review":null}'))
        sys.exit(int(os.getenv('REVIEW_ROUTING_EXIT', '0')))
    if args == ['guard','paths','--json'] or args == ['pull','checkout',os.environ['URL'],'--json']:
        key = 'GUARD' if args[0] == 'guard' else 'CHECKOUT'
        if key not in os.environ:
            print('error: unknown command ' + args[1], file=sys.stderr)
            sys.exit(2)
        print(os.environ[key])
    elif args == ['pull','show',os.environ['URL'],'--json']:
        assert Path.cwd() == root/'demo'
        if os.getenv('INTERRUPT_APPROVED') == 'lookup':
            import signal
            os.kill(os.getppid(), signal.SIGKILL)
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
        report = json.loads(os.getenv('CHECK_ALL', '{"valid":true,"errors":[]}'))
        print(json.dumps(report))
        sys.exit(0 if report['valid'] else 2)
    elif args[:2] == ['doc', 'path']:
        docs = Path.cwd()/'builds'/args[3]
        suffix = '-r2' if '--next' in args and args[2] in ('brief','report') and (docs/'report.md').exists() else ''
        print(docs/(args[2]+suffix+'.md'))
    elif args[0] == 'capacity':
        capacity = dict(running=0, next=['x-1'], granted=[])
        job = os.getenv('SLOT_JOB', 'new')
        calls = root/'slot-calls'
        asked = calls.exists() and f'slot ask x-1 {job} --json' in calls.read_text().splitlines()
        # A finishing job is granted only after its ask, and only when docket answered granted.
        if os.getenv('SLOT') and (job == 'new' or (asked and '"granted"' in os.getenv('SLOT_REPLY', ''))):
            capacity['granted'] = [dict(ticket='x-1', job=job, id=42, expires='2099-01-01T00:00:00Z')]
        print(json.dumps(capacity))
    elif args == ['message', 'ls', '--json']:
        path = root/'messages'
        print(path.read_text() if path.exists() else '[]')
    elif args[:2] == ['message', 'new']:
        path = root/'messages'
        rows = json.loads(path.read_text()) if path.exists() else []
        draft = dict(zip(args[2::2], args[3::2]))
        if os.getenv('INTERRUPT_NOTICE') and not (root/'interrupted-notice').exists():
            import signal
            (root/'interrupted-notice').touch()
            os.kill(os.getppid(), signal.SIGKILL)  # Simulate losing this test's retire process, not its writer.
            with (root/'notice-go').open() as resume:
                resume.read()
        rows.append(dict(author=draft['--from'], ticket=draft['--ticket'], title=draft['--title'],
                         body=draft['--body'], evidence=[draft['--evidence']]))
        path.write_text(json.dumps(rows))
        if os.getenv('FAIL_AFTER_MESSAGE'): sys.exit('message saved before the error')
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
    elif args[0] == 'stage':
        if args[2] == os.getenv('REFUSE_STAGE'): sys.exit('stage not saved')
        stages = json.loads((root/'stages').read_text()) if (root/'stages').exists() else {}
        stages[args[1]] = args[2]
        (root/'stages').write_text(json.dumps(stages))
        if args[2] == 'integrate' and os.getenv('INTERRUPT_APPROVED') == 'integrate':
            import signal
            os.kill(os.getppid(), signal.SIGKILL)  # Docket moved; the test's approved process cannot append its row.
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
        if args[1] == 'x-1' and os.getenv('RESEARCH'): labels.append('wayfinder:research')
        specified = args[1] in os.getenv('SPECIFIED', '').split()
        blockers = json.loads(os.getenv('BLOCKERS', '{}')).get(args[1], {'blocked_by': []})
        print(json.dumps(dict(id=args[1], labels=labels, status=status, parent=os.getenv('EPIC'),
                              type=os.getenv('PRIMARY_TYPE', 'task') if args[1] == 'x-1' else 'task',
                              **blockers,
                              visual='specified' if specified else 'yes' if 'design' in labels else 'no',
                              visual_quote='Align left.\\nKeep it blue.' if specified else None,
                              body=(root/'notes').read_text() if (root/'notes').exists() else '',
                              **({'stage': json.loads((root/'stages').read_text()).get(args[1])}
                                 if (root/'stages').exists() else {}))))
    elif args in (['ls', '--json'], ['instruction', 'list', '--json']) and os.getenv('BOARD_TEST'): print('[]')
    elif args == ['ls', '--json'] and 'TICKET_ROWS' in os.environ: print(os.environ['TICKET_ROWS'])
    elif args == ['ls', '--json']:
        if os.getenv('FAIL_LS'): sys.exit(96)
        parent = os.environ['EPIC']
        print(json.dumps([dict(id=parent, type='epic', status='open'),
                          dict(id='x-1', parent=parent, status=(root/'status').read_text()),
                          dict(id='x-2', parent=parent, status=os.environ['SIBLING'])]))
    elif args[0] == 'close':
        if os.getenv('RESEARCH'):
            sys.exit('nothing saved. x-1 is research; it closes when the owner accepts its results in' + chr(10)
                     + 'the window (Results to review). Report them with: docket review report x-1 --note <path>')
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
                if args[1] == 'x-1' and os.getenv('PRIMARY_TYPE') == 'epic':
                    sys.exit('hold requires a ready approved ticket')
                if os.getenv('HOLD_ERROR'): sys.exit(os.environ['HOLD_ERROR'])
                holds[args[1]] = dict(reason=args[3], waits_on=args[5] if '--waits-on' in args else 'rescope')
                if args[3].startswith(('Publish queued behind ', 'Publishing in Herdr terminal ')):
                    holds[args[1]].update(by=os.environ['HC_TERMINAL_ID'], at='2026-12-17T00:00:00Z')
            pending_holds = path.with_suffix(f'.{os.getpid()}.tmp')
            pending_holds.write_text(json.dumps(holds))
            pending_holds.replace(path)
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
        launched = json.loads(os.environ['TERMS'])
        launched[0]['name'] = args[args.index('--name') + 1]
        path.write_text(json.dumps(launched))
        (root/'pi-sent').unlink(missing_ok=True)
        if 'pi' in args: (root/'pi-model').write_text(args[args.index('--model') + 1])
        print('{"address":"t1"}')
    elif args[0] == 'read' and (root/'pi-model').exists():
        # A new Pi shows its launch model, pinned, before it gets its brief.
        provider, _, model = (root/'pi-model').read_text().rpartition('/')
        print(f'({provider}) {model} \u2022 medium\\n\u25cf Bifrost \u00b7 pinned')
    elif args[0] == 'send' and args[1] == 't1' and (root/'pi-model').exists(): (root/'pi-sent').touch()
    elif args[0] == 'wait': pass
    elif args[:2] == ['get', 't1'] and (root/'pi-model').exists() and 'status' not in terms[0]:
        sent = (root/'pi-sent').exists()
        print(json.dumps(dict(terms[0], turn=int(sent), status=dict(state='working' if sent else 'idle'))))
    elif args == ['get', 't9', '--json']:
        print('{"labels":{"role":"coordinator"},"address":"t9","state":"live"}')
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


class GateGroupTest(unittest.TestCase):
    @unittest.skipUnless(sys.platform == 'darwin', 'macOS refuses to signal an exited-only group')
    def test_exited_only_group_is_empty(self):
        with subprocess.Popen(['true'], start_new_session=True) as proc:
            deadline = time.monotonic() + 5
            # ps reads the state without collecting the process.
            while not subprocess.run(['ps', '-o', 'stat=', '-p', str(proc.pid)], text=True,
                                     capture_output=True).stdout.startswith('Z'):
                self.assertLess(time.monotonic(), deadline, 'process did not exit')
                time.sleep(.01)
            for signum in (0, signal.SIGTERM, signal.SIGKILL):
                self.assertFalse(closeout.gate_group(proc.pid, signum))

    def refused_signal(self, platform):
        with mock.patch.object(sys, 'platform', platform), \
                mock.patch.object(os, 'killpg', side_effect=PermissionError):
            return closeout.gate_group(12345, 0)

    def test_refused_signal_is_an_empty_group_on_macos(self):
        self.assertFalse(self.refused_signal('darwin'))

    def test_refused_signal_still_raises_on_linux(self):
        with self.assertRaises(PermissionError):
            self.refused_signal('linux')


class CloseoutTest(unittest.TestCase):
    def stage_log(self):
        prefix = '- Stage log: '
        return [json.loads(line[len(prefix):]) for line in (self.docs/'loop.md').read_text().splitlines()
                if line.startswith(prefix)]

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.repo = self.root / 'demo'
        self.tree = self.root / 'build'
        self.remote = self.root / 'origin.git'
        self.answer = dict(kind='confirm', pull=URL, evidence=[URL], status='answered', answer='accept')
        self.env = dict(os.environ, HOME=str(self.root), XDG_CONFIG_HOME=str(self.root), XDG_DATA_HOME=str(self.root),
                        GIT_CONFIG_NOSYSTEM='1', PATH=f'{self.root}:/usr/bin:/bin',
                        URL=URL, ANSWERS=json.dumps([self.answer]))
        self.env.pop('HC_TERMINAL_ID', None)  # Never inherit the runner's real Herdr address.
        self.env.pop('DISPATCH_GIT_LOCK_TIMEOUT', None)
        self.env.pop('COORDINATOR_HARNESS', None)
        self.env.pop('GH_HOST', None)
        factory = self.root/'factory'
        shutil.copytree(SCRIPT.parents[3]/'factory', factory)
        use_test_models(factory)
        self.env['DISPATCH_FACTORY_DIR'] = str(factory)
        # Advertise GitHub identities while Git only transports to the local bare repo.
        git = self.root/'git'
        git.write_text('''#!/bin/sh
case "$*" in
    'remote get-url --all origin') echo "${ORIGIN-git@github.com:demo/alpha.git}" ;;
    'remote get-url --push --all origin') echo "${PUSH_ORIGIN-${ORIGIN-git@github.com:demo/alpha.git}}" ;;
    *) exec /usr/bin/git "$@" ;;
esac
''')
        git.chmod(0o755)
        for name in ('docket', 'hc', 'devserve', 'gh', 'pi'):
            exe = self.root / name
            exe.write_text(f'#!{sys.executable}\n' + FAKE)
            exe.chmod(0o755)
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
        self.git(self.repo, 'symbolic-ref', 'refs/remotes/origin/HEAD', 'refs/remotes/origin/main')
        self.git(self.repo, 'worktree', 'add', '-qb', 'feat/x-1-demo', self.tree)
        self.docs = self.repo / 'builds/x-1'
        self.docs.mkdir(parents=True)
        self.report = self.docs / 'report.md'
        self.report.write_text('tested')
        self.body = self.docs / 'pr.md'
        self.body.write_text(f'## Summary\nDemo\n## Evidence\nTests\n## Merge Danger\nLow\n{FOOTER}\n')
        (self.docs/'loop.md').write_text(f'''# Loop: x-1
- Ticket: x-1
- Build name: build
- Branch: feat/x-1-demo
- Worktree: {self.tree}
- Terminal: t1 (launched today)
- Report: {self.report}
''')

    def git(self, cwd, *args):
        return subprocess.check_output(['git', *args], cwd=cwd, env=self.env, text=True).strip()

    def cli(self, *args, code=0, timeout=None):
        # Dispatch must work on hosts with no third-party Python packages.
        prior_status = self.status.read_text()
        p = subprocess.run([sys.executable, '-S', SCRIPT, *args], cwd=self.repo, env=self.env,
                           text=True, capture_output=True, timeout=timeout)
        output = p.stdout + p.stderr
        self.assertEqual(p.returncode, code, output)
        if code == 2:
            self.assertIn('refused', output.lower())
            self.assertNotIn('hc kill', [line[:7] for line in self.calls.read_text().splitlines()])
            self.assertEqual(self.status.read_text(), prior_status)
        return output

    def publish(self, code=0):
        return self.cli(*PUBLISH, '--gate', 'test -f builds/x-1/report.md', code=code)

    def work_branch(self):
        self.env['BRANCHES'] = '{"work_branch":"work","default_branch":"main"}'
        self.git(self.repo, 'switch', '-qc', 'work')
        self.git(self.repo, 'commit', '-qm', 'integration', '--allow-empty')
        self.git(self.repo, 'push', '-q', 'origin', 'work')
        return self.git(self.repo, 'rev-parse', 'origin/work')

    def test_linked_publish_regate_approved_retire(self):
        code = self.root/'src'
        remote = self.root/'src.git'
        self.git(self.root, 'clone', '-q', '--bare', self.repo, remote)
        self.git(self.root, 'clone', '-q', remote, code)
        self.git(code, 'config', 'user.name', 'test')
        self.git(code, 'config', 'user.email', 'test@example.org')
        self.git(self.repo, 'worktree', 'remove', self.tree)
        self.git(code, 'worktree', 'add', '-qb', 'feat/x-1-demo', self.tree)
        self.env.update(CODE_CWD=str(code), BRANCHES=json.dumps(dict(
            code_repo=str(code), work_branch='main', default_branch='main')))
        (self.tree/'code').write_text('feature')
        self.git(self.tree, 'commit', '-qam', 'feature')
        tip = self.git(self.tree, 'rev-parse', 'HEAD')
        self.assertIn(URL, self.cli(*PUBLISH, '--gate', 'test -f code && test ! -e builds'))
        self.assertEqual(self.git(remote, 'rev-parse', 'feat/x-1-demo'), tip)
        for checkout in (self.repo, code):
            self.assertFalse((checkout/'.git/dispatch-git-holder').exists())
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'))
        receipt = self.docs/'gates.json'
        self.assertEqual(json.loads(receipt.read_text())['tip'], tip)
        pr = dict(url=PULL, state='OPEN', headRefOid=tip, headRefName='feat/x-1-demo', baseRefName='main',
                  baseRefOid=self.git(code, 'rev-parse', 'HEAD'), isCrossRepository=False, statusCheckRollup=[])
        self.env.update(PRS=json.dumps([pr]), VIEW=json.dumps(pr), URL=PULL, RECORD=RECORD.replace(HEAD, tip),
                        CHECKOUT=json.dumps(dict(checkout=str(self.repo), reason='tracked')))
        self.cli('regate', 'x-1')
        self.assertIn('tree', json.loads(receipt.read_text()))
        self.assertIn('--match-head-commit ' + tip, self.cli('approved', 'x-1'))
        self.git(remote, 'update-ref', 'refs/heads/main', tip)
        del self.env['VIEW']
        self.cli(*RETIRE)
        self.assertEqual(self.git(code, 'rev-parse', 'HEAD'), tip)
        self.assertFalse(self.tree.exists())
        self.assertFalse(self.git(code, 'branch', '--list', 'feat/x-1-demo'))
        self.assertTrue(self.git(self.repo, 'branch', '--list', 'feat/x-1-demo'))
        self.assertEqual((self.repo/'code').read_text(), 'old')
        self.assertTrue(self.report.exists())

    def test_work_publish_retire(self):
        base = self.work_branch()
        self.assertIn(URL, self.publish())
        self.assertIn('gh pr create --base work', self.calls.read_text())
        self.assertEqual(self.git(self.remote, 'merge-base', 'feat/x-1-demo', 'work'), base)
        self.assertIn('into work', self.cli(*RETIRE, code=2))
        self.env['PR_BASE'] = 'work'
        self.git(self.remote, 'update-ref', 'refs/heads/work', 'feat/x-1-demo')
        self.git(self.tree, 'branch', '--unset-upstream')
        self.cli(*RETIRE)
        # Retire fast-forwards the main checkout, which holds the work branch, to the merge.
        self.assertEqual(self.git(self.repo, 'rev-parse', 'HEAD'), self.git(self.remote, 'rev-parse', 'work'))
        self.assertFalse(self.tree.exists())

    def test_work_approved(self):
        self.approval_build()
        base = self.work_branch()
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
        earlier = self.git(self.repo, 'rev-parse', 'HEAD~1')
        other = self.git(self.repo, 'commit-tree', f'{earlier}^{{tree}}', '-p', earlier, '-m', 'other base')
        self.body.write_text(body.replace(f'Captured: {base}', f'Captured: {other}'))
        self.assertIn(f'Captured: {base} {head}', self.publish(2))
        self.body.write_text(body.replace(f'Captured: {base}', f'Captured: {earlier}'))
        self.assertIn(URL, self.publish())
        final = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        self.assertIn(f'Captured: {base} {final}', (self.root/'body').read_text())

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
        self.env['DISPATCH_OWNER_NAMES'] = 'Alex'
        evidence = self.docs/'evidence'
        evidence.mkdir()
        for name in ('before', 'after', 'detail'):
            (evidence/f'{name}.png').write_bytes(b'\x89PNG\r\n\x1a\n' + name.encode())
        rows = [{'change': 'x-1/badge', 'before': 'before.png', 'after': 'after.png', 'extra': ['detail.png']},
                {'change': 'x-1/text', 'before': 'new', 'after': str(evidence/'after.png')}]
        manifest = evidence/'manifest.json'
        manifest.write_text(json.dumps(rows))
        return manifest, rows

    def base_with_existing_owner_mention(self):
        base = self.repo/'guide.txt'
        base.write_text('Raised by Alex in owner chat\nTitle\nOverview\n', encoding='utf-8')
        self.git(self.repo, 'add', 'guide.txt')
        self.git(self.repo, 'commit', '-qm', 'base with existing mention')
        self.git(self.repo, 'push', '-q', 'origin', 'main')
        self.git(self.tree, 'merge', '--ff-only', 'main')
        return self.tree/base.name

    def test_picture_publish_ignores_base_mention_but_refuses_new_line(self):
        guide = self.base_with_existing_owner_mention()
        self.pictures()
        guide.write_text('Raised by Alex in owner chat\nNew title\nOverview\n', encoding='utf-8')
        self.git(self.tree, 'commit', '-qam', 'edit the title only')
        self.publish()
        pin = self.git(self.remote, 'rev-parse', 'pr-assets')
        published = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        guide.write_text(guide.read_text(encoding='utf-8') + '++ Another request by Alex\n', encoding='utf-8')
        self.git(self.tree, 'commit', '-qam', 'add a new mention')
        self.assertIn('guide.txt:4:', self.publish(2))
        self.assertEqual(self.git(self.remote, 'rev-parse', 'pr-assets'), pin)
        self.assertEqual(self.git(self.remote, 'rev-parse', 'feat/x-1-demo'), published)

    def test_picture_publish_refuses_owner_name_in_render_fixture(self):
        self.pictures()
        fixture = self.tree/'fixture.txt'
        fixture.write_text('Mockup\nRaised by Alex in owner chat\n')
        self.git(self.tree, 'add', 'fixture.txt')
        self.git(self.tree, 'commit', '-qm', 'render fixture')
        out = self.publish(2)
        self.assertIn('fixture.txt:2:', out)
        self.assertIn('use a placeholder name', out)
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'pr-assets'))
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'))

    def test_picture_publish_checks_ignored_runtime_fixture(self):
        self.pictures()
        (self.tree/'.gitignore').write_text('.pi/\n')
        self.git(self.tree, 'add', '.gitignore')
        self.git(self.tree, 'commit', '-qm', 'ignore capture runtime')
        (self.tree/'.pi').mkdir()
        (self.tree/'.pi/fixture.txt').write_text('Raised by Alex in owner chat\n')
        out = self.publish(2)
        self.assertIn('.pi/fixture.txt:1:', out)
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'pr-assets'))

    def test_picture_publish(self):
        manifest, rows = self.pictures()
        self.publish()
        body = (self.root/'body').read_text()
        self.assertIn('| Change | Before | After |', body)
        tip = self.git(self.remote, 'rev-parse', 'pr-assets')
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

    def test_design_publish_carries_capture_across_test_only_main_move(self):
        base = self.git(self.repo, 'rev-parse', 'HEAD')
        _, head, body, _, _ = self.design_body(base)
        self.body.write_text(body)
        files = ('test_code.py', 'code_test.rs', 'app/test/fixtures.bin', 'app/tests/fixtures.bin')
        for name in files:
            path = self.repo/name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('changed on main\n')
        self.git(self.repo, 'add', '--', *files)
        self.git(self.repo, 'commit', '-qm', 'change tests')
        target = self.git(self.repo, 'rev-parse', 'HEAD')
        self.git(self.repo, 'push', '-q', 'origin', 'main')

        self.assertIn(URL, self.publish())
        final = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        self.assertNotEqual(final, head)
        self.git(self.remote, 'merge-base', '--is-ancestor', target, final)
        self.assertEqual((self.root/'body').read_text(), body.replace(f'Captured: {base} {head}',
                                                                      f'Captured: {target} {final}'))
        self.assertEqual(self.body.read_text(), body)

    def test_design_publish_names_source_removed_by_main_rename_into_tests(self):
        base = self.git(self.repo, 'rev-parse', 'HEAD')
        _, head, body, _, _ = self.design_body(base)
        self.body.write_text(body)
        self.git(self.repo, 'mv', 'code', 'test_code.py')
        self.git(self.repo, 'commit', '-qm', 'move source into tests')
        target = self.git(self.repo, 'rev-parse', 'HEAD')
        self.git(self.repo, 'push', '-q', 'origin', 'main')

        failure = self.publish(1)
        final = self.git(self.tree, 'rev-parse', 'HEAD')
        self.assertIn(f'recapture the final comparison: code changed since {head[:12]}; '
                      f'put "Captured: {target} {final}" in Evidence', failure)
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'))

    def test_design_publish_compares_capture_with_the_merged_head(self):
        base = self.git(self.repo, 'rev-parse', 'HEAD')
        (self.tree/'code').write_text('new')
        _, _, body, _, _ = self.design_body(base)
        self.body.write_text(body)
        (self.tree/'code').write_text('old')
        self.git(self.tree, 'commit', '-qam', 'take code from main instead')
        (self.repo/'code').write_text('new')
        self.git(self.repo, 'commit', '-qam', 'change code on main')
        self.git(self.repo, 'push', '-q', 'origin', 'main')

        self.assertIn(URL, self.publish())
        self.assertEqual(self.git(self.remote, 'show', 'feat/x-1-demo:code'), 'new')

    def test_design_publish_carries_ancestor_capture_after_report_commit(self):
        base = self.git(self.repo, 'rev-parse', 'HEAD')
        _, head, body, _, _ = self.design_body(base)
        self.body.write_text(body.replace(f'Captured: {base} {head}', f'Captured: {base} {base}'))

        self.assertIn(URL, self.publish())
        final = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        self.assertIn(f'Captured: {base} {final}', (self.root/'body').read_text())

    def test_design_publish_refuses_unrelated_capture_head_with_same_tree(self):
        base = self.git(self.repo, 'rev-parse', 'HEAD')
        _, head, body, _, _ = self.design_body(base)
        other = self.git(self.tree, 'commit-tree', f'{head}^{{tree}}', '-p', base, '-m', 'other head')
        self.body.write_text(body.replace(f'Captured: {base} {head}', f'Captured: {base} {other}'))

        self.assertIn(f'captured head {other[:12]} is not an ancestor', self.publish(2))
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'))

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
        reason = f'recapture the final comparison: code changed since {head[:12]}; '
        self.assertIn(reason, failure)
        self.assertEqual(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'), '')
        self.assertIn(f'{reason}put "Captured: {base} {final}" in Evidence', self.publish(2))
        self.body.write_text(body.replace(head, final))
        self.assertIn(URL, self.publish())

    def test_design_publish(self):
        base = self.git(self.repo, 'rev-parse', 'HEAD')
        question, head, body, summary, table = self.design_body(base)
        other = self.git(self.tree, 'commit-tree', f'{head}^{{tree}}', '-p', base, '-m', 'other head')
        for bad in [body.replace(field, '') for field in summary.splitlines()] + [
                body.replace(table, '```\n' + table + '\n```'), body.replace(table, '<!--\n' + table + '\n-->'),
                body.replace(table, '### Not verified\n' + table), body.replace(head, other),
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
        self.assertEqual(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'), '')
        self.body.write_text(body)
        self.assertIn(URL, self.publish())
        final = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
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
        for file in self.docs.iterdir():
            (first/file.name).write_text(file.read_text().replace('x-1', 'x-4'))
        self.git(self.tree, 'branch', '-m', 'feat/x-4-demo')
        out = self.cli('publish', 'x-4', '--title', 'First', '--gate', 'true')
        for name in ('x-2', 'x-3'):
            self.assertEqual(out.count(f'Carrying parent ticket: {name}'), 1)
        for name in ('demo.md', 'demo.design.md'):
            self.assertEqual(out.count(f'Carrying spec: docs/specs/{name}'), 1)
        self.assertEqual((self.tree/'docs/specs/demo.md').read_text(), 'build at ~/build')
        self.assertEqual((self.tree/'docs/specs/demo.design.md').read_text(), 'pack')
        self.assertFalse((self.tree/'docs/specs/private.md').exists())

        self.git(self.remote, 'update-ref', 'refs/heads/work', 'feat/x-4-demo')
        self.git(self.tree, 'branch', '-m', 'feat/x-1-demo')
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
                text = file.read_text().replace('feat/x-1-demo', f'feat/{name}').replace('x-1', ticket)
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

    def assert_serial_publish(self, first_exit, *, cancel=False):
        second_tree = self.root/'second'
        self.git(self.repo, 'worktree', 'add', '-qb', 'feat/second', second_tree)
        second_docs = self.repo/'builds/x-2'
        second_docs.mkdir()
        for file in self.docs.iterdir():
            text = file.read_text().replace('feat/x-1-demo', 'feat/second').replace('x-1', 'x-2')
            (second_docs/file.name).write_text(text.replace(str(self.tree), str(second_tree)))
        second_head = self.git(second_tree, 'rev-parse', 'HEAD')
        self.terminals[1].update(state='live', labels={'publish': 'x-2'})
        self.terminals.append(dict(address='t3', state='live', labels={'publish': 'x-1'}))
        self.terms.write_text(json.dumps(self.terminals))
        holds = self.root/'holds'
        entered = self.root/'entered'
        second_gate = self.root/'second-gate'
        first = [sys.executable, '-S', SCRIPT, *PUBLISH, '--serial', '--gate',
                 f'touch "$HOME/entered"; read go; exit {first_exit}']
        second = [sys.executable, '-S', SCRIPT, 'publish', 'x-2', '--title', 'Second',
                  '--after', 'x-1', '--gate', 'touch "$HOME/second-gate"; read go']

        def holds_now():
            return json.loads(holds.read_text())

        def wait_for(predicate, process):
            deadline = time.monotonic() + 10
            while not predicate():
                if process.poll() is not None:
                    self.fail(process.communicate()[0])
                self.assertLess(time.monotonic(), deadline)
                time.sleep(.02)

        with subprocess.Popen(first, cwd=self.repo, env=dict(self.env, HC_TERMINAL_ID='t3'), stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) as ahead:
            try:
                wait_for(entered.exists, ahead)
                self.assertEqual(holds_now()['x-1']['reason'], 'Publishing in Herdr terminal t3')
                self.assertEqual(holds_now()['x-1']['waits_on'], 'rescope')
                with subprocess.Popen(second, cwd=self.repo, env=dict(self.env, HC_TERMINAL_ID='t2'),
                                      stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                      stderr=subprocess.STDOUT, text=True) as queued:
                    try:
                        wait_for(lambda: 'x-2' in holds_now(), queued)
                        self.assertEqual(holds_now()['x-2']['waits_on'], 'x-1')
                        self.assertFalse(second_gate.exists())
                        self.assertEqual(self.git(second_tree, 'rev-parse', 'HEAD'), second_head)
                        if cancel:
                            queued.terminate()
                            second_out = queued.communicate(timeout=10)[0]
                            self.assertEqual(queued.returncode, 143, second_out)
                            self.assertNotIn('x-2', json.loads(holds.read_text()))
                            self.assertFalse(second_gate.exists())
                            return
                        first_out = ahead.communicate('go\n', timeout=10)[0]
                        self.assertEqual(ahead.returncode, 1 if first_exit else 0, first_out)
                        wait_for(second_gate.exists, queued)
                        remaining = holds_now()
                        if first_exit:
                            self.assertNotIn('x-1', remaining)
                        else:
                            self.assertEqual(remaining['x-1']['waits_on'], URL)
                        self.assertEqual(remaining['x-2']['reason'], 'Publishing in Herdr terminal t2')
                        self.assertEqual(remaining['x-2']['waits_on'], 'rescope')
                        second_out = queued.communicate('go\n', timeout=10)[0]
                        self.assertEqual(queued.returncode, 0, second_out)
                        self.assertEqual(holds_now()['x-2']['waits_on'], URL)
                        self.assertNotIn('ticket', json.loads(self.terms.read_text())[1]['labels'])
                    finally:
                        if queued.poll() is None:
                            queued.terminate()
                            queued.communicate(timeout=10)
            finally:
                if ahead.poll() is None:
                    ahead.communicate('go\n', timeout=10)

    def test_serial_publish_waits_for_success(self):
        self.assert_serial_publish(0)

    def test_serial_publish_starts_after_failure(self):
        self.assert_serial_publish(7)

    def test_cancelled_serial_publish_releases_its_hold(self):
        self.assert_serial_publish(0, cancel=True)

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
        self.assertEqual(self.git(self.remote, 'show', 'feat/x-1-demo:builds/x-1/brief.md'), 'work at ~/build')
        self.assertTrue(self.git(self.remote, 'show', 'feat/x-1-demo:tickets/x-1.md').endswith('~/build'))
        self.assertEqual(self.git(self.remote, 'show', 'feat/x-1-demo:tickets/x-3.md'), closed.read_text().strip())
        self.assertFalse((self.tree/'tickets/x-2.md').exists())
        self.assertFalse((self.tree/'builds/x-1/gate-fail-1.log').exists())
        (tickets/'x-2.md').unlink()
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        out = subprocess.check_output([sys.executable, SCRIPT.with_name('sync-main.py'), '.'],
                                      cwd=self.repo, env=self.env, text=True)
        # The loop record stays local for the records pull request.
        self.assertEqual([line for line in out.splitlines() if line.startswith('kept ')], ['kept builds/x-1/loop.md'])
        self.assertIn('~/build', current.read_text())
        self.assertEqual(self.git(self.repo, 'diff', '--name-only'), '')
        self.cli(*RETIRE)

    def test_publish_reports_graphql_rate_limit_without_retrying(self):
        self.env['GH_ERROR'] = 'GraphQL: API rate limit already exceeded for user ID 1.'
        command = shlex.join([sys.executable, str(SCRIPT), *PUBLISH,
                              '--gate', 'test -f builds/x-1/report.md'])
        output = self.publish(code=1)
        self.assertEqual([line for line in output.splitlines() if 'rate limit' in line], [
            'failed at pull_request feat/x-1-demo: GitHub GraphQL API rate limit exceeded; '
            f'wait a few minutes; GitHub did not say when. Then rerun: {command}',
        ])
        self.assertEqual([line for line in self.calls.read_text().splitlines() if line.startswith('gh ')], [
            'gh pr list --head feat/x-1-demo --state open --json url,baseRefName,headRefOid --repo demo/alpha',
        ])

    def test_publish_reports_secondary_limit_delay_from_pr_creation(self):
        self.env.update(GH_FAIL_COMMAND='pr create', GH_ERROR='HTTP 403: You have exceeded a secondary rate limit.',
                        GH_ERROR_STDOUT='HTTP/2.0 403 Forbidden\nRetry-After: 90')
        output = self.publish(code=1)
        self.assertIn('GitHub secondary rate limit exceeded; wait at least 90 seconds. Then rerun:', output)
        self.assertEqual(sum(line.startswith('gh pr create ') for line in self.calls.read_text().splitlines()), 1)

    def test_approved_reports_primary_limit_reset_from_refusal(self):
        self.approval_build()
        self.env.update(GH_FAIL_COMMAND='pr view', GH_ERROR='GraphQL: API rate limit exceeded.',
                        GH_ERROR_STDOUT='X-RateLimit-Remaining: 0\nX-RateLimit-Reset: 1797889560')
        output = self.cli('approved', '--pull', PULL, code=2)
        command = shlex.join([sys.executable, str(SCRIPT), 'approved', '--pull', PULL])
        self.assertIn('GitHub GraphQL primary rate limit exceeded; wait until 2026-12-21 21:46:00 UTC. '
                      f'Then rerun: {command}', output)
        self.assertNotIn('gh pr merge', output)

    def test_approved_uses_reset_in_refusal_text(self):
        self.approval_build()
        self.env.update(GH_FAIL_COMMAND='pr view', GH_ERROR='GraphQL: API rate limit already exceeded. '
                        'The rate limit resets at 2026-12-21T22:30:00Z.')
        output = self.cli('approved', '--pull', PULL, code=2)
        self.assertIn('wait until 2026-12-21 22:30:00 UTC. Then rerun:', output)

    def test_publish_preserves_other_github_errors(self):
        self.env['GH_ERROR'] = 'HTTP 403: Resource not accessible by integration'
        output = self.publish(code=1)
        self.assertEqual(output.splitlines()[-4:], [
            "failed at pull_request feat/x-1-demo: Command '('gh', 'pr', 'list', '--head', 'feat/x-1-demo', "
            "'--state', 'open', '--json', 'url,baseRefName,headRefOid', '--repo', 'demo/alpha')' returned non-zero exit status 1.",
            self.env['GH_ERROR'],
            'completed: check_publish, merge, documents, gates, push',
            'remaining: pull_request',
        ])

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
        self.assertEqual(self.git(self.remote, 'ls-tree', '-r', '--name-only', 'feat/x-1-demo').splitlines(),
                         ['builds/x-1/pr.md', 'builds/x-1/report.md', 'code'])  # loop.md rides records.
        self.assertEqual(self.git(self.remote, 'show', 'feat/x-1-demo:code'), 'new')
        self.assertNotIn('Co-Authored-By', self.git(self.remote, 'log', '--format=%B', 'feat/x-1-demo'))
        self.assertEqual(self.calls.read_text().count('gh pr create'), 1)
        self.assertEqual((self.root/'body').read_bytes(), self.body.read_bytes())
        self.assertTrue((self.tree/'.pi/log').exists())
        self.assertTrue(nested.exists())
        self.assertFalse(any(line.startswith('docket ') and not line.startswith(('docket doc path ', 'docket doc show loop ',
                                                                 'docket check --all', 'docket guard paths --json',
                                                                 'docket show x-1 --json',
                                                                 'docket hold --list --json', 'docket hold x-1 --reason '))
                             for line in self.calls.read_text().splitlines()))

    def test_conventional_merge(self):
        for cwd in (self.repo, self.tree):
            self.git(cwd, 'commit', '-q', '--allow-empty', '-m', cwd.name)
        self.git(self.repo, 'push', '-q', 'origin', 'main')
        hook = self.repo/'.git/hooks/commit-msg'
        hook.write_text('#!/bin/sh\ngrep -Eq "^(chore|docs)\\(.+\\): " "$1"\n')
        hook.chmod(0o755)
        self.publish()
        self.assertEqual(self.git(self.tree, 'log', '--merges', '--format=%s'),
                         'chore(x-1): merge main into feat/x-1-demo')

    def test_corrected_body(self):
        self.prepare('--self')
        self.launch('review-start', 'x-1')
        self.cli(*PUBLISH, '--gate', 'true')
        self.calls.write_text('')
        pr = dict(url=URL, baseRefName='main', body=self.body.read_text())
        self.env['PRS'] = json.dumps([pr])
        self.body.write_text(pr['body'].replace('Demo', 'Corrected'))
        self.cli(*PUBLISH, '--gate', 'true')
        self.assertEqual((self.root/'body').read_bytes(), self.body.read_bytes())
        self.assertEqual(self.git(self.remote, 'show', 'feat/x-1-demo:builds/x-1/pr.md'), self.body.read_text().strip())
        self.env['PRS'] = json.dumps([dict(pr, body='human edit on GitHub')])
        self.cli(*PUBLISH, '--gate', 'true')
        calls = self.calls.read_text()
        self.assertEqual(calls.count('gh pr edit'), 1)
        self.assertIn(f'gh pr edit {URL} --body-file {self.tree}/builds/x-1/pr.md', calls)
        self.assertNotIn('gh pr create', calls)

    def test_retry_after_body_commit(self):
        self.prepare('--self')
        self.launch('review-start', 'x-1')
        self.cli(*PUBLISH, '--gate', 'true')
        self.env['PRS'] = json.dumps([dict(url=URL, baseRefName='main')])
        self.body.write_text(self.body.read_text().replace('Demo', 'Corrected'))
        reviewed = self.git(self.tree, 'rev-parse', 'HEAD')
        self.cli(*PUBLISH, '--gate', 'false', code=1)
        self.assertNotEqual(self.git(self.tree, 'rev-parse', 'HEAD'), reviewed)
        self.assertFalse(self.git(self.tree, 'diff', '--name-only', reviewed, 'HEAD', '--', 'code'))
        self.assertIn(URL, self.cli(*PUBLISH, '--gate', 'true'))
        self.assertEqual((self.root/'body').read_bytes(), self.body.read_bytes())

    def test_existing_pr(self):
        self.env['PRS'] = json.dumps([dict(url=URL, baseRefName='main')])
        self.assertIn(URL, self.publish())
        self.assertNotIn('create', self.calls.read_text())

    def launch(self, *args, code=0):
        p = subprocess.run([sys.executable, SCRIPT.with_name('launch.py'), *args], cwd=self.repo,
                           env=self.env, capture_output=True, text=True, timeout=10)
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        return (p.stderr if code else p.stdout).strip()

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
        result = self.launch('prepare', 'x-1', '--name', 'x-1-build', '--worktree', self.tree,
                             '--branch', 'feat/x-1-demo', *args)
        self.body.write_bytes(body)
        return result

    def mockups(self):
        self.env.update(DESIGN='{}', NO_PR='yes')
        brief = Path(self.prepare())
        brief.write_text('## Design\nDesign round: mockups only\n')
        self.launch('start', 'x-1')
        (self.tree/'code').write_text('prototype')
        self.git(self.tree, 'commit', '-qam', 'throwaway')
        self.finish_mockup_terminal()

    def finish_mockup_terminal(self):
        terms = json.loads(self.terms.read_text())
        terms[0]['state'] = 'finished'
        self.terms.write_text(json.dumps(terms))

    def test_round_from_unmerged_origin_with_origin_merge(self):
        self.git(self.repo, 'worktree', 'remove', self.tree)
        self.git(self.repo, 'branch', '-d', 'feat/x-1-demo')
        for branch in ('look', 'viewer'):
            self.git(self.repo, 'switch', '-qc', branch, 'main')
            self.git(self.repo, 'commit', '-qm', branch, '--allow-empty')
            self.git(self.repo, 'push', '-q', 'origin', branch)
        self.git(self.repo, 'switch', '-q', 'main')
        self.git(self.repo, 'worktree', 'add', '-qb', 'feat/x-1-demo', self.tree, 'origin/look')
        self.env.update(DESIGN='{}', NO_PR='yes')
        Path(self.prepare('--also', 'x-2', '--also', 'x-4')).write_text('## Design\nDesign round: mockups only\n')
        self.launch('start', 'x-1')
        self.git(self.tree, 'merge', '-q', '--no-edit', 'origin/viewer')
        self.git(self.tree, 'commit', '-qm', 'prototype', '--allow-empty')
        self.finish_mockup_terminal()

        assets = self.root/'assets'
        self.git(self.repo, 'worktree', 'add', '--quiet', '--detach', assets)
        self.git(assets, 'switch', '-q', '--orphan', 'pr-assets')
        tickets = ('x-1', 'x-2', 'x-4')
        for ticket in tickets:
            folder = assets/ticket/'look'
            folder.mkdir(parents=True)
            (folder/'plan.png').write_bytes(b'\x89PNG\r\n\x1a\nplan')
        self.git(assets, 'add', '.')
        self.git(assets, 'commit', '-qm', 'mockups')
        self.git(assets, 'push', '-q', 'origin', 'pr-assets')
        pin = self.git(assets, 'rev-parse', 'HEAD')
        self.report.write_text(''.join(f'Image: https://github.com/test/demo/blob/{pin}/{ticket}/look/plan.png?raw=true\n'
                                       for ticket in tickets))
        questions = [dict(id=f'x-q-{i}', ticket=ticket, kind='design', status='open')
                     for i, ticket in enumerate(tickets, 1)]
        self.env['ANSWERS'] = json.dumps(questions[:1])
        retire = ('retire', 'x-1', '--design-round')
        refusal = self.cli(*retire, code=2)
        self.assertNotIn('docket question new --ticket x-1', refusal)
        for ticket in tickets[1:]:
            self.assertIn(f'docket question new --ticket {ticket} --kind design', refusal)
        self.env['ANSWERS'] = json.dumps(questions)
        self.cli(*retire)
        self.assertFalse(self.tree.exists())
        self.assertFalse(self.git(self.repo, 'branch', '--list', 'feat/x-1-demo'))

    def test_round_local_base_even_with_prototype_remote(self):
        self.git(self.tree, 'commit', '-qm', 'local base', '--allow-empty')
        base = self.git(self.tree, 'rev-parse', 'HEAD')
        self.mockups()
        for extra in ((), ('--discard-design-branch',)):
            refusal = self.cli('retire', 'x-1', '--design-round', *extra, code=2)
            self.assertIn(base, refusal)
            self.assertIn('--discard-design-branch', refusal)
            self.assertTrue(self.tree.exists())

        self.git(self.tree, 'push', '-q', 'origin', 'feat/x-1-demo')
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
        self.git(self.repo, 'branch', 'feat/x-1-demo', 'HEAD')
        self.calls.write_text('')
        self.status.write_text('in_progress')
        self.cli(*retire, code=2)
        self.assertTrue(self.git(self.repo, 'branch', '--list', 'feat/x-1-demo'))

    def round_image(self):
        asset = self.root/'assets'
        self.git(self.repo, 'worktree', 'add', '--quiet', '--detach', asset)
        self.git(asset, 'switch', '-q', '--orphan', 'pr-assets')
        folder = asset/'x-1/badge'
        folder.mkdir(parents=True)
        (folder/'plan.png').write_bytes(b'\x89PNG\r\n\x1a\nplan')
        self.git(asset, 'add', '.')
        self.git(asset, 'commit', '-qm', 'mockups')
        pin = self.git(asset, 'rev-parse', 'HEAD')
        return asset, f'https://github.com/test/demo/blob/{pin}/x-1/badge/plan.png?raw=true'

    def design_image_args(self):
        name = 'x-1/badge/plan.png'
        folder = self.tree/'.pi/design/x-1/badge'
        folder.mkdir(parents=True)
        (folder/'plan.png').write_bytes(b'\x89PNG\r\n\x1a\nplan')
        (folder/'unreviewed.png').write_bytes(b'\x89PNG\r\n\x1a\nother')
        self.env['DISPATCH_OWNER_NAMES'] = 'Alex'
        return 'design-images', 'x-1', '--png', name

    def start_nonvisual_for_design_images(self):
        Path(self.prepare()).write_text(NONVISUAL)
        self.launch('start', 'x-1')
        self.report.write_text('Draft report\n')
        return self.design_image_args()

    def test_design_images_publishes_untracked_png_before_live_pick(self):
        args = self.start_nonvisual_for_design_images()
        self.env['DESIGN'] = '{}'  # Labelled, with no approved design question yet.

        out = self.cli(*args)

        pin = self.git(self.remote, 'rev-parse', 'pr-assets')
        self.assertIn(f'Image: https://github.com/test/demo/blob/{pin}/x-1/badge/plan.png?raw=true', out)
        data = subprocess.check_output(['git', 'show', f'{pin}:x-1/badge/plan.png'], cwd=self.remote, env=self.env)
        self.assertEqual(data, b'\x89PNG\r\n\x1a\nplan')
        self.assertEqual(self.git(self.remote, 'ls-tree', '-r', '--name-only', pin), 'x-1/badge/plan.png')
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'))

    def test_design_images_refuses_unlabelled_live_build(self):
        args = self.start_nonvisual_for_design_images()

        self.assertIn('x-1 needs the design label', self.cli(*args, code=2))
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'pr-assets'))

    def test_design_images_refuses_tracked_png_for_labelled_live_build(self):
        args = self.start_nonvisual_for_design_images()
        self.env['DESIGN'] = '{}'
        image = '.pi/design/x-1/badge/plan.png'
        self.git(self.tree, 'add', '-f', image)
        with self.subTest(tracked_in='index only'):
            self.assertIn('keep mockups out of the build branch', self.cli(*args, code=2))
        self.git(self.tree, 'commit', '-qm', 'mockup accidentally committed')
        with self.subTest(tracked_in='index and HEAD'):
            self.assertIn('keep mockups out of the build branch', self.cli(*args, code=2))
        self.git(self.tree, 'rm', '--cached', image)
        with self.subTest(tracked_in='HEAD only'):
            self.assertIn('keep mockups out of the build branch', self.cli(*args, code=2))
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'pr-assets'))

    def test_design_images_ignores_base_mention_but_refuses_new_line(self):
        guide = self.base_with_existing_owner_mention()
        self.mockups()
        self.report.write_text('Draft report\n')
        args = self.design_image_args()
        guide.write_text('Raised by Alex in owner chat\nNew title\nOverview\n', encoding='utf-8')
        self.git(self.tree, 'commit', '-qam', 'edit the title only')
        self.cli(*args)
        pin = self.git(self.remote, 'rev-parse', 'pr-assets')
        guide.write_text(guide.read_text(encoding='utf-8') + 'Another request by Alex', encoding='utf-8')
        self.git(self.tree, 'commit', '-qam', 'add a new mention')
        self.assertIn('guide.txt:4:', self.cli(*args, code=2))
        self.assertEqual(self.git(self.remote, 'rev-parse', 'pr-assets'), pin)

    def test_design_images_refuses_owner_name_in_round_fixture(self):
        self.mockups()
        self.report.write_text('Draft report\n')
        args = self.design_image_args()
        fixture = self.tree/'.pi/prototype.txt'
        fixture.write_text('Mockup\nRaised by Alex in owner chat\n')
        self.git(self.tree, 'add', '-f', '.pi/prototype.txt')
        self.git(self.tree, 'commit', '-qm', 'render fixture')
        out = self.cli(*args, code=2)
        self.assertIn('.pi/prototype.txt:2:', out)
        self.assertIn('use a placeholder name', out)
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'pr-assets'))

    def test_design_images_refuses_owner_name_in_draft_report(self):
        self.mockups()
        self.report.write_text('Draft report\nRaised by aLEX in owner chat\n')
        args = self.design_image_args()
        self.env['DISPATCH_OWNER_NAMES'] = ' , Taylor , Alex '
        out = self.cli(*args, code=2)
        self.assertIn('report.md:2:', out)
        self.assertNotIn('aLEX', out)
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'pr-assets'))

    def test_design_images_refuses_unconfigured_names(self):
        self.mockups()
        self.report.write_text('Draft report\n')
        args = self.design_image_args()
        self.env.pop('DISPATCH_OWNER_NAMES')
        out = self.cli(*args, code=2)
        self.assertIn('owner names not configured; set DISPATCH_OWNER_NAMES', out)
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'pr-assets'))

    def test_design_images_pushes_only_reviewed_pngs_for_clean_text(self):
        self.mockups()
        self.report.write_text('Raised by Sam in owner chat\n')
        (self.tree/'code').write_text('Raised by Sam in owner chat; Alexandria is a city.\n')
        (self.tree/'sample.bin').write_bytes(b'\0Raised by Alex in owner chat\0')
        self.git(self.tree, 'add', 'code', 'sample.bin')
        self.git(self.tree, 'commit', '-qm', 'capture fixtures')
        out = self.cli(*self.design_image_args())
        pin = self.git(self.remote, 'rev-parse', 'pr-assets')
        self.assertIn(f'Image: https://github.com/test/demo/blob/{pin}/x-1/badge/plan.png?raw=true', out)
        self.assertEqual(self.git(self.remote, 'ls-tree', '-r', '--name-only', pin), 'x-1/badge/plan.png')
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'))

    def test_design_images_refuses_the_build_terminal(self):
        self.mockups()
        self.report.write_text('Draft report\n')
        self.env['HC_TERMINAL_ID'] = 't1'
        out = self.cli(*self.design_image_args(), code=2)
        self.assertIn('run from the recorded coordinator terminal', out)
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'pr-assets'))

    def answered_round(self):
        self.mockups()
        asset, url = self.round_image()
        self.git(asset, 'push', '-q', 'origin', 'pr-assets')
        self.report.write_text(f'Image: {url}\n')
        proposal = 'e' * 64
        question = dict(id='x-q-1', ticket='x-1', kind='design', status='answered',
                        answer={'pick': ['Keep colour']}, evidence=[url],
                        design_options={'Keep colour': {'badge': {'after': url}}})
        self.env.update(ANSWERS=json.dumps([question]), DESIGN=json.dumps(dict(
            question, proposal=proposal, design_approved=True, approved_option='Keep colour')))
        return f'x-1 x-q-1 {proposal} Keep colour'

    def test_closed_ticket_requires_discard_before_retiring_a_design_round(self):
        self.answered_round()
        self.status.write_text('closed')
        self.calls.write_text('')
        tip = self.git(self.tree, 'rev-parse', 'HEAD')
        terms = self.terms.read_text()
        loop = self.docs/'loop.md'
        previous = loop.read_text()

        out = self.cli('retire', 'x-1', '--design-round', code=2)

        self.assertIn('refused at check_retire x-1: x-1 is closed; use --discard-design-branch', out)
        self.assertIn('completed: none', out)
        self.assertEqual(self.git(self.tree, 'rev-parse', 'HEAD'), tip)
        self.assertEqual(self.git(self.repo, 'rev-parse', 'refs/heads/feat/x-1-demo'), tip)
        self.assertFalse(self.git(self.repo, 'branch', '--list', 'archive/feat/x-1-demo'))
        self.assertEqual(self.terms.read_text(), terms)
        self.assertEqual(loop.read_text(), previous)

    def test_design_discard_refuses_unrelated_live_terminal_in_worktree(self):
        self.mockups()
        rows = json.loads(self.terms.read_text())
        rows.append(dict(address='t8', state='live', cwd=str(self.repo),
                         foreground={'cwd': str(self.tree / 'child')}))
        self.terms.write_text(json.dumps(rows))
        out = self.cli('retire', 'x-1', '--design-round', '--discard-design-branch', code=1)
        self.assertIn(f'keeping {self.tree}: live Herdr terminal t8', out)
        self.assertTrue(self.tree.exists())
        self.assertIn('feat/x-1-demo', self.git(self.repo, 'branch'))
        self.assertNotIn('hc kill t8', self.calls.read_text())

    def test_design_retire_does_not_overwrite_an_earlier_archive(self):
        self.answered_round()
        earlier = self.git(self.repo, 'rev-parse', 'HEAD')
        self.git(self.repo, 'branch', 'archive/feat/x-1-demo', earlier)
        tip = self.git(self.tree, 'rev-parse', 'HEAD')
        self.cli('retire', 'x-1', '--design-round')
        self.assertEqual(self.git(self.repo, 'rev-parse', 'refs/heads/archive/feat/x-1-demo'), earlier)
        self.assertEqual(self.git(self.repo, 'rev-parse', 'refs/heads/archive/feat/x-1-demo-2'), tip)

    def test_go_after_pick_names_the_retire_command_then_launches(self):
        pick = self.answered_round()
        self.env.update(SLOT='1', SLOT_JOB='after_pick', SLOT_REPLY='{"state":"granted"}')
        fills = self.root/'fills.md'
        template = (SCRIPT.parents[1]/'brief-template.md').read_text()
        fills.write_text(''.join(f'## {heading}\n{pick if heading == "Design" else heading}\n'
                                 for heading in re.findall(r'<<FILL: (.*?)>>', template)))
        go = ('go', 'x-1', '--name', 'x-1-build', '--branch', 'feat/x-1-demo', '--from', str(fills))
        loop = self.docs/'loop.md'
        previous = loop.read_text()
        self.assertIn('closeout.py retire x-1 --design-round', self.launch(*go, code=2))
        self.assertEqual(loop.read_text(), previous)
        self.assertEqual((self.tree/'code').read_text(), 'prototype')
        tip = self.git(self.tree, 'rev-parse', 'HEAD')
        self.assertIn('archived as archive/feat/x-1-demo', self.cli('retire', 'x-1', '--design-round'))
        self.assertEqual(self.git(self.repo, 'rev-parse', 'refs/heads/archive/feat/x-1-demo'), tip)
        self.assertEqual(self.launch(*go).splitlines()[-1], 't1')
        # The after-pick build gets the default sibling folder named for it.
        self.assertEqual((self.root/'demo-worktrees'/'x-1-build'/'code').read_text(), 'old')
        self.assertEqual(self.stage_log()[-1]['to'], 'build')
        self.assertEqual(json.loads(self.terms.read_text())[0]['state'], 'live')

    def test_retire_keeps_a_dirty_answered_design_round(self):
        self.answered_round()
        self.terms.write_text('[]')
        (self.tree/'code').write_text('unsaved prototype edits')
        refusal = self.cli('retire', 'x-1', '--design-round', code=2)
        self.assertIn('dirty worktree', refusal)
        self.assertEqual((self.tree/'code').read_text(), 'unsaved prototype edits')
        self.assertFalse(self.git(self.repo, 'branch', '--list', 'archive/feat/x-1-demo'))

    def test_retire_keeps_a_live_answered_design_round(self):
        self.answered_round()
        launched = json.loads(self.terms.read_text())
        launched[0]['state'] = 'live'
        self.terms.write_text(json.dumps(launched))
        terms = self.terms.read_text()
        refusal = self.cli('retire', 'x-1', '--design-round', code=2)
        self.assertIn('live terminal t1', refusal)
        self.assertEqual(self.terms.read_text(), terms)
        self.assertTrue(self.tree.is_dir())
        self.assertFalse(self.git(self.repo, 'branch', '--list', 'archive/feat/x-1-demo'))

    def test_round_to_publish(self):
        self.mockups()
        retire = ('retire', 'x-1', '--design-round')
        asset, url = self.round_image()
        pin = self.git(asset, 'rev-parse', 'HEAD')
        self.report.write_text(f'Image: {url}\n')
        self.cli(*retire, code=2)  # local only
        self.git(asset, 'push', '-q', 'origin', 'pr-assets')
        for bad in ('', url.replace('demo', 'other'), url.replace(pin, HEAD),
                    url + '\nOther: ' + url.replace('plan', 'missing'),
                    url + '\nImage: ' + url.replace('plan', 'missing')):
            self.report.write_text(f'Image: {bad}\n')
            self.cli(*retire, code=2)
        self.report.write_text(f'Keep colour: badge\nImage: {url}\n')
        terms = self.terms.read_text()
        tip = self.git(self.tree, 'rev-parse', 'HEAD')
        loop = self.docs/'loop.md'
        before_retire = loop.read_text()
        question = dict(id='x-q-1', ticket='x-1', kind='design', status='open')
        for questions in ([], [dict(question, status='withdrawn')], [dict(question, kind='confirm')]):
            with self.subTest(questions=questions):
                self.env['ANSWERS'] = json.dumps(questions)
                refusal = self.cli(*retire, code=2)
                self.assertIn('docket question new --ticket x-1 --kind design', refusal)
                self.assertEqual(self.git(self.tree, 'rev-parse', 'HEAD'), tip)
                self.assertEqual(self.git(self.repo, 'rev-parse', 'refs/heads/feat/x-1-demo'), tip)
                self.assertEqual(self.terms.read_text(), terms)
                self.assertEqual(loop.read_text(), before_retire)

        self.env['ANSWERS'] = json.dumps([question])
        self.cli(*retire)
        self.assertFalse(self.tree.exists())
        self.assertEqual(json.loads(self.terms.read_text()), [])
        self.assertEqual(self.status.read_text(), 'open')
        self.assertNotIn('gh pr', self.calls.read_text())
        self.assertFalse(self.git(self.repo, 'branch', '--list', 'feat/x-1-demo'))

        proposal = 'e' * 64
        line = f'x-1 x-q-1 {proposal} Keep colour'
        self.env['DESIGN'] = json.dumps(dict(id='x-q-1', ticket='x-1', kind='design', status='answered',
            proposal=proposal, design_approved=True, approved_option='Keep colour', answer={'pick': ['Keep colour']},
            design_options={'Keep colour': {'badge': [url]}}))
        brief = Path(self.launch('prepare', 'x-1', '--name', 'x-1-build', '--branch', 'feat/x-1-demo',
                                 '--worktree', self.tree))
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
        self.launch('review-start', 'x-1')
        self.assertIn(URL, self.cli(*PUBLISH, '--gate', 'test -f builds/x-1/report-r2.md'))
        tip = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        entries = self.stage_log()
        i, = [i for i, e in enumerate(entries) if e.get('check') == 'review']
        entry = entries[i]
        self.assertEqual((entry['head'], entry['result'], entry['stage']), (tip, 'pass', 'review'))
        self.assertEqual(entries[i+1]['to'], 'try-it')
        self.assertEqual(entries[i+2]['to'], 'publish')

    def test_self_closeout(self):
        self.assertEqual(self.prepare('--self'), str(self.tree))
        self.assertIn('gate', self.cli(*PUBLISH, code=2))
        self.launch('review-start', 'x-1')
        self.calls.write_text('')
        self.assertIn(URL, self.cli(*PUBLISH, '--gate', 'test -f builds/x-1/pr.md'))
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        self.cli(*RETIRE)
        calls = self.calls.read_text().splitlines()
        self.assertIn('hc ls --all --label role=issue-chat --label ticket=x-1 --json', calls)
        self.assertIn('hc ls --all --json', calls)
        self.assertFalse(any(line.startswith(('hc kill ', 'hc rm ')) for line in calls))
        self.assertFalse(self.tree.exists())
        self.assertEqual(self.status.read_text(), 'closed')

    def test_launch_to_closeout(self):
        brief = Path(self.prepare('--also', 'x-2'))
        self.report.write_text('tested')
        self.assertIn('missing Terminal in loop.md', self.publish(2))
        brief.write_text(NONVISUAL)
        self.launch('start', 'x-1')
        self.launch('review-start', 'x-1')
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

    def test_restart_with_archived_attempt_publishes_current_records(self):
        brief = Path(self.prepare())
        brief.write_text(NONVISUAL)
        self.launch('start', 'x-1')
        self.terms.write_text('[]')  # The first attempt stopped without a report.
        loop = self.docs / 'loop.md'
        snapshot = loop.read_text()
        archive = self.root / '.local/state/dispatch/abandoned/demo/x-1/1'
        archive.mkdir(parents=True)
        (archive / 'brief.md').write_text(brief.read_text())
        (archive / 'loop.md').write_text(snapshot)

        self.launch('restart', 'x-1')
        self.assertIn('previous terminal t1', loop.read_text())
        self.report.write_text('verified after restart')
        self.launch('review-start', 'x-1')
        self.assertIn(URL, self.publish())

        published = self.git(self.remote, 'ls-tree', '-r', '--name-only', 'feat/x-1-demo', 'builds/x-1')
        self.assertEqual(published.splitlines(), ['builds/x-1/brief.md', 'builds/x-1/pr.md', 'builds/x-1/report.md'])
        self.assertEqual(self.git(self.remote, 'show', 'feat/x-1-demo:builds/x-1/report.md'), 'verified after restart')
        self.assertEqual((archive / 'brief.md').read_text(), NONVISUAL)
        self.assertEqual((archive / 'loop.md').read_text(), snapshot)

    def test_publish_refuses_abandoned_attempt_with_recovery_hint(self):
        stray = 'builds/x-1/abandoned-2026-12-17/brief.md'
        (self.repo / stray).parent.mkdir()
        (self.repo / stray).write_text('abandoned brief')
        self.env['CHECK_ALL'] = json.dumps(dict(valid=False, errors=[dict(
            file=stray, reason='not a document layout path', command='docket doc path brief x-1')]))
        out = self.publish(1)
        self.assertIn(f'{stray}: not a document layout path', out)
        self.assertIn('recovery.md → Abandoned attempt records', out)
        self.assertEqual(self.git(self.tree, 'status', '--short'), '')

    def test_publish_accepts_design_pack_under_evidence(self):
        self.use_real_documents_with_stray_notes()
        evidence = self.docs / 'evidence'
        evidence.mkdir()
        pack = evidence / 'design-pack.md'
        pack.write_text('# Design pack\n')
        self.assertIn(URL, self.publish())
        self.assertEqual(pack.read_text(), '# Design pack\n')
        self.assertFalse((self.tree / 'builds/x-1/evidence').exists())

    def test_publish_refuses_stray_design_pack_with_evidence_hint(self):
        self.use_real_documents_with_stray_notes()
        (self.docs / 'design-pack.md').write_text('# Design pack\n')
        out = self.publish(1)
        self.assertIn('builds/x-1/design-pack.md: not a document layout path', out)
        self.assertIn('builds/x-1/evidence/', out)
        self.assertEqual(self.git(self.tree, 'status', '--short'), '')

    def test_publish_after_parked_round(self):
        self.use_real_documents()
        Path(self.prepare()).write_text(NONVISUAL)
        self.launch('start', 'x-1')
        self.report.write_text('obsolete')
        self.terms.write_text('[]')
        reviewed = self.git(self.tree, 'rev-parse', 'HEAD')
        brief = Path(self.launch('round', 'x-1'))
        self.assertEqual(brief, self.docs/'brief-r2.md')
        brief.write_text(NONVISUAL)
        self.launch('start', 'x-1')
        (self.docs/'report-r2.md').write_text('verified')
        self.launch('review-start', 'x-1')
        self.cli(*PUBLISH, '--gate', 'test -e builds/x-1/report.md')
        self.assertEqual(self.git(self.remote, 'show', 'feat/x-1-demo:builds/x-1/report-r2.md'), 'verified')
        published = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        self.assertNotEqual(published, reviewed)
        checks = [(e['check'], e['head'], e['result'], e['stage']) for e in self.stage_log()
                  if e['kind'] == 'check']
        self.assertEqual(checks, [('review', reviewed, 'findings', 'review'),
                                  ('gate', published, 'pass', 'review'),
                                  ('review', published, 'pass', 'review')])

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
        self.launch('review-start', 'x-1')
        self.cli(*PUBLISH, '--gate', 'test -e builds/x-1/report.md')
        self.assertEqual(self.git(self.remote, 'show', 'feat/x-1-demo:builds/x-1/report-r2.md'), 'verified')
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        self.cli(*RETIRE)
        self.assertFalse(self.tree.exists())
        next_brief = self.launch('prepare', 'x-1', '--name', 'x-1-another', '--branch', 'feat/another')
        self.assertEqual(Path(next_brief), self.docs/'brief-r2.md')
        source = self.root/'sections.md'
        names = re.findall('<<FILL: (.*?)>>', Path(next_brief).read_text())
        source.write_text(''.join(f'## {name}\nupdated\n' for name in names))
        self.launch('fill', 'x-1', '--from', source)
        self.assertNotIn('<<FILL:', Path(next_brief).read_text())
        self.assertEqual(brief.read_text(), NONVISUAL)
        self.assertIn('- Report: ~/demo/builds/x-1/report-r3.md', loop.read_text())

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
        self.launch('review-start', 'x-1')
        self.publish()
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        self.cli(*RETIRE)
        second = Path(self.launch('prepare', 'x-1', '--name', 'x-1-build', '--branch', 'feat/x-1-demo',
                                  '--worktree', self.tree))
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
        self.assertIn('- Report: ~/demo/builds/x-1/report-r2.md', (self.docs/'loop.md').read_text())
        self.launch('review-start', 'x-1')
        self.cli(*PUBLISH, '--gate', 'docket check')
        self.assertEqual((self.tree/'builds/x-1/report-r2.md').read_text(), 'second')
        self.assertEqual((self.root/'body').read_bytes(), self.body.read_bytes())
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        self.cli(*RETIRE)
        self.launch('prepare', 'x-1', '--self', '--design', 'none', '--name', 'x-1-third', '--branch', 'docs/third')
        self.assertIn('Author: coordinator', (self.docs/'loop.md').read_text())
        self.assertEqual(self.report.read_text(), 'first')
        self.assertEqual(sorted(p.name for p in self.docs.iterdir()),
                         ['brief-r2.md', 'brief.md', 'gates.json', 'loop.md', 'pr.md', 'report-r2.md', 'report.md'])
        receipt = json.loads((self.docs/'gates.json').read_text())
        self.assertEqual(receipt['tip'], self.git(self.repo, 'rev-parse', 'HEAD'))
        self.assertEqual(receipt['gates'][0]['command'], 'docket check')

    def test_keep_requires_one_form_before_any_calls(self):
        for args in [(), ('--step', 'Try', '--question', 'OK?'), ('--step', ' '),
                     ('--waits-on', 'owner'), ('--question', 'OK?', '--copy', 'run'),
                     ('--abandon', '--step', 'Try'), ('--abandon', '--question', 'OK?'),
                     ('--abandon', '--waits-on', 'x-4')]:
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
        loop.write_text(loop.read_text().replace('feat/x-1-demo', 'main').replace(str(self.tree), str(self.repo)))
        self.assertIn('default', self.publish(2))

    def test_no_gate(self):
        self.assertIn('gate', self.cli(*PUBLISH, code=2))

    def test_quiet_steps(self):
        self.prepare('--self')
        self.launch('review-start', 'x-1')
        out = self.cli(*PUBLISH, '--gate', 'echo noise; echo warning >&2')
        self.assertEqual(list(self.docs.glob('gate-fail-*.log')), [])
        self.assertEqual(out.splitlines(), [
            'check_publish x-1: ok', 'merge main: ok', 'documents x-1: ok',
            'gates feat/x-1-demo: ok', 'push feat/x-1-demo: ok',
            f'Commits made in {self.tree} after this point are not in the pull request.',
            'pull_request feat/x-1-demo: ok',
            URL, f'Review in docket’s Pull requests screen: {URL}',
            'stage x-1: review -> publish', 'stage x-1: publish -> merge-approval'])
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        self.assertEqual(self.cli(*RETIRE).splitlines(), [
            'check_retire x-1: ok', 'sync_main main: ok', 'verify_merged feat/x-1-demo: ok',
            'ticket x-1: closed', 'build_previews x-1-build: ok', 'try_it_previews try-it-x-1: ok',
            f'remove_tree {self.tree}: ok', 'remove_branch feat/x-1-demo: ok',
            'stage x-1: merge-approval -> integrate', 'stage x-1: integrate -> close-out',
            'stage x-1: close-out -> end'])

    def test_failed_gate_diagnostics(self):
        self.prepare('--self')
        out = self.cli(*PUBLISH, '--gate', 'echo passed', '--gate',
                       'echo details; echo problem >&2; exit 3', code=1)
        self.assertNotIn('passed', out)
        self.assertIn('failed at gates feat/x-1-demo', out)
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
        stdout = b'first\ngate: build 12s\n' + b'progress\n' * 100 + b'last\xff\n'
        (self.root/'stdout').write_bytes(stdout)
        for n in (1, 2):
            stderr = f'problem {n}\ngate: total 30s (including slot wait)\n'.encode()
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

    def test_gate_failure_with_an_uncollected_group_member(self):
        # The helper leaves the gate's group and does not collect its exited child,
        # so the group holds only that child when the gate shell fails.
        helper = shlex.join((sys.executable, '-c', '''
import os, time
from pathlib import Path

child = os.fork()
if child == 0:
    os._exit(0)
os.setsid()
Path('helper-ready').touch()
time.sleep(1.5)
'''))
        command = (f'{helper} </dev/null >/dev/null 2>&1 & '
                   'while [ ! -e helper-ready ]; do sleep .02; done; rm helper-ready; '
                   'echo details; echo problem >&2; exit 37')
        out = self.cli('gate', 'x-1', '--gate', command, code=1, timeout=30)
        self.assertNotIn('PermissionError', out)
        self.assertIn('\ndetails\n', out)
        self.assertIn('\nproblem\n', out)
        log = (self.docs/'gate-fail-1.log').read_text()
        self.assertIn('exit: 37', log)
        self.assertIn('details\n', log)
        self.assertIn('problem\n', log)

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

    def test_review_survives_failed_push_until_next_round(self):
        self.use_real_documents()
        Path(self.prepare()).write_text(NONVISUAL)
        self.launch('start', 'x-1')
        self.report.write_text('verified')
        loop = self.docs/'loop.md'

        def unreported(report):
            board = dict(board='empty', stale_holds=[], finished_epics=[], go_outside_queue=[],
                         needs_design=[], needs_attention=[], skipped_builds=[],
                         unreported=[{'id': 'x-1', 'report': str(report)}])
            env = dict(self.env, BOARD_TEST='1', STALLED=json.dumps(board))
            env.pop('HC_TERMINAL_ID')
            result = subprocess.run([sys.executable, SCRIPT.with_name('go-state.py')], cwd=self.repo,
                                    env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 4, result.stderr)
            return json.loads(result.stdout)['unreported']

        self.cli(*PUBLISH, code=2)  # Missing gate: not accepted yet.
        self.assertTrue(unreported(self.report))
        self.launch('review-start', 'x-1')
        hook = self.remote/'hooks/pre-receive'
        hook.write_text('#!/bin/sh\nexit 1\n')
        hook.chmod(0o755)
        for _ in range(2):
            self.assertIn('failed at push', self.publish(code=1))
            self.assertEqual(unreported(self.report), [])
        self.assertEqual(loop.read_text().count('- Reviewed: '), 1)
        self.assertIn('- Reviewed: ~/demo/builds/x-1/report.md at ', loop.read_text())

        self.terms.write_text('[]')
        Path(self.launch('round', 'x-1')).write_text(NONVISUAL)
        self.launch('start', 'x-1')
        report = self.docs/'report-r2.md'
        report.write_text('corrected')
        self.assertTrue(unreported(report))

    def test_running_publish_is_not_unreported(self):
        self.prepare('--self')  # No report acknowledgement: isolate the live publish lock.
        board = dict(board='empty', stale_holds=[], finished_epics=[], go_outside_queue=[], needs_design=[],
                     needs_attention=[], skipped_builds=[], unreported=[{'id': 'x-1'}, {'id': 'x-2'}])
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
        self.assertNotIn('feat/x-1-demo', self.git(self.remote, 'branch', '--list'))

    def test_stop_during_gate(self):
        gate = f'echo "{self.STOP}" > "$HOME/notes"'
        self.assertIn('stop abc', self.cli(*PUBLISH, '--gate', gate, code=1))
        self.assertNotIn('feat/x-1-demo', self.git(self.remote, 'branch', '--list'))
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

    def test_build_pass_survives_clean_base_merge_and_documents(self):
        command = 'git rev-parse HEAD >> "$HOME/runs"'
        start = self.git(self.tree, 'rev-parse', 'HEAD')
        self.cli('gate', 'x-1', '--gate', command)
        self.cli('gate', 'x-1', '--gate', command)
        base = self.work_branch()
        self.cli(*PUBLISH, '--gate', command)
        tip = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        self.assertEqual(self.git(self.tree, 'rev-parse', 'HEAD^^2'), base)
        record = json.loads((self.docs/'gates.json').read_text())
        self.assertEqual(record['tip'], tip)
        self.assertEqual(record['tested'], start)
        self.assertEqual(record['documents'], ['builds/x-1/pr.md', 'builds/x-1/report.md'])
        self.cli(*PUBLISH, '--gate', command)
        self.assertEqual((self.root/'runs').read_text().splitlines(), [start])

    def test_publish_reuses_builder_pass_after_no_op_base_merge(self):
        command = 'git rev-parse HEAD >> "$HOME/runs"; echo "gate: build 12s" >&2'
        (self.tree/'code').write_text('feature')
        self.git(self.tree, 'commit', '-qam', 'feature')
        tested = self.git(self.tree, 'rev-parse', 'HEAD')
        self.cli('gate', 'x-1', '--gate', command)
        self.cli(*PUBLISH, '--gate', command)
        tip = self.git(self.tree, 'rev-parse', 'HEAD')
        self.assertEqual(self.git(self.tree, 'show', '-s', '--format=%P', tip), tested)
        self.assertEqual((self.root/'runs').read_text().splitlines(), [tested])
        pr = dict(url=PULL, state='OPEN', headRefOid=tip, headRefName='feat/x-1-demo', baseRefName='main',
                  isCrossRepository=False, statusCheckRollup=[])
        self.env.update(PRS=json.dumps([pr]), VIEW=json.dumps(pr), URL=PULL, RECORD=RECORD.replace(HEAD, tip),
                        CHECKOUT=json.dumps(dict(checkout=str(self.repo), reason='tracked')))
        merge = f'gh pr merge 7 --merge --repo demo/alpha --match-head-commit {tip}'
        self.assertIn(merge, self.cli('approved', 'x-1'))
        self.assertIn(merge, self.cli('approved', '--pull', PULL))
        record = json.loads((self.docs/'gates.json').read_text())
        self.assertEqual((record['tested'], record['tip']), (tested, tip))
        self.assertEqual(record['documents'], ['builds/x-1/pr.md', 'builds/x-1/report.md'])
        self.assertEqual(record['gates'][0]['timing'], ['gate: build 12s'])
        self.cli('regate', 'x-1')
        self.assertEqual((self.root/'runs').read_text().splitlines(), [tested, tip])
        record = json.loads((self.docs/'gates.json').read_text())
        self.assertEqual(record['gates'][0]['timing'], ['gate: build 12s'])

    def test_document_retry_keeps_pass_after_clean_merge(self):
        command = 'echo ran >> "$HOME/runs"'
        self.cli('gate', 'x-1', '--gate', command)
        self.work_branch()
        hook = self.repo/'.git/hooks/pre-commit'
        hook.parent.mkdir(exist_ok=True)
        hook.write_text('#!/bin/sh\nexit 1\n')
        hook.chmod(0o755)
        self.assertIn('failed at documents', self.cli(*PUBLISH, '--gate', command, code=1))
        hook.unlink()
        self.cli(*PUBLISH, '--gate', command)
        self.assertEqual((self.root/'runs').read_text().splitlines(), ['ran'])

    def test_documents_commit_with_unexpected_code_needs_fresh_pass(self):
        command = 'git rev-parse HEAD >> "$HOME/runs"'
        start = self.git(self.tree, 'rev-parse', 'HEAD')
        self.cli('gate', 'x-1', '--gate', command)
        hook = self.repo/'.git/hooks/pre-commit'
        hook.parent.mkdir(exist_ok=True)
        hook.write_text('#!/bin/sh\necho unexpected >> code\ngit add code\n')
        hook.chmod(0o755)
        self.cli(*PUBLISH, '--gate', command)
        tip = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        self.assertEqual((self.root/'runs').read_text().splitlines(), [start, tip])

    def test_publish_runs_on_missing_changed_head_or_changed_commands(self):
        command = 'echo ran >> "$HOME/runs"'
        self.cli(*PUBLISH, '--gate', command)
        self.git(self.tree, 'commit', '-qm', 'changed', '--allow-empty')
        self.cli(*PUBLISH, '--gate', command)
        self.cli(*PUBLISH, '--gate', 'true', '--gate', command)
        self.cli(*PUBLISH, '--gate', command, '--gate', 'true')
        self.assertEqual((self.root/'runs').read_text().splitlines(), ['ran'] * 4)

    @contextmanager
    def hold_main_checkout(self, seconds):
        with subprocess.Popen([sys.executable, '-c',
                               'import fcntl, os, sys, time; fd = os.open(".git/objects", os.O_RDONLY); '
                               'fcntl.flock(fd, fcntl.LOCK_EX); print("locked", flush=True); '
                               'time.sleep(float(sys.argv[1]))', str(seconds)],
                              cwd=self.repo, stdout=subprocess.PIPE, text=True) as holder:
            try:
                self.assertEqual(holder.stdout.readline().strip(), 'locked')
                yield
            finally:
                if holder.poll() is None:
                    holder.terminate()

    def test_gate_waits_past_five_seconds_for_the_main_checkout(self):
        with self.hold_main_checkout(7):
            output = self.cli('gate', 'x-1', '--gate', 'touch "$HOME/ran"', timeout=20)
        self.assertEqual(output.count('waiting for main checkout lock'), 1)
        self.assertTrue((self.root/'ran').is_file())

    def test_publish_waits_past_five_seconds_for_the_main_checkout(self):
        with self.hold_main_checkout(7):
            output = self.cli(*PUBLISH, '--gate', 'true', timeout=20)
        self.assertEqual(output.count('waiting for main checkout lock'), 1)
        self.assertIn(URL, output)

    def test_gate_refuses_when_its_main_checkout_wait_expires(self):
        self.env['DISPATCH_GIT_LOCK_TIMEOUT'] = '0.2'
        with self.hold_main_checkout(15):
            output = self.cli('gate', 'x-1', '--gate', 'touch "$HOME/ran"', code=2, timeout=10)
        self.assertEqual(output.count('waiting for main checkout lock'), 1)
        self.assertIn('main checkout lock busy after 0.2s; retry', output)
        self.assertFalse((self.root/'ran').exists())

    def test_gate_records_only_timing_lines_from_successful_output(self):
        command = ("printf '%s\\n' 'gate: setup 2s' noise 'not gate: build 12s'; "
                   "printf '%s\\n' 'gate: build 12s' warning 'gate: total 30s (including slot wait)' >&2")
        self.cli('gate', 'x-1', '--gate', 'echo quiet', '--gate', command)
        receipt = json.loads((self.docs/'gates.json').read_text())
        self.assertEqual([(g['command'], g.get('timing', [])) for g in receipt['gates']], [
            ('echo quiet', []),
            (command, ['gate: setup 2s', 'gate: build 12s', 'gate: total 30s (including slot wait)']),
        ])

    def test_gate_uses_local_tracking_ref_when_origin_is_unreachable(self):
        base = self.work_branch()
        tip = self.git(self.tree, 'rev-parse', 'HEAD')
        self.git(self.repo, 'remote', 'set-url', 'origin', str(self.root/'missing.git'))
        self.cli('gate', 'x-1', '--gate', 'true')
        receipt = json.loads((self.docs/'gates.json').read_text())
        self.assertEqual((receipt['base'], receipt['tip']), (base, tip))
        self.assertEqual(receipt['base_source'], 'local_tracking_ref')

    def test_failed_build_gate_retries_at_publish(self):
        command = 'echo ran >> "$HOME/runs"; test -f "$HOME/ready"'
        self.cli('gate', 'x-1', '--gate', command, code=1)
        self.assertFalse((self.docs/'gates.json').exists())
        (self.root/'ready').touch()
        self.cli(*PUBLISH, '--gate', command)
        self.assertEqual((self.root/'runs').read_text().splitlines(), ['ran'] * 2)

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

    def side_commit(self, name, path, text, parent='main'):
        """A commit on origin, not yet on any branch, that a gate can make origin's tip."""
        clone = self.root/f'side-{name}'
        self.git(self.root, 'clone', '-q', self.remote, clone)
        self.git(clone, 'checkout', '-q', parent)
        (clone/path).write_text(text)
        self.git(clone, 'add', path)
        self.git(clone, '-c', 'user.name=other', '-c', 'user.email=o@example.org', 'commit', '-qm', name)
        self.git(clone, 'push', '-q', 'origin', f'HEAD:refs/side/{name}')
        return self.git(clone, 'rev-parse', 'HEAD')

    def moving_gate(self, ref, *tips, record_head=False):
        """Record each run and move origin's ref to the next tip on each of the first runs."""
        (self.root/'moves').write_text(''.join(f'{tip}\n' for tip in tips))
        log = 'git rev-parse HEAD' if record_head else 'echo ran'
        return (f'{log} >> "$HOME/runs"; tip=$(head -n1 "$HOME/moves"); sed -i.bak 1d "$HOME/moves"; '
                f'[ -z "$tip" ] || git -C "$HOME/origin.git" update-ref refs/heads/{ref} "$tip"')

    def test_publish_merges_a_base_moved_during_gates_and_reruns_them_once(self):
        moved = self.side_commit('moved', 'other', 'from main')
        out = self.cli(*PUBLISH, '--gate', self.moving_gate('main', moved), '--gate', 'true')
        self.assertIn(URL, out)
        self.assertIn(f'base moved to {moved}; merging it and rerunning the gates', out)
        self.assertNotIn('sync and recapture', out)
        self.assertEqual((self.root/'runs').read_text().splitlines(), ['ran'] * 2)
        pushed = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        self.assertEqual(self.git(self.remote, 'show', 'feat/x-1-demo:other'), 'from main')
        self.assertEqual(self.git(self.remote, 'show', '-s', '--format=%P', pushed).split()[1], moved)
        self.assertEqual(self.git(self.remote, 'log', '--merges', '--format=%s', 'feat/x-1-demo').splitlines(),
                         ['chore(x-1): merge main into feat/x-1-demo'])  # Main had not moved before publish.
        record = json.loads((self.docs/'gates.json').read_text())
        self.assertEqual((record['tip'], record['base']), (pushed, moved))
        self.assertEqual([g['command'] for g in record['gates']][1:], ['true'])
        self.assertNotIn('tested', record)
        self.assertEqual(self.calls.read_text().count('gh pr create'), 1)

    def test_publish_reruns_a_reused_gate_pass_when_the_base_moves(self):
        command = 'echo ran >> "$HOME/runs"'
        self.work_branch()
        self.cli('gate', 'x-1', '--gate', command)
        moved = self.side_commit('moved', 'other', 'from work', parent='origin/work')
        # The pass is reused through publish's first merge, after which work moves.
        hook = self.repo/'.git/hooks/post-merge'
        hook.write_text(f'#!/bin/sh\nunset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE\n{self.moving_gate("work", moved).split("; ", 1)[1]}\n')
        hook.chmod(0o755)
        out = self.cli(*PUBLISH, '--gate', command)
        self.assertIn(URL, out)
        self.assertIn(f'base moved to {moved}', out)
        self.assertEqual((self.root/'runs').read_text().splitlines(), ['ran'] * 2)
        record = json.loads((self.docs/'gates.json').read_text())
        self.assertEqual((record['tip'], record['base']), (self.git(self.remote, 'rev-parse', 'feat/x-1-demo'), moved))

    def test_publish_reruns_a_reused_pass_when_a_clean_merge_changes_the_tree(self):
        command = 'echo ran >> "$HOME/runs"; test ! -f broken'
        self.work_branch()
        self.cli('gate', 'x-1', '--gate', command)
        broken = self.side_commit('broken', 'broken', 'x', parent='origin/work')
        self.git(self.remote, 'update-ref', 'refs/heads/work', broken)
        out = self.cli(*PUBLISH, '--gate', command, code=1)
        self.assertIn('completed', out)
        self.assertEqual((self.root/'runs').read_text().splitlines(), ['ran'] * 2)
        self.assertEqual(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'), '')
        self.assertFalse((self.docs/'gates.json').exists())

    def test_publish_rerun_after_a_changed_merge_records_no_tested(self):
        command = 'echo ran >> "$HOME/runs"'
        self.work_branch()
        self.cli('gate', 'x-1', '--gate', command)
        extra = self.side_commit('extra', 'extra', 'x', parent='origin/work')
        self.git(self.remote, 'update-ref', 'refs/heads/work', extra)
        self.cli(*PUBLISH, '--gate', command)
        self.assertEqual((self.root/'runs').read_text().splitlines(), ['ran'] * 2)
        record = json.loads((self.docs/'gates.json').read_text())
        self.assertEqual(record['tip'], self.git(self.remote, 'rev-parse', 'feat/x-1-demo'))
        self.assertNotIn('tested', record)

    def test_publish_stops_when_the_moved_base_conflicts(self):
        (self.tree/'code').write_text('branch')
        self.git(self.tree, 'commit', '-qam', 'branch change')
        moved = self.side_commit('moved', 'code', 'main change')
        out = self.cli(*PUBLISH, '--gate', self.moving_gate('main', moved), code=1)
        self.assertIn('failed at merge_moved_base main: base moved; sync and recapture', out)
        self.assertEqual((self.root/'runs').read_text().splitlines(), ['ran'])
        self.assertIn('CONFLICT', out)
        self.assertIn('could not merge the new base; base moves absorbed: 0', out)
        self.assertIn('Rerun: ', out)
        self.assertEqual(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'), '')
        self.assertFalse((self.root/'body').exists())
        self.assertFalse(Path(self.git(self.tree, 'rev-parse', '--git-path', 'MERGE_HEAD')).exists())
        self.assertEqual(self.git(self.tree, 'status', '--porcelain'), '')
        # The pass at the head publish stopped on stays for the coordinator's rerun after sync.
        record = json.loads((self.docs/'gates.json').read_text())
        self.assertEqual(record['tip'], self.git(self.tree, 'rev-parse', 'HEAD'))

    def test_publish_opens_a_pull_after_two_base_moves(self):
        first = self.side_commit('first', 'one', '1')
        second = self.side_commit('second', 'two', '2', parent=first)
        command = self.moving_gate('main', first, second, record_head=True)
        out = self.cli(*PUBLISH, '--gate', command, '--gate', 'true')
        self.assertIn(URL, out)
        self.assertEqual(self.calls.read_text().count('gh pr create'), 1)
        pushed = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        self.assertEqual(self.git(self.remote, 'rev-parse', f'{pushed}^2'), second)
        self.assertEqual(self.git(self.remote, 'rev-parse', f'{pushed}^1^2'), first)
        self.assertEqual((self.root/'runs').read_text().splitlines(),
                         [self.git(self.remote, 'rev-parse', f'{pushed}{suffix}') for suffix in ('^1^1', '^1', '')])
        record = json.loads((self.docs/'gates.json').read_text())
        self.assertEqual((record['tip'], record['base']), (pushed, second))
        self.assertNotIn('tested', record)
        self.assertEqual([(g['command'], g['exit']) for g in record['gates']], [(command, 0), ('true', 0)])

    def test_publish_stops_at_the_configured_base_move_limit(self):
        first = self.side_commit('first', 'one', '1')
        second = self.side_commit('second', 'two', '2', parent=first)
        command = self.moving_gate('main', first, second, record_head=True)
        args = ('publish', 'x-1', '--title', "Demo's pull request", '--max-base-moves', '1',
                '--gate', command, '--gate', 'true')
        out = self.cli(*args, code=1)
        self.assertIn('base-move limit reached (1); base moves absorbed: 1', out)
        rerun, = [line.removeprefix('Rerun: ') for line in out.splitlines() if line.startswith('Rerun: ')]
        self.assertEqual(shlex.split(rerun), [sys.executable, str(SCRIPT), *args])
        head = self.git(self.tree, 'rev-parse', 'HEAD')
        self.assertEqual(self.git(self.tree, 'rev-parse', 'HEAD^2'), first)
        self.assertEqual((self.root/'runs').read_text().splitlines(),
                         [self.git(self.tree, 'rev-parse', 'HEAD^1'), head])
        record = json.loads((self.docs/'gates.json').read_text())
        self.assertEqual((record['tip'], record['base']), (head, first))
        self.assertEqual(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'), '')
        self.assertNotIn('gh pr create', self.calls.read_text())

    def test_design_publish_still_stops_on_a_moved_base(self):
        base = self.git(self.repo, 'rev-parse', 'HEAD')
        _, _, body, _, _ = self.design_body(base)
        self.body.write_text(body)
        self.report.write_text('final report')
        moved = self.side_commit('moved', 'other', 'from main')
        out = self.cli(*PUBLISH, '--gate', self.moving_gate('main', moved), code=1)
        self.assertIn('failed at push feat/x-1-demo: base moved; sync and recapture', out)
        self.assertIn('captured evidence needs the current base; base moves absorbed: 0', out)
        self.assertIn('Rerun: ', out)
        self.assertEqual((self.root/'runs').read_text().splitlines(), ['ran'])
        self.assertEqual(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'), '')

    def test_gate_failure(self):
        out = self.cli(*PUBLISH, '--gate', 'true', '--gate', 'false', code=1)
        self.assertIn('completed', out)
        self.assertNotIn('feat/x-1-demo', self.git(self.remote, 'branch'))
        self.assertFalse((self.docs/'gates.json').exists())
        self.publish()

    def slot_wrapper(self, wait, check):
        wrapper = self.root/'slot-wrapper.py'
        wrapper.write_text('''import os
from pathlib import Path
import subprocess
import sys
import time

fd = os.environ.pop('HOUSE_GATE_ADMISSION_FD', None)
if fd is not None:
    fd = int(fd)
    os.write(fd, b'waiting\\nprogress gate: position 2\\n')
if sys.argv[1] == 'hold':
    while not (Path.home()/'slot-release').exists():
        time.sleep(.02)
else:
    time.sleep(float(sys.argv[1]))
if fd is not None:
    os.write(fd, b'acquired\\n')
    os.close(fd)
raise SystemExit(subprocess.call(('sh', '-ec', sys.argv[2])))
''')
        return shlex.join((sys.executable, str(wrapper), str(wait), check))

    def test_gate_wait_does_not_spend_execution_timeout(self):
        out = self.cli('gate', 'x-1', '--gate-timeout', '0.8', '--gate',
                       self.slot_wrapper(1.2, 'true'), timeout=10)
        self.assertIn('gates feat/x-1-demo: ok', out)

    def test_gate_times_out_during_check_after_acquisition(self):
        check = shlex.join((sys.executable, '-c', '''import sys, time
print('check stdout\\n' * 12000, flush=True)
print('check stderr\\n' * 12000, file=sys.stderr, flush=True)
time.sleep(60)
'''))
        out = self.cli('gate', 'x-1', '--gate-timeout', '0.8', '--admission-timeout', '1.2', '--gate',
                       self.slot_wrapper(.4, check), code=1, timeout=10)
        self.assertIn('timed out after 0.8 seconds', out)
        self.assertFalse((self.docs/'gates.json').exists())
        log = (self.docs/'gate-fail-1.log').read_text()
        self.assertEqual(log.count('check stdout\n'), 12000)
        self.assertEqual(log.count('check stderr\n'), 12000)

    def test_gate_admission_timeout_reports_no_slot(self):
        out = self.cli('gate', 'x-1', '--gate-timeout', '3', '--admission-timeout', '0.8', '--gate',
                       self.slot_wrapper(1.4, 'true'), code=1, timeout=10)
        self.assertIn('gate never got a slot within 0.8s', out)
        self.assertIn('admission timeout', (self.docs/'gate-fail-1.log').read_text())
        self.assertFalse((self.docs/'gates.json').exists())

    def test_gate_queue_progress_is_live(self):
        command = self.slot_wrapper('hold', 'echo check-stdout; echo check-stderr >&2')
        console = self.root/'console'
        with console.open('wb') as sink, subprocess.Popen(
                [sys.executable, '-S', SCRIPT, 'gate', 'x-1', '--gate', command],
                cwd=self.repo, env=self.env, stdout=sink, stderr=sink) as caller:
            try:
                deadline = time.monotonic() + 5
                while 'gate: position 2' not in console.read_text():
                    self.assertIsNone(caller.poll(), console.read_text())
                    self.assertLess(time.monotonic(), deadline, 'queue position not printed while waiting')
                    time.sleep(.01)
                self.assertIsNone(caller.poll())
                (self.root/'slot-release').touch()
                self.assertEqual(caller.wait(timeout=10), 0, console.read_text())
            finally:
                if caller.poll() is None:
                    caller.terminate()
                    caller.wait(timeout=10)
        self.assertNotIn('check-stdout', console.read_text())
        self.assertNotIn('check-stderr', console.read_text())

    def test_gate_closed_admission_pipe_keeps_launch_timeout(self):
        command = 'exec ' + shlex.join((sys.executable, '-c', '''import os, sys, time
os.close(int(os.environ['HOUSE_GATE_ADMISSION_FD']))
print('waiting', file=sys.stderr, flush=True)
time.sleep(60)
'''))
        out = self.cli('gate', 'x-1', '--gate-timeout', '0.8', '--gate', command, code=1, timeout=10)
        self.assertIn('timed out after 0.8 seconds', out)

    def test_gate_timeout_kills_process_group(self):
        command = 'sleep 60 & echo $! > "$HOME/child.pid"; echo before; wait'
        started = time.monotonic()
        out = self.cli('gate', 'x-1', '--gate-timeout', '0.5', '--gate', command, code=1)
        elapsed = time.monotonic() - started
        self.assertLess(elapsed, 4)
        self.assertFalse((self.docs/'gates.json').exists())
        pid = int((self.root/'child.pid').read_text().strip())
        with self.assertRaises(ProcessLookupError):
            os.kill(pid, 0)
        path = self.docs/'gate-fail-1.log'
        self.assertIn(str(path), out)
        self.assertIn('timed out', out.lower())
        log = path.read_text()
        self.assertIn('timeout', log.lower())
        self.assertIn('0.5', log)
        self.assertIn('before', log)
        self.assertIn(command, log)

    def test_legacy_gate_supervisor_argv_preserves_publish_lock(self):
        command = 'test -z "${HOUSE_GATE_ADMISSION_FD+x}"; echo checked'
        env = dict(self.env, HOUSE_GATE_ADMISSION_FD='stale')
        with (self.root/'publish.lock').open('a+b') as lock:
            args = (sys.executable, '-I', '-S', SCRIPT, '_supervise_gate', str(os.getpid()),
                    command, str(lock.fileno()))
            with subprocess.Popen(args, cwd=self.repo, env=env, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE, pass_fds=(lock.fileno(),)) as supervisor:
                stdout, stderr = supervisor.communicate(timeout=10)
            self.assertEqual(os.pread(lock.fileno(), 64, 0), f'{supervisor.pid}\n'.encode('ascii'))
        self.assertEqual(supervisor.returncode, 0, stderr)
        self.assertEqual(stdout, b'checked\n')

    @unittest.skipUnless(sys.platform == 'linux', 'Linux child subreaper')
    def test_gate_reaps_adopted_zombies_while_running(self):
        command = shlex.join((sys.executable, '-c', '''
import os, time
from pathlib import Path

spawner = os.fork()
if spawner == 0:
    children = []
    for _ in range(250):
        child = os.fork()
        if child == 0:
            os._exit(0)
        children.append(child)
    Path('orphan-pids').write_text(' '.join(map(str, children)))
    os._exit(0)
os.waitpid(spawner, 0)
Path('orphans-ready').touch()
while not Path('finish-gate').exists():
    time.sleep(.01)
raise SystemExit(37)
'''))
        with subprocess.Popen([sys.executable, '-S', SCRIPT, '_supervise_gate', str(os.getpid()), command],
                              cwd=self.root) as supervisor:
            try:
                deadline = time.monotonic() + 10
                while not (self.root/'orphans-ready').exists():
                    self.assertIsNone(supervisor.poll(), 'supervisor exited before the fork burst')
                    self.assertLess(time.monotonic(), deadline, 'fork burst did not finish')
                    time.sleep(.01)
                children = list(map(int, (self.root/'orphan-pids').read_text().split()))
                self.assertEqual(len(children), 250)
                deadline = time.monotonic() + 2
                while True:
                    zombies = 0
                    for pid in children:
                        try:
                            state, parent, *_ = Path(f'/proc/{pid}/stat').read_text().rsplit(')', 1)[1].split()
                        except (FileNotFoundError, ProcessLookupError):
                            continue
                        zombies += state == 'Z' and int(parent) == supervisor.pid
                    if zombies <= 5 or time.monotonic() >= deadline:
                        break
                    time.sleep(.025)
                print(f'Adopted zombies during gate: {zombies} of {len(children)}', flush=True)
                self.assertIsNone(supervisor.poll())
                self.assertLessEqual(zombies, 5)
            finally:
                (self.root/'finish-gate').touch()
                self.assertEqual(supervisor.wait(timeout=10), 37)
        self.assertFalse([pid for pid in children if Path(f'/proc/{pid}').exists()])

    @staticmethod
    def process_running(pid):
        try:
            state = Path(f'/proc/{pid}/stat').read_text().rsplit(')', 1)[1].split()[0]
        except (FileNotFoundError, ProcessLookupError):
            return False
        return state != 'Z'

    @contextmanager
    def running_gate(self, *, queued=False):
        # The child ignores TERM and closes its output. Waiting only for the gate
        # shell or its output pipes would miss it.
        waiting = ('os.write(int(os.environ["HOUSE_GATE_ADMISSION_FD"]), b"waiting\\n"); ' if queued else '')
        child_code = ('import os, signal, time; from pathlib import Path; '
                      'signal.signal(signal.SIGTERM, signal.SIG_IGN); ' + waiting +
                      '(Path.home()/"pids").write_text(f"{os.getppid()} {os.getpid()}"); time.sleep(60)')
        command = (f'{shlex.quote(sys.executable)} -c {shlex.quote(child_code)} '
                   '</dev/null >/dev/null 2>&1 & wait')
        caller = subprocess.Popen([sys.executable, '-S', SCRIPT, 'gate', 'x-1', '--gate', command],
                                  cwd=self.repo, env=self.env, start_new_session=True,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        pids = self.root/'pids'
        try:
            deadline = time.monotonic() + 10
            while not (pids.exists() and pids.read_text().strip()):
                self.assertIsNone(caller.poll(), 'caller exited before starting the gate')
                self.assertLess(time.monotonic(), deadline, 'gate did not start')
                time.sleep(.01)
            gate, child = map(int, pids.read_text().split())
            self.assertEqual(os.getpgid(child), gate)
            yield caller, gate, child
        finally:
            if caller.poll() is None:
                caller.kill()
            caller.wait(timeout=10)
            if pids.exists() and pids.read_text().strip():
                gate, child = map(int, pids.read_text().split())
                if self.process_running(gate) or self.process_running(child):
                    try:
                        os.killpg(gate, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                self.wait_for_gate_exit(gate, child)
                pids.unlink()

    def wait_for_gate_exit(self, gate, child):
        deadline = time.monotonic() + 8
        while self.process_running(gate) or self.process_running(child):
            self.assertLess(time.monotonic(), deadline, f'cancelled gate survived (PIDs {gate}, {child})')
            time.sleep(.02)

    @unittest.skipUnless(sys.platform == 'linux', 'Linux process lifetime')
    def test_gate_forwards_caller_sigterm_to_stubborn_child(self):
        with self.running_gate() as (caller, gate, child):
            caller.send_signal(signal.SIGTERM)
            self.assertNotEqual(caller.wait(timeout=10), 0)
            self.wait_for_gate_exit(gate, child)
        self.assertFalse((self.docs/'gates.json').exists())
        self.cli('gate', 'x-1', '--gate', 'true')

    @unittest.skipUnless(sys.platform == 'linux', 'Linux process lifetime')
    def test_gate_sigterm_while_queued_reaps_children(self):
        with self.running_gate(queued=True) as (caller, gate, child):
            caller.terminate()
            self.assertEqual(caller.wait(timeout=10), 143)
            self.wait_for_gate_exit(gate, child)
        self.assertFalse((self.docs/'gates.json').exists())
        self.cli('gate', 'x-1', '--gate', 'true')

    @unittest.skipUnless(sys.platform == 'linux', 'Linux parent-death signal')
    def test_gate_reports_the_previous_supervisor_after_caller_sigkill(self):
        with self.running_gate(queued=True) as (caller, gate, child):
            status = Path(f'/proc/{gate}/stat').read_text().rsplit(')', 1)[1].split()
            supervisor = int(status[1])
            caller.kill()
            self.assertEqual(caller.wait(timeout=10), -signal.SIGKILL)
            self.wait_for_gate_exit(gate, child)
            deadline = time.monotonic() + 5
            while self.process_running(supervisor):
                self.assertLess(time.monotonic(), deadline, 'gate supervisor did not exit')
                time.sleep(.02)
        out = self.cli('gate', 'x-1', '--gate', 'true', code=2)
        self.assertIn(f'interrupted gate supervisor PID {supervisor}', out)
        self.assertFalse((self.docs/'gates.json').exists())
        self.cli('gate', 'x-1', '--gate', 'true')

    @unittest.skipUnless(sys.platform == 'linux', 'Linux process lifetime')
    def test_caller_group_cancel_kills_gate(self):
        for signum in (signal.SIGTERM, signal.SIGKILL):
            with self.subTest(signal=signum), self.running_gate() as (caller, gate, child):
                os.killpg(caller.pid, signum)
                self.assertNotEqual(caller.wait(timeout=10), 0)
                self.wait_for_gate_exit(gate, child)
                self.assertFalse((self.docs/'gates.json').exists())

    @unittest.skipUnless(sys.platform == 'linux', 'Linux process lifetime')
    def test_gate_forwards_caller_sigint(self):
        with self.running_gate() as (caller, gate, child):
            caller.send_signal(signal.SIGINT)
            self.assertEqual(caller.wait(timeout=10), 130)
            self.wait_for_gate_exit(gate, child)
        self.assertFalse((self.docs/'gates.json').exists())

    @unittest.skipUnless(sys.platform == 'linux', 'Linux process lifetime')
    def test_publish_refuses_while_gate_supervisor_holds_lock(self):
        with self.running_gate() as (caller, gate, child):
            status = Path(f'/proc/{gate}/stat').read_text().rsplit(')', 1)[1].split()
            supervisor = int(status[1])
            # Hold the supervisor in cleanup so this tests the inherited lock,
            # rather than the retired caller's lock or the stale marker.
            os.kill(supervisor, signal.SIGSTOP)
            try:
                caller.kill()
                self.assertEqual(caller.wait(timeout=10), -signal.SIGKILL)
                out = self.cli(*PUBLISH, '--gate', 'true', code=2)
                self.assertIn(f'publish already running for x-1 (gate supervisor PID {supervisor})', out)
            finally:
                os.kill(supervisor, signal.SIGCONT)
            self.wait_for_gate_exit(gate, child)
        self.assertFalse((self.docs/'gates.json').exists())

    def test_publish_gate_timeout(self):
        out = self.cli(*PUBLISH, '--gate-timeout', '0.5', '--gate', 'sleep 60', code=1)
        self.assertIn('timed out', out.lower())
        self.assertNotIn('feat/x-1-demo', self.git(self.remote, 'branch'))
        self.assertFalse((self.docs/'gates.json').exists())

    def test_gate_timeout_rejects_non_positive(self):
        for flag in ('--gate-timeout', '--admission-timeout'):
            for bad in ('0', '-5', 'nan', 'inf', 'abc'):
                self.assertIn(f'{flag} must be a positive', self.cli('gate', 'x-1', flag, bad, '--gate', 'true', code=2))
                self.assertIn(f'{flag} must be a positive', self.cli(*PUBLISH, flag, bad, '--gate', 'true', code=2))

    def test_gate_timeout_sigkills_stubborn_group(self):
        command = 'trap "" TERM; sleep 60 & echo $! > "$HOME/stubborn.pid"; wait'
        started = time.monotonic()
        out = self.cli('gate', 'x-1', '--gate-timeout', '0.5', '--gate', command, code=1)
        elapsed = time.monotonic() - started
        self.assertLess(elapsed, 6)
        self.assertIn('timed out', out.lower())
        pid = int((self.root/'stubborn.pid').read_text().strip())
        with self.assertRaises(ProcessLookupError):
            os.kill(pid, 0)

    @unittest.skipUnless(sys.platform == 'linux', 'Linux child subreaper')
    def test_gate_cancel_kills_detached_descendants(self):
        detached = shlex.join((sys.executable, '-c', '''
import os, time
from pathlib import Path

os.setsid()
child = os.fork()
if child == 0:
    os.setsid()
    Path('detached-child').write_text(str(os.getpid()))
else:
    Path('detached-parent').write_text(str(os.getpid()))
time.sleep(15)
'''))
        for term in ('exit 23', ''):
            with self.subTest(term=term):
                command = f'trap {shlex.quote(term)} TERM; {detached} </dev/null >/dev/null 2>&1 & wait'
                pids = []
                paths = [self.root/name for name in ('detached-parent', 'detached-child')]
                with subprocess.Popen([sys.executable, '-S', SCRIPT, '_supervise_gate', str(os.getpid()), command],
                                      cwd=self.root) as supervisor:
                    try:
                        deadline = time.monotonic() + 10
                        for path in paths:
                            while not (path.exists() and path.read_text().strip()):
                                self.assertIsNone(supervisor.poll(), 'supervisor exited before the detached child started')
                                self.assertLess(time.monotonic(), deadline, 'detached child did not start')
                                time.sleep(.01)
                            pid = int(path.read_text())
                            self.assertEqual(os.getsid(pid), pid)
                            pids.append(pid)
                        supervisor.terminate()
                        self.assertEqual(supervisor.wait(timeout=8), 23 if term else 137)
                        self.assertEqual([pid for pid in pids if Path(f'/proc/{pid}').exists()], [],
                                         'detached descendants must be killed and reaped')
                    finally:
                        if supervisor.poll() is None:
                            supervisor.terminate()
                            supervisor.wait(timeout=8)
                        for pid in pids:
                            if self.process_running(pid):
                                try:
                                    os.kill(pid, signal.SIGKILL)
                                except ProcessLookupError:
                                    pass
                        for path in paths:
                            path.unlink(missing_ok=True)

    def approval_build(self):
        self.use_real_documents()
        brief = Path(self.prepare())
        brief.write_text(NONVISUAL)
        self.launch('start', 'x-1')
        self.pr = dict(url=PULL, state='OPEN', headRefOid=HEAD, headRefName='feat/x-1-demo', baseRefName='main')
        self.env.update(PRS=json.dumps([self.pr]), URL=PULL, ANSWERS='[]', RECORD=RECORD)
        self.gated(self.git(self.repo, 'rev-parse', 'HEAD'), 'main')
        # Keep ls-remote on the local bare repo, but advertise a GitHub origin.
        git = self.root / 'git'
        git.write_text('''#!/bin/sh
if [ "$*" = 'remote get-url --all origin' ]; then
    echo "${ORIGIN-git@github.com:demo/alpha.git}"
elif [ "$*" = 'remote get-url --push --all origin' ]; then
    echo "${PUSH_ORIGIN-${ORIGIN-git@github.com:demo/alpha.git}}"
else
    exec /usr/bin/git "$@"
fi
''')
        git.chmod(0o755)
        self.calls.write_text('')

    def gated(self, base, branch):
        self.view = dict(self.pr, baseRefOid=base, baseRefName=branch, statusCheckRollup=[])
        self.env['VIEW'] = json.dumps(self.view)
        self.receipt = self.docs/'gates.json'
        self.receipt.write_text(json.dumps(dict(base=base, tip=HEAD, gates=[
            dict(command='true', exit=0, time='2026-12-15T12:00:00+00:00')])))

    def advance_base(self, conflict=False, *, review=False):
        (self.tree/'code').write_text('feature')
        self.git(self.tree, 'commit', '-qam', 'feature')
        if review:
            self.launch('review-start', 'x-1')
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
        pr = dict(url=PULL, state='OPEN', headRefOid=self.tip, headRefName='feat/x-1-demo', baseRefName='main',
                  baseRefOid=stale, isCrossRepository=False, statusCheckRollup=[])
        self.env.update(PRS=json.dumps([pr]), VIEW=json.dumps(pr), URL=PULL, RECORD=RECORD.replace(HEAD, self.tip),
                        CHECKOUT=json.dumps(dict(checkout=str(self.repo), reason='tracked')))

    def tip_merge_view(self, state, checks=()):
        self.env['VIEW'] = json.dumps(dict(json.loads(self.env['VIEW']), mergeStateStatus=state,
                                           statusCheckRollup=list(checks)))

    def commit_msg_hook(self, body):
        hook = self.repo/'.git/hooks/commit-msg'
        hook.parent.mkdir(exist_ok=True)
        hook.write_text('#!/bin/sh\n' + body)
        hook.chmod(0o755)

    def require_conventional_subject(self):
        self.commit_msg_hook('''if ! head -n 1 "$1" | grep -Eq '^[a-z]+\\([^)]+\\): '; then
    echo 'expected a conventional commit subject' >&2
    exit 1
fi
''')

    def test_tip_merge_pushes_one_merge_after_gating_its_head(self):
        self.advance_base()
        self.require_conventional_subject()
        self.tip_merge_view('DIRTY')  # GitHub's conflict snapshot can lag the fetched base.
        receipt = json.loads(self.receipt.read_text())
        receipt['gates'].append(dict(command='test -f other && git rev-parse HEAD > "$HOME/tested-tip"',
                                     exit=0, time='2026-12-17T10:00:00Z'))
        self.receipt.write_text(json.dumps(receipt))
        self.cli('tip-merge', '--pull', PULL)
        head = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        self.assertEqual(head, self.git(self.tree, 'rev-parse', 'HEAD'))
        self.assertEqual(f'{self.tip} {self.base}', self.git(self.repo, 'show', '-s', '--format=%P', head))
        self.assertEqual('chore(x-1): merge main into feat/x-1-demo', self.git(self.repo, 'show', '-s', '--format=%s', head))
        self.assertEqual('other', self.git(self.repo, 'diff', '--name-only', self.tip, head))
        self.assertEqual(head, (self.root/'tested-tip').read_text().strip())
        self.assertEqual(head, json.loads(self.receipt.read_text())['tip'])
        self.assertEqual(self.worktrees, self.git(self.repo, 'worktree', 'list', '--porcelain')
                         .replace(f'HEAD {head}', f'HEAD {self.tip}'))

    def test_tip_merge_refuses_a_different_push_target(self):
        self.advance_base()
        self.tip_merge_view('DIRTY')
        self.env['PUSH_ORIGIN'] = 'git@github.com:parent/alpha.git'
        self.assertIn('origin push target differs from fetch', self.cli('tip-merge', '--pull', PULL, code=1))
        self.assertEqual(self.git(self.remote, 'rev-parse', 'feat/x-1-demo'), self.tip)

    def test_tip_merged_head_can_publish_without_another_review(self):
        self.prepare_tip_merge_round(conflict=False)
        self.tip_merge_view('DIRTY')
        self.require_conventional_subject()
        self.cli('tip-merge', 'x-1')
        merged = self.git(self.tree, 'rev-parse', 'HEAD')
        pr = dict(json.loads(self.env['VIEW']), headRefOid=merged, baseRefOid=self.base, mergeStateStatus='CLEAN')
        self.env.update(PRS=json.dumps([pr]), VIEW=json.dumps(pr))
        self.assertIn(PULL, self.cli(*PUBLISH, '--gate', 'test "$(cat code)" = feature',
                                     '--gate', 'pwd > "$HOME/gated"'))
        self.assertEqual(merged, self.git(self.remote, 'rev-parse', 'feat/x-1-demo'))

    def test_tip_merge_refuses_only_behind(self):
        self.advance_base()
        self.tip_merge_view('BEHIND')
        receipt = self.receipt.read_bytes()
        self.assertIn('only behind; nothing to do', self.cli('tip-merge', 'x-1', code=2))
        self.assertEqual(receipt, self.receipt.read_bytes())
        self.assertEqual(self.tip, self.git(self.remote, 'rev-parse', 'feat/x-1-demo'))
        self.assertEqual(self.tip, self.git(self.tree, 'rev-parse', 'HEAD'))

    def test_tip_merge_refuses_an_unknown_merge_state(self):
        self.advance_base()
        self.tip_merge_view('UNKNOWN')
        self.assertIn('GitHub merge state: UNKNOWN', self.cli('tip-merge', 'x-1', code=2))
        self.assertEqual(self.tip, self.git(self.remote, 'rev-parse', 'feat/x-1-demo'))

    def test_tip_merge_refuses_if_base_moves_while_gating(self):
        self.advance_base()
        self.tip_merge_view('DIRTY')
        self.git(self.repo, 'commit', '-qm', 'next base', '--allow-empty')
        next_base = self.git(self.repo, 'rev-parse', 'HEAD')
        # Add the object to the bare remote without moving main until the gate.
        self.git(self.repo, 'push', '-q', 'origin', f'{next_base}:refs/heads/next-base')
        receipt = json.loads(self.receipt.read_text())
        receipt['gates'].append(dict(command=f'git --git-dir="$HOME/origin.git" update-ref refs/heads/main {next_base}',
                                     exit=0, time='2026-12-17T10:00:00Z'))
        self.receipt.write_text(json.dumps(receipt))
        self.assertIn('base moved; rerun tip-merge', self.cli('tip-merge', 'x-1', code=1))
        self.assertEqual(next_base, self.git(self.remote, 'rev-parse', 'main'))
        self.assertEqual(self.tip, self.git(self.remote, 'rev-parse', 'feat/x-1-demo'))
        self.assertEqual(self.tip, self.git(self.tree, 'rev-parse', 'HEAD'))
        self.assertEqual(receipt, json.loads(self.receipt.read_text()))

    def prepare_tip_merge_round(self, *, conflict):
        self.use_real_documents()
        brief = Path(self.prepare())
        brief.write_text(re.sub(r'<<FILL: (.*?)>>', 'Verified fixture.', brief.read_text())
                         .replace('## Design\nVerified fixture.', NONVISUAL.rstrip()))
        self.launch('start', 'x-1')
        self.report.write_text('tested before the base moved')
        self.advance_base(conflict=conflict, review=True)
        self.terms.write_text('[]')  # The original build has ended; round must restart it.
        self.env.update(SLOT='1', SLOT_JOB='fix_round', SLOT_REPLY='{"state":"granted"}')

    def assert_tip_merge_sent_round_without_pushing(self, out):
        self.assertIn('Sent a fix round to x-1', out)
        self.assertIn('slot ask x-1 fix_round --json', (self.root/'slot-calls').read_text().splitlines())
        self.assertTrue(json.loads(self.terms.read_text()))
        self.assertEqual(self.tip, self.git(self.remote, 'rev-parse', 'feat/x-1-demo'))
        self.assertEqual(self.tip, self.git(self.tree, 'rev-parse', 'HEAD'))
        self.assertEqual('', self.git(self.tree, 'status', '--short'))
        self.assertEqual(self.worktrees, self.git(self.repo, 'worktree', 'list', '--porcelain'))
        self.assertIn('- Report: ~/demo/builds/x-1/report-r2.md\n', (self.docs/'loop.md').read_text())
        return (self.docs/'brief-r2.md').read_text()

    def test_tip_merge_conflict_aborts_and_sends_git_output(self):
        self.prepare_tip_merge_round(conflict=True)
        self.tip_merge_view('DIRTY')
        out = self.cli('tip-merge', 'x-1', code=1)
        self.assertIn('CONFLICT (content): Merge conflict in code', self.assert_tip_merge_sent_round_without_pushing(out))

    def test_tip_merge_hook_refusal_does_not_send_a_fix_round(self):
        self.prepare_tip_merge_round(conflict=False)
        self.tip_merge_view('DIRTY')
        self.commit_msg_hook('echo "commit-msg rejected the merge" >&2\nexit 1\n')
        before = self.receipt.read_bytes()
        slot_calls = self.root/'slot-calls'
        before_calls = slot_calls.read_bytes()
        out = self.cli('tip-merge', 'x-1', code=1)
        self.assertIn('merge commit refused by a hook', out)
        self.assertIn('commit-msg rejected the merge', out)
        self.assertEqual(before_calls, slot_calls.read_bytes())
        self.assertFalse((self.docs/'brief-r2.md').exists())
        self.assertEqual(before, self.receipt.read_bytes())
        self.assertEqual(self.tip, self.git(self.tree, 'rev-parse', 'HEAD'))
        self.assertEqual(self.tip, self.git(self.remote, 'rev-parse', 'feat/x-1-demo'))
        self.assertEqual(self.worktrees, self.git(self.repo, 'worktree', 'list', '--porcelain'))

    def test_tip_merge_failing_gate_aborts_and_sends_the_log(self):
        self.prepare_tip_merge_round(conflict=False)
        self.tip_merge_view('BEHIND', [dict(status='COMPLETED', conclusion='FAILURE')])
        receipt = json.loads(self.receipt.read_text())
        receipt['gates'].append(dict(command='touch dirt; echo broken >&2; exit 7', exit=0,
                                     time='2026-12-17T10:00:00Z'))
        self.receipt.write_text(json.dumps(receipt))
        out = self.cli('tip-merge', 'x-1', code=1)
        log = self.docs/'gate-fail-1.log'
        self.assertIn(str(log), self.assert_tip_merge_sent_round_without_pushing(out))
        self.assertIn('stderr:\nbroken', log.read_text())
        self.assertEqual(self.tip, json.loads(self.receipt.read_text())['tip'])

    def test_tip_merge_does_not_restart_a_round_when_the_slot_is_waiting(self):
        self.prepare_tip_merge_round(conflict=True)
        self.tip_merge_view('DIRTY')
        self.env['SLOT_REPLY'] = '{"state":"waiting"}'
        loop = self.docs/'loop.md'
        before = loop.read_bytes()
        out = self.cli('tip-merge', 'x-1', code=1)
        self.assertIn('waiting for a slot; nothing sent', out)
        self.assertNotIn('Sent a fix round', out)
        self.assertEqual(before, loop.read_bytes())
        self.assertEqual([], json.loads(self.terms.read_text()))
        self.assertFalse((self.docs/'brief-r2.md').exists())
        self.assertEqual(self.tip, self.git(self.remote, 'rev-parse', 'feat/x-1-demo'))

    def test_regate_preserves_approval(self):
        self.advance_base()
        (self.root/'gated').unlink()
        self.assertIn(f'--match-head-commit {self.tip}', self.cli('approved', 'x-1'))
        self.assertFalse((self.root/'gated').exists())
        self.cli('regate', 'x-1')  # Explicit retry after an external merge failure.
        record = json.loads(self.receipt.read_text())
        self.assertEqual(record['base'], self.base)
        self.assertEqual(record['tip'], self.tip)
        self.assertEqual(self.git(self.repo, 'show', record['tree'] + ':other'), 'base')
        self.assertEqual(self.git(self.repo, 'show', record['tree'] + ':code'), 'feature')
        self.assertEqual(len(record['gates']), 2)
        self.assertFalse(Path((self.root/'gated').read_text().strip()).exists())
        self.assertEqual(self.worktrees, self.git(self.repo, 'worktree', 'list', '--porcelain'))
        self.assertEqual(self.tip, self.git(self.remote, 'rev-parse', 'feat/x-1-demo'))
        self.assertIn(f'--match-head-commit {self.tip}', self.cli('approved', 'x-1'))

    def test_regate_uses_a_conventional_merge_subject(self):
        self.advance_base()
        self.require_conventional_subject()
        self.cli('regate', 'x-1', '--gate', 'git show -s --format=%s HEAD > "$HOME/trial-subject"')
        self.assertEqual('chore(x-1): merge main into feat/x-1-demo', (self.root/'trial-subject').read_text().strip())

    def test_regate_legacy(self):
        self.advance_base()
        self.receipt.unlink()
        self.assertIn('--gate', self.cli('regate', 'x-1', code=2))
        self.cli('regate', 'x-1', '--gate', 'test -f other')
        self.assertEqual(json.loads(self.receipt.read_text())['gates'][0]['command'], 'test -f other')
        self.assertIn(f'--match-head-commit {self.tip}', self.cli('approved', 'x-1'))

    def test_legacy_reused_receipt_requires_explicit_regate(self):
        self.advance_base()
        tested = self.git(self.tree, 'rev-parse', 'HEAD^')  # Before the publish documents commit.
        legacy = dict(json.loads(self.receipt.read_text()), tested=tested)
        self.receipt.write_text(json.dumps(legacy))
        for command in ('approved', 'regate'):
            with self.subTest(command=command):
                out = self.cli(command, 'x-1', code=2)
                self.assertIn('missing documents', out)
                self.assertIn('closeout.py regate x-1 --gate', out)
                self.assertNotIn('--match-head-commit', out)
        self.assertEqual(json.loads(self.receipt.read_text()), legacy)

        self.cli('regate', 'x-1', '--gate', 'test -f other')
        record = json.loads(self.receipt.read_text())
        self.assertEqual(record['tip'], self.tip)
        self.assertNotIn('tested', record)
        self.assertEqual([gate['command'] for gate in record['gates']], ['test -f other'])
        self.assertIn(f'--match-head-commit {self.tip}', self.cli('approved', 'x-1'))

    def test_regate_failed_checkout(self):
        self.advance_base()
        hook = self.repo/'.git/hooks/post-checkout'
        hook.parent.mkdir(exist_ok=True)
        hook.write_text('#!/bin/sh\nexit 1\n')
        hook.chmod(0o755)
        self.cli('regate', 'x-1', code=1)
        self.assertEqual(self.worktrees, self.git(self.repo, 'worktree', 'list', '--porcelain'))

    def test_regate_conflict(self):
        self.advance_base(conflict=True)
        out = self.cli('regate', 'x-1', code=1)
        self.assertEqual(self.worktrees, self.git(self.repo, 'worktree', 'list', '--porcelain'))
        self.assertIn('publish again', out)

    def test_regate_failure(self):
        self.advance_base()
        out = self.cli('regate', 'x-1', '--gate', 'touch dirt; echo failed >&2; exit 7', code=1)
        self.assertEqual(self.worktrees, self.git(self.repo, 'worktree', 'list', '--porcelain'))
        self.assertIn('stderr:\nfailed', (self.docs/'gate-fail-1.log').read_text())
        self.assertIn('publish again', out)
        self.assertFalse(self.receipt.exists())

    def test_regate_changed_head(self):
        self.advance_base()
        self.git(self.tree, 'commit', '-qm', 'changed', '--allow-empty')
        self.git(self.tree, 'push', '-q', 'origin', 'feat/x-1-demo')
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
        self.assertIn('gh pr merge', self.cli('approved', 'x-1'))
        self.receipt.write_text(json.dumps(dict(base=self.view['baseRefOid'], tip='b'*40, gates=[
            dict(command='true', exit=0, time='2026-12-15T12:00:00+00:00')])))
        self.assertIn('publish again', self.cli('approved', 'x-1', code=2))
        self.receipt.unlink()
        for target in (('x-1',), ('--pull', PULL)):
            with self.subTest(target=target):
                error = self.cli('approved', *target, code=2)
                self.assertIn('closeout.py regate x-1 --gate', error)
                self.assertNotIn('gh pr merge', error)

    def test_approved_accepts_only_the_recorded_document_paths(self):
        self.advance_base()
        tested = self.git(self.tree, 'rev-parse', 'HEAD^')  # Before the publish documents commit.
        record = json.loads(self.receipt.read_text())
        carried = dict(record, tested=tested, documents=['builds/x-1/pr.md', 'builds/x-1/report.md'])
        self.receipt.write_text(json.dumps(carried))
        self.assertIn(f'--match-head-commit {self.tip}', self.cli('approved', 'x-1'))
        tree = self.git(self.tree, 'rev-parse', f'{tested}^{{tree}}')
        self.receipt.write_text(json.dumps(dict(carried, tested=tree)))
        self.assertIn('publish again', self.cli('approved', 'x-1', code=2))

        self.git(self.tree, 'switch', '-qc', 'other-tested-tree', tested)
        extra = Path('builds/x-1/not-a-document.py')
        (self.tree/extra).parent.mkdir(parents=True, exist_ok=True)
        (self.tree/extra).write_text('pass\n')
        self.git(self.tree, 'add', extra)
        self.git(self.tree, 'commit', '-qm', 'change a file beside the documents')
        tested = self.git(self.tree, 'rev-parse', 'HEAD')
        self.git(self.tree, 'switch', '-q', 'feat/x-1-demo')
        self.receipt.write_text(json.dumps(dict(carried, tested=tested)))
        self.assertIn('publish again', self.cli('approved', 'x-1', code=2))
        self.assertIn('publish again', self.cli('regate', 'x-1', '--gate', 'true', code=2))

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
            f"gh pr merge {n} --merge --repo demo/alpha --match-head-commit {pr['headRefOid']}"
            for n, pr in [(2, two), (1, one), (3, own)]])
        self.assertNotIn('gh pr merge', self.calls.read_text())
        self.assertEqual(self.git(self.repo, 'worktree', 'list', '--porcelain'), before)

    def test_queue_gates_with_a_conventional_trial_merge_subject(self):
        _, _, own = self.queue_builds()
        receipt = self.docs.parent/'x-3'/'gates.json'
        record = json.loads(receipt.read_text())
        record['gates'][0]['command'] = 'git show -s --format=%s HEAD > "$HOME/trial-subject"'
        receipt.write_text(json.dumps(record))
        self.require_conventional_subject()
        output = self.cli('queue', '--gate')
        self.assertIn(f"x-3 {own['url']} {own['headRefOid']} ready to merge", output)
        short = self.git(self.repo, 'rev-parse', '--short', own['headRefOid'])
        self.assertEqual(f'chore(x-3): trial merge {short} into main',
                         (self.root/'trial-subject').read_text().strip())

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
                         f'approved {PULL}\ngh pr merge 7 --merge --repo demo/alpha --match-head-commit {HEAD}\n')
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

    def test_only_the_owners_approve_allows_a_merge(self):
        self.approval_build()
        for reason in ('records_only', 'approval_carried', 'type_personal', 'type_prototyping'):
            verdict = dict(json.loads(RECORD), reason=reason, approved_at=None)
            if reason == 'approval_carried':
                verdict.update(approved_head='b' * 40, approved_at='2026-12-17T10:00:00Z')
            for target in (('x-1',), ('--pull', PULL)):
                with self.subTest(reason=reason, target=target):
                    self.env['RECORD'] = json.dumps(verdict)
                    error = self.cli('approved', *target, code=2)
                    self.assertIn("press Approve on docket's Pull requests tab", error)
                    self.assertIn(f"docket's {reason} rule does not allow a merge here", error)
                    self.assertNotIn('gh pr merge', error)

    def test_hand_over_refuses_a_pull_the_owner_did_not_approve(self):
        one, _, _ = self.queue_builds()
        self.env.update(RECORDS_ONLY=one['url'], HC_TERMINAL_ID='t3')
        self.assertIn('press Approve', self.cli('hand-over', 'x-1', code=2))
        self.assertNotIn('docket note', self.calls.read_text())

    def test_queue_continues_past_a_pull_the_owner_did_not_approve(self):
        one, _, own = self.queue_builds()
        self.env['HC_TERMINAL_ID'] = 't3'
        self.cli('hand-over', 'x-1')
        self.env.update(RECORDS_ONLY=own['url'], HC_TERMINAL_ID='t5')
        skip = (f"skip {own['url']}: owner must press Approve on docket's Pull requests tab for the current head")
        self.assertEqual(self.cli('queue').splitlines(), [skip, f"x-1 {one['url']} {one['headRefOid']}"])
        self.assertNotIn('gh pr merge', self.calls.read_text())

    def test_approved_waits_when_docket_requires_owner_approval(self):
        self.approval_build()
        self.env['RECORD'] = json.dumps(dict(json.loads(RECORD), reason='missing', approved=False, approved_at=None))
        error = self.cli('approved', 'x-1', code=2)
        self.assertIn("press Approve on docket's Pull requests tab for the current head", error)
        self.assertNotIn('gh pr merge', error)

    def test_approved_names_blockers_from_a_nonzero_verdict(self):
        self.approval_build()
        self.env['RECORD'] = json.dumps(dict(json.loads(RECORD), approved=False, reason='blocked',
                                            approved_at=None, blockers=['sk-12', 'docket-p9m.10']))
        for exit_code in ('1', '0'):
            with self.subTest(exit=exit_code):
                self.env['EXIT'] = exit_code
                out = self.cli('approved', 'x-1', code=2)
                self.assertIn(f'{PULL}: blocked by sk-12, docket-p9m.10', out)
                self.assertNotIn('gh pr merge', out)
                self.assertNotIn('press Approve', out)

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
        self.env.update(CHECKOUT=json.dumps(dict(checkout=str(self.repo), reason='tracked')))
        self.assertIn(f'--match-head-commit {HEAD}', self.cli('approved', 'x-1'))
        self.assertIn(f'docket pull show {PULL} --json', self.calls.read_text())

    def test_approved_checkout(self):
        self.approval_build()
        for config in ('repos = []', "watch = ['~/demo']"):
            self.config.write_text(config)
            self.assertIn('configured', self.cli('approved', 'x-1', code=2))
        self.config.write_text("repos = ['~/demo']\nwatch = ['~/demo']")
        for origin in ('https://github.com/demo/other', 'git@github.com:demo/alpha.git\nother'):
            self.env['ORIGIN'] = origin
            self.assertIn('origin', self.cli('approved', 'x-1', code=2))
        self.assertNotIn('pull show', self.calls.read_text())
        self.env['ORIGIN'] = 'ssh://git@github.com/Demo/Alpha.git'
        self.assertIn(f'--match-head-commit {HEAD}', self.cli('approved', 'x-1'))

    def test_approved_refuses_redirected_gh_default(self):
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
        for reason in ('owner_approved',):
            with self.subTest(reason=reason):
                self.env['RECORD'] = json.dumps(dict(json.loads(RECORD), reason=reason, approved_at=None))
                self.assertEqual(self.cli('approved', '--pull', PULL),
                                 f'approved {PULL}\ngh pr merge 7 --merge --repo demo/alpha --match-head-commit {HEAD}\n')
        self.assertFalse((self.docs/'loop.md').exists())
        self.env['RECORD'] = RECORD + ' garbage'
        self.assertIn('press Approve', self.cli('approved', '--pull', PULL, code=2))
        for url in (PULL+'/', PULL+'?x', PULL[:-1]+'07', PULL.replace('https:', 'http:')):
            self.assertIn('invalid pull', self.cli('approved', '--pull', url, code=2))
        self.assertIn('gh pr view 7 --repo demo/alpha', self.calls.read_text())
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
        out = self.cli(*RETIRE, code=1)
        self.assertIn('remove_issue_chats x-1: ok removed t3', out)
        self.assertIn(f'keeping {self.tree}: live Herdr terminal t4', out)
        self.assertTrue(self.tree.exists())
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
        kept = [dict(address='t5', state='live', cwd=str(self.repo), labels=labels),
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
                     dict(address='t4', state='live', cwd=str(self.repo), listed_labels=listed, labels=dict(scratch='1')),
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

    def assert_retired_without_changes(self, out, build_name='build'):
        self.assertIn('retired a build with no changes', out)
        self.assertNotIn('gh pr', self.calls.read_text())
        self.assertNotIn('verify_merged', out)
        self.assertIn('sync_main main: ok', out)
        self.assertIn(f'build_previews {build_name}: ok', out)
        self.assertIn('try_it_previews try-it-x-1: ok', out)
        self.assertEqual(self.terms.read_text(), '[]')
        self.assertFalse(self.tree.exists())
        self.assertNotIn('feat/x-1-demo', self.git(self.repo, 'branch'))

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

    def research_report(self):
        self.env.update(NO_PR='1', RESEARCH='1', SAVE_NOTES='1', ANSWERS=json.dumps([
            dict(id='x-q-results', ticket='x-1', status='open', kind='review', created='2026-12-19T10:00:00Z',
                 evidence=['notes/research/results.md']),
        ]))
        (self.root/'notes').write_text('Research sources and findings\n')

    def test_retire_on_open_review_preserves_ticket_and_its_review(self):
        self.build_without_pr()
        self.research_report()
        out = self.cli('retire', 'x-1', '--review')
        self.assertIn('unchanged, waiting on research review (x-q-results)', out)
        self.assert_retired_without_changes(out)
        self.assertEqual(self.status.read_text(), 'in_progress')
        self.assertEqual((self.root/'notes').read_text(), 'Research sources and findings\n')
        self.assertIn('docket question ls --json', self.calls.read_text())
        self.assertNotRegex(self.calls.read_text(), r'(?m)^docket (close|update|release|hold|note|question new|step create)\b')

    def test_close_research_still_defers_to_docket(self):
        self.build_without_pr()
        self.research_report()
        out = self.cli(*RETIRE, code=1)
        self.assertIn('nothing saved. x-1 is research; it closes when the owner accepts its results', out)
        self.assertTrue(self.tree.exists())
        self.assertIn('feat/x-1-demo', self.git(self.repo, 'branch'))
        self.assertEqual(json.loads(self.terms.read_text()), self.terminals)
        self.assertEqual(self.status.read_text(), 'in_progress')

    def test_retire_review_requires_an_open_review_or_accept_of_this_ticket(self):
        self.build_without_pr()
        self.research_report()
        for ticket, kind, status in [('x-1', 'review', 'answered'), ('x-1', 'confirm', 'open'),
                                     ('x-2', 'review', 'open')]:
            with self.subTest(ticket=ticket, kind=kind, status=status):
                self.env['ANSWERS'] = json.dumps([dict(id='x-q-results', ticket=ticket, kind=kind, status=status,
                                                       created='2026-12-19T10:00:00Z')])
                out = self.cli('retire', 'x-1', '--review', code=2)
                self.assertIn('x-1 needs exactly one open review question or a verified Accept for --review', out)
                self.assertNotIn('sync_main main: ok', out)
                self.assertTrue(self.tree.exists())
                self.assertIn('feat/x-1-demo', self.git(self.repo, 'branch'))
                self.assertEqual(json.loads(self.terms.read_text()), self.terminals)

    def test_retire_review_rejects_an_old_accept_after_a_later_send_back(self):
        self.build_without_pr()
        self.research_report()
        current, = json.loads(self.env['ANSWERS'])
        old = dict(current, status='answered', answer={'review': {'decision': 'accept', 'comments': []}})
        sent_back = dict(current, id='x-q-revision', created='2026-12-19T11:00:00Z', status='answered',
                         answer={'review': {'decision': 'send_back', 'comments': [
                             {'note': 'notes/research/results.md', 'section': '', 'text': 'Add a source.'}]}})
        self.env['ANSWERS'] = json.dumps([sent_back, old])
        self.status.write_text('closed')
        result = subprocess.run([sys.executable, '-S', SCRIPT, 'retire', 'x-1', '--review'],
                                cwd=self.repo, env=self.env, text=True, capture_output=True)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn('needs exactly one open review question or a verified Accept', result.stderr)
        self.assertTrue(self.tree.exists())
        self.assertIn('feat/x-1-demo', self.git(self.repo, 'branch'))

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
        self.assertNotIn('feat/x-1-demo', self.git(self.repo, 'branch'))
        self.assertEqual(self.terms.read_text(), '[]')
        self.assertEqual(self.status.read_text(), 'closed')
        self.assertEqual(self.git(self.repo, 'rev-parse', 'HEAD'), self.git(self.remote, 'rev-parse', 'main'))
        self.cli(*RETIRE)
        self.assertEqual(self.calls.read_text().count('docket close'), 1)

    def test_retire_and_sweep_distinguish_runtime_from_other_untracked_files(self):
        self.build_without_pr()
        runtime = self.tree / '.pi' / 'log'
        runtime.parent.mkdir()
        runtime.write_text('local data')
        self.terms.write_text('[]')
        preview = subprocess.check_output([sys.executable, SCRIPT.with_name('worktree_sweep.py'), self.repo],
                                          env=self.env, cwd=self.repo, text=True)
        self.assertIn(f"kept {self.tree}: named by an open loop record\n  '.pi/': 1", preview)
        self.terms.write_text(json.dumps(self.terminals))
        local = self.tree / 'notes'
        local.write_text('untracked notes')
        self.assertIn('?? notes', self.cli(*RETIRE, code=2))
        self.assertEqual(local.read_text(), 'untracked notes')
        self.assertEqual(runtime.read_text(), 'local data')
        self.assertIn('feat/x-1-demo', self.git(self.repo, 'branch'))

    def test_retire_only_removes_its_target(self):
        self.build_without_pr()
        unrelated = self.root / 'another-build'
        self.git(self.repo, 'worktree', 'add', '-qb', 'another-build', unrelated)
        self.cli(*RETIRE)
        self.assertFalse(self.tree.exists())
        self.assertTrue(unrelated.is_dir())

    def test_retire_removes_earlier_attempts_only(self):
        self.build_without_pr()
        with (self.docs/'loop.md').open('a') as loop:
            loop.write(
                '- Restart: 2026-12-18T18:00:00Z previous terminal t1, reason startup failed\n'
                '- Restart terminal: t2\n'
                '- Restart: 2026-12-18T18:01:00Z previous terminal t2, reason startup failed\n'
                '- Restart terminal: t3\n'
            )
        other_tree = str(self.root / 'other-build')
        unrelated = [
            dict(address='u1', name='build', state='finished', cwd=other_tree, labels={'ticket': 'x-1'}),
            dict(address='u2', name='build', state='finished', cwd=str(self.tree), labels={'ticket': 'x-2'}),
            dict(address='u3', name='other', state='finished', cwd=str(self.tree), labels={'ticket': 'x-1'}),
            dict(address='u4', name='build', state='live', cwd=str(self.tree), labels={'ticket': 'x-1'}),
        ]
        self.terminals = [
            dict(address='t1', name='build', state='finished', cwd=str(self.tree), labels={'ticket': 'x-1'}),
            dict(address='t1c', parent='t1', state='finished'),
            dict(address='t2', name='build', state='finished', cwd=str(self.tree), labels={'ticket': 'x-1'}),
            dict(address='t3', name='build', state='live', cwd=str(self.tree), labels={'ticket': 'x-1'}),
            *unrelated,
        ]
        self.terms.write_text(json.dumps(self.terminals))
        out = self.cli(*RETIRE, code=1)
        self.assertIn('remove_terminals t3: ok removed t1c t1 t2 t3', out.splitlines())
        self.assertIn(f'keeping {self.tree}: live Herdr terminal u4', out)
        self.assertTrue(self.tree.exists())
        self.assertIn('feat/x-1-demo', self.git(self.repo, 'branch'))
        remaining = [row['address'] for row in json.loads(self.terms.read_text())]
        self.assertEqual(remaining, ['u1', 'u2', 'u3', 'u4'])
        calls = self.calls.read_text().splitlines()
        self.assertEqual([line for line in calls if line.startswith('hc kill ')], ['hc kill t3'])

    def test_retry(self):
        self.env['FAIL_PREVIEW'] = '1'
        self.assertIn('remaining', self.cli(*RETIRE, code=1))
        self.assertEqual(self.status.read_text(), 'closed')
        self.assertNotIn('hc kill', [line[:7] for line in self.calls.read_text().splitlines()])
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
        self.env['PR_HEAD'] = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        self.base = self.root/'base'
        self.git(self.repo, 'worktree', 'add', '-q', '--detach', self.base, 'main')
        self.git(self.base, 'merge', '-q', '--no-ff', '-m', 'merge PR', 'feat/x-1-demo')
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
        self.assertNotIn('feat/x-1-demo', self.git(self.repo, 'branch'))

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
        self.assertIn('feat/x-1-demo tip not merged into main', out)
        self.assertNotIn('accepted local merge', out)
        self.assertEqual(self.git(self.tree, 'rev-parse', 'HEAD'), tip)
        self.assertEqual(self.status.read_text(), 'in_progress')
        self.assertNotIn('hc kill', [line[:7] for line in self.calls.read_text().splitlines()])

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
        self.assertNotIn('hc kill', [line[:7] for line in self.calls.read_text().splitlines()])
        self.assertTrue(self.tree.exists())

    def test_merge_conflict_stays_in_tree(self):
        for repo, value in [(self.repo, 'default'), (self.tree, 'build')]:
            (repo/'code').write_text(value)
            self.git(repo, 'commit', '-qam', value)
        self.git(self.repo, 'push', '-q', 'origin', 'main')
        command = 'echo ran >> "$HOME/runs"'
        self.cli('gate', 'x-1', '--gate', command)
        self.assertIn('failed at merge', self.cli(*PUBLISH, '--gate', command, code=1))
        self.assertFalse((self.docs/'gates.json').exists())
        self.assertIn('UU code', self.git(self.tree, 'status', '--porcelain'))
        self.assertNotIn('feat/x-1-demo', self.git(self.remote, 'branch'))
        (self.tree/'code').write_text('resolved')
        self.git(self.tree, 'commit', '-qam', 'resolved')
        self.cli(*PUBLISH, '--gate', command)
        self.assertEqual((self.root/'runs').read_text().splitlines(), ['ran'] * 2)

    def test_sync_failure_keeps_ticket_and_terminal(self):
        (self.tree/'code').write_text('remote')
        self.git(self.tree, 'commit', '-qam', 'remote')
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        (self.repo/'code').write_text('local')
        self.assertIn('failed at sync_main', self.cli(*RETIRE, code=1))
        self.assertEqual(self.status.read_text(), 'in_progress')
        self.assertNotIn('hc kill', [line[:7] for line in self.calls.read_text().splitlines()])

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
        self.assertEqual(self.git(self.remote, 'diff', '--name-only', 'main', 'chore/x-1-records').splitlines(),
                         ['builds/x-1/loop.md', 'builds/x-1/pr.md', 'builds/x-1/report.md',
                          'questions/q', 'steps/s.json', 'tickets/x-1.md'])
        body = (self.root/'body').read_text()
        for text in ('## Summary', '## Evidence', '## Merge Danger', 'x-1', 'builds: 3', 'steps: 1'):
            self.assertIn(text, body)
        self.assertTrue(body.rstrip().endswith(FOOTER))
        self.assertEqual(self.git(self.repo, 'worktree', 'list').count('\n'), 1)

    def publish_under_git_lock(self, hold, *, code=0):
        gate = self.root/'ready-for-holder'
        gate.write_text(f'#!{sys.executable}\n' + '''
from pathlib import Path
import time
Path.home().joinpath('gate-ready').touch()
deadline = time.monotonic() + 10
while not Path.home().joinpath('lock-ready').exists():
    if time.monotonic() >= deadline:
        raise SystemExit('holder did not acquire the checkout lock')
    time.sleep(0.01)
''')
        gate.chmod(0o700)
        holder_script = '''
import sys, time
from pathlib import Path
sys.path.insert(0, sys.argv[1])
hold = float(sys.argv[2])
sys.argv = ['launch.py', 'round', 'x-2']
import ask

deadline = time.monotonic() + 10
while not Path.home().joinpath('gate-ready').exists():
    if time.monotonic() >= deadline:
        raise SystemExit('publish did not reach the gate')
    time.sleep(0.01)
with ask.git_lock():
    Path.home().joinpath('lock-ready').touch()
    time.sleep(hold)
'''
        with subprocess.Popen([sys.executable, '-c', holder_script, str(SCRIPT.parent), str(hold)],
                              cwd=self.repo, env=self.env) as holder:
            try:
                out = self.cli(*PUBLISH, '--gate', '"$HOME/ready-for-holder"', code=code, timeout=20)
            finally:
                if holder.poll() is None:
                    holder.terminate()
        return out, holder.pid

    def test_publish_push_waits_for_main_checkout_lock(self):
        out, pid = self.publish_under_git_lock(2)
        self.assertIn(URL, out)
        self.assertEqual([line for line in out.splitlines() if 'waiting for main checkout lock' in line],
                         [f'waiting for main checkout lock (held by launch.py round, pid {pid})'])
        self.assertEqual(self.git(self.remote, 'rev-parse', 'feat/x-1-demo'), self.git(self.tree, 'rev-parse', 'HEAD'))

    def test_publish_push_timeout_names_main_checkout_lock_holder(self):
        self.env['DISPATCH_GIT_LOCK_TIMEOUT'] = '0.2'
        out, pid = self.publish_under_git_lock(10, code=1)
        self.assertIn('gates feat/x-1-demo: ok', out)
        self.assertIn(f'failed at push feat/x-1-demo: main checkout lock busy after 0.2s '
                      f'(held by launch.py round, pid {pid}); retry', out)
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'))

    def test_publish_uses_the_pull_request_as_the_ask_for_a_blocked_ticket(self):
        self.env['BLOCKERS'] = json.dumps({'x-1': {
            'blocked_by': ['y-1'],
            'foreign_blockers': {'y-1': {'id': 'y-1', 'status': 'open', 'error': None}},
        }})
        self.env['HOLD_ERROR'] = 'hold requires a ready approved ticket'
        out = self.publish()
        calls = self.calls.read_text()
        self.assertIn('gh pr create', calls)
        self.assertNotIn('docket hold x-1 ', calls)
        self.assertEqual(out.splitlines().count('x-1: The pull request is the ask; the ticket waits on y-1.'), 1)

    def test_publish_places_the_review_hold_when_all_blockers_are_closed(self):
        self.env['BLOCKERS'] = json.dumps({'x-1': {
            'blocked_by': ['x-3', 'y-3'],
            'foreign_blockers': {'y-3': {'id': 'y-3', 'status': 'closed', 'error': None}},
        }})
        self.publish()
        self.assertEqual(json.loads((self.root/'holds').read_text()), {
            'x-1': {'reason': 'Review the pull request', 'waits_on': URL},
        })

    def test_publish_uses_the_pull_request_as_the_ask_for_a_local_blocker(self):
        self.env['BLOCKERS'] = json.dumps({'x-1': {'blocked_by': ['x-2']}})
        self.env['HOLD_ERROR'] = 'hold requires a ready approved ticket'
        out = self.publish()
        self.assertIn('x-1: The pull request is the ask; the ticket waits on x-2.', out)
        self.assertNotIn('docket hold x-1 ', self.calls.read_text())

    def test_publish_fails_when_an_unblocked_tickets_review_hold_is_refused(self):
        self.env['HOLD_ERROR'] = 'expected an open ticket in a configured repo'
        out = self.publish(code=1)
        self.assertIn('gh pr create', self.calls.read_text())
        self.assertIn('failed at pull_request', out)
        self.assertIn(self.env['HOLD_ERROR'], out)

    def test_publish_waits_for_brief_ask_lock_at_pull_request(self):
        self.env['HOLD_ASK_LOCK'] = '3'
        out = self.publish()
        self.assertIn('waiting for owner ask lock', out)
        self.assertIn(URL, out)
        self.assertIn('gh pr create', self.calls.read_text())

    def test_publish_rerun_after_pull_request_lock_timeout_skips_unchanged_gates(self):
        import fcntl
        command = 'echo ran >> "$HOME/runs"'
        self.env.update(HOLD_ASK_LOCK='0.6', DISPATCH_ASK_LOCK_TIMEOUT='0.2')
        out = self.cli(*PUBLISH, '--gate', command, code=1)
        self.assertIn('failed at pull_request', out)
        self.assertIn('waiting for owner ask lock', out)
        self.assertIn('owner ask lock busy after 0.2s; retry', out)
        tip = self.git(self.tree, 'rev-parse', 'HEAD')
        self.assertEqual(self.git(self.remote, 'rev-parse', 'feat/x-1-demo'), tip)
        self.assertEqual((self.root/'runs').read_text().splitlines(), ['ran'])
        del self.env['HOLD_ASK_LOCK']
        del self.env['DISPATCH_ASK_LOCK_TIMEOUT']
        with (self.repo/'.git/dispatch-ask.lock').open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
        out = self.cli(*PUBLISH, '--gate', command)
        self.assertIn(URL, out)
        self.assertEqual(self.git(self.remote, 'rev-parse', 'feat/x-1-demo'), tip)
        self.assertEqual((self.root/'runs').read_text().splitlines(), ['ran'])
        self.cli(*PUBLISH, '--gate', command, '--gate', 'true')
        self.assertEqual((self.root/'runs').read_text().splitlines(), ['ran'] * 2)
        self.git(self.tree, 'commit', '-qm', 'next', '--allow-empty')
        self.cli(*PUBLISH, '--gate', command, '--gate', 'true')
        self.assertEqual((self.root/'runs').read_text().splitlines(), ['ran'] * 3)

    def commit_setting(self, name, text):
        path = self.repo/name
        path.parent.mkdir(exist_ok=True)
        path.write_text(text)
        self.git(self.repo, 'add', name)
        self.git(self.repo, 'commit', '-qm', 'setting')
        self.git(self.repo, 'push', '-q', 'origin', 'main')

    def picture(self, name='builds/x-1/evidence/badge/after.png', data=b'\x89PNG\r\n\x1a\nnew'):
        path = self.repo/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return name

    def test_local_records_stay_in_the_ticket_checkout(self):
        self.commit_setting('.agents/closeout.toml', 'local_records = true\n')
        self.assertIn(URL, self.cli(*PUBLISH, '--gate', 'test ! -e builds'))
        self.assertEqual(self.git(self.remote, 'ls-tree', '-r', '--name-only', 'feat/x-1-demo', '--', 'builds'), '')
        self.assertEqual((self.root/'body').read_text(), self.body.read_text())
        self.assertIn('records are local', self.cli('records', '--ticket', 'x-1', '--title', 'Records', code=2))
        self.assertIn('records are local', self.cli('records', '--list'))

    def test_invalid_records_setting_stops_before_gates(self):
        for text in ('local_records = "yes"\n', 'surprise = true\n', 'target = "x"\n'):
            with self.subTest(text=text):
                self.commit_setting('.agents/closeout.toml', text)
                self.assertIn('.agents/closeout.toml', self.cli(*PUBLISH, '--gate', 'touch "$HOME/ran"', code=2))
        self.assertFalse((self.root/'ran').exists())

    def test_local_pictures_are_named_in_the_body_and_never_uploaded(self):
        self.commit_setting('docket.toml', 'local_design_pictures = true\n')
        name = self.picture()
        self.body.write_text(self.body.read_text().replace('Tests\n', f'Tests\n![after]({name})\n'))
        self.publish()
        self.assertIn(f'![after]({name})', (self.root/'body').read_text())
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'pr-assets'))
        self.assertNotIn('.png', self.git(self.remote, 'ls-tree', '-r', '--name-only', 'feat/x-1-demo'))

    def test_local_pictures_refuse_what_would_leave_the_checkout(self):
        self.commit_setting('docket.toml', 'local_design_pictures = true\n')
        body = self.body.read_text()
        for source, reason in (('https://example.org/a.png', 'keeps pictures local'),
                               ('../a.png', 'refused local picture path'),
                               ('builds/x-1/evidence/none.png', 'missing or unsafe local picture')):
            with self.subTest(source=source):
                self.body.write_text(body.replace('Tests\n', f'Tests\n![after]({source})\n'))
                self.assertIn(reason, self.cli(*PUBLISH, '--gate', 'true', code=2))
        self.body.write_text(body)
        manifest = self.docs/'evidence/manifest.json'
        manifest.parent.mkdir(exist_ok=True)
        manifest.write_text('[]')
        self.assertIn('remove evidence/manifest.json', self.cli(*PUBLISH, '--gate', 'true', code=2))
        manifest.unlink()
        shot = self.tree/'builds/x-1/shot.png'
        shot.parent.mkdir(parents=True)
        shot.write_bytes(b'\x89PNG\r\n\x1a\n')
        self.git(self.tree, 'add', '-f', 'builds')
        self.git(self.tree, 'commit', '-qm', 'picture')
        self.assertIn('without these committed pictures: builds/x-1/shot.png', self.cli(*PUBLISH, '--gate', 'true', code=2))
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'))

    def test_records_leave_local_pictures_behind(self):
        self.commit_setting('docket.toml', 'local_design_pictures = true\n')
        name = self.picture()
        listed = self.cli('records', '--list')
        self.assertNotIn(name, listed)
        self.assertIn('builds/x-1/report.md', listed)

    def test_publish_refuses_a_different_push_target(self):
        self.env['PUSH_ORIGIN'] = 'git@github.com:parent/alpha.git'
        self.assertIn('origin push target differs from fetch', self.cli(*PUBLISH, '--gate', 'true', code=2))
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'))

    def test_publish_passes_a_hook_that_refuses_agent_attribution(self):
        hook = self.repo/'.git/hooks/commit-msg'
        hook.write_text('#!/bin/sh\n! grep -qi "^co-authored-by:" "$1"\n')
        hook.chmod(0o755)
        self.assertIn(URL, self.publish())

    def test_publish_refuses_a_force_push_or_picture_branch(self):
        loop = self.docs/'loop.md'
        text = loop.read_text()
        for branch, refusal in (('+feat/x-1-demo', 'invalid branch'), ('pr-assets', 'pr-assets must be a separate')):
            with self.subTest(branch=branch):
                loop.write_text(text.replace('feat/x-1-demo', branch))
                self.assertIn(refusal, self.cli(*PUBLISH, '--gate', 'true', code=2))
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo', 'pr-assets'))

    def test_push_pictures_refuses_a_different_push_target(self):
        sys.path.insert(0, str(SCRIPT.parent))
        self.addCleanup(sys.path.remove, str(SCRIPT.parent))
        import closeout
        with mock.patch.object(closeout, 'origin_repo', side_effect=lambda tree, push=False: 'fork/a' if push else 'demo/a'), \
                mock.patch.object(closeout, 'submit') as submit:
            with self.assertRaisesRegex(ValueError, 'origin push target differs from fetch'):
                closeout.push_pictures(argparse.Namespace(command='design-images'), 'a' * 40, {})
        submit.assert_not_called()

    def test_work_branch_publish_refuses_a_branch_docket_cannot_match(self):
        self.work_branch()
        self.git(self.tree, 'branch', '-m', 'feat/other')
        loop = self.docs/'loop.md'
        loop.write_text(loop.read_text().replace('feat/x-1-demo', 'feat/other'))
        self.assertIn('does not match <kind>/<ticket-id>-<slug>', self.cli(*PUBLISH, '--gate', 'true', code=2))

    def test_wait_for_head_stops_on_the_pushed_commit_or_gives_up(self):
        sys.path.insert(0, str(SCRIPT.parent))
        self.addCleanup(sys.path.remove, str(SCRIPT.parent))
        import closeout
        a = argparse.Namespace(head='b' * 40, branch='feat/x-1-demo', base='main')
        old, new = dict(url=URL, headRefOid='a' * 40), dict(url=URL, headRefOid='b' * 40)
        waits = []
        with mock.patch.object(closeout, 'open_pull', side_effect=[old, new]):
            self.assertEqual(closeout.wait_for_head(a, old, sleep=waits.append, monotonic=lambda: 0), new)
        self.assertEqual(len(waits), 2)
        clock = iter(range(0, 1000, 20))
        with mock.patch.object(closeout, 'open_pull', return_value=old), self.assertRaisesRegex(ValueError, 'wrong PR head'):
            closeout.wait_for_head(a, old, sleep=waits.append, monotonic=lambda: next(clock))


class FactoryStageTest(CloseoutTest):
    """closeout.py logs the factory stage changes of publish, approval and retirement itself."""

    def stages(self):
        return [(e['from'], e['to'], e['graph']) for e in self.stage_log() if e['kind'] == 'stage']

    def heads(self):
        return {(e['from'], e['to']): e.get('head') for e in self.stage_log() if e['kind'] == 'stage'}

    def by_hand(self, *stages, evidence='test'):
        for to in stages:
            subprocess.run([sys.executable, SCRIPT.with_name('loop_record.py'), 'stage', 'x-1', '--to', to,
                            '--reason', 'test', '--evidence', evidence, '--foreman', 't9'],
                           cwd=self.repo, env=self.env, check=True, capture_output=True)

    def checks(self):
        return [e for e in self.stage_log() if e['kind'] == 'check']

    def test_gate_logs_each_run_at_the_tested_head(self):
        self.prepare('--self')
        head = self.git(self.tree, 'rev-parse', 'HEAD')
        self.cli('gate', 'x-1', '--gate', 'false', code=1)
        self.cli('gate', 'x-1', '--gate', 'true')
        self.cli('gate', 'x-1', '--gate', 'true')  # Reuse is not another run.
        checks = self.checks()
        self.assertEqual(len(checks), 2)
        for entry, result, evidence in zip(checks, ['fail', 'pass'], ['gate-fail-1.log', 'gates.json']):
            self.assertRegex(entry.pop('at'), r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$')
            self.assertEqual(entry, dict(kind='check', check='gate', head=head, result=result,
                                         stage='build', foreman='t9', evidence=f'builds/x-1/{evidence}'))
        self.assertEqual(self.stages()[-1][:2], ('prepare', 'build'))

    def test_gate_records_failure_when_the_command_invalidates_the_worktree(self):
        self.prepare('--self')
        head = self.git(self.tree, 'rev-parse', 'HEAD')
        self.cli('gate', 'x-1', '--gate', 'touch dirty', code=1)
        entry, = self.checks()
        self.assertEqual((entry['head'], entry['result']), (head, 'fail'))
        self.assertIn('dirty worktree', (self.repo/entry['evidence']).read_text())

    def test_gate_refuses_a_worktree_without_a_head(self):
        self.prepare('--self')
        self.git(self.tree, 'switch', '-q', '--orphan', 'unborn')
        self.git(self.tree, 'update-ref', '-d', 'refs/heads/feat/x-1-demo')
        self.git(self.tree, 'symbolic-ref', 'HEAD', 'refs/heads/feat/x-1-demo')
        self.cli('gate', 'x-1', '--gate', 'touch "$HOME/runs"', code=2)
        self.assertFalse((self.root/'runs').exists())
        self.assertEqual(self.checks(), [])

    def test_publish_stops_when_routing_is_unknown(self):
        self.prepare('--self')
        self.assertIn('no review recorded for this head', self.cli(*PUBLISH, '--gate', 'true', code=1))
        self.assertEqual(self.stages()[-1][:2], ('prepare', 'build'))
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'))

    def test_publish_pins_the_pull_and_its_target_base_on_the_merge_approval_row(self):
        self.prepare('--self')
        self.launch('review-start', 'x-1')
        base = self.work_branch()
        self.cli(*PUBLISH, '--gate', 'true')
        pushed = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        pinned = [entry for entry in self.stage_log() if 'pull_pin' in entry]
        self.assertEqual(len(pinned), 1)
        row = pinned[0]
        self.assertEqual((row['from'], row['to']), ('publish', 'merge-approval'))
        self.assertEqual(row['pull_pin'], dict(pull=URL, head=pushed, target='work', base=base))
        self.assertEqual(row['evidence'], f'{URL} at {pushed}')
        self.assertRegex(row['at'], r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$')

    def test_failed_pull_publication_leaves_no_pin_even_after_push(self):
        self.prepare('--self')
        self.launch('review-start', 'x-1')
        self.env['PRS'] = json.dumps([dict(url=URL, baseRefName='wrong-base')])
        out = self.cli(*PUBLISH, '--gate', 'true', code=1)
        self.assertIn('existing PR targets a different base', out)
        self.assertTrue(self.git(self.remote, 'rev-parse', 'feat/x-1-demo'))
        self.assertEqual(self.stages()[-1][:2], ('review', 'publish'))
        self.assertFalse(any('pull_pin' in entry for entry in self.stage_log()))

    def test_printed_publish_recovery_keeps_the_original_pin(self):
        self.prepare('--self')
        self.launch('review-start', 'x-1')
        base = self.git(self.remote, 'rev-parse', 'main')
        self.env['REFUSE_STAGE'] = 'merge-approval'
        out = self.cli(*PUBLISH, '--gate', 'true')
        head = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        self.assertEqual(self.stages()[-1][:2], ('review', 'publish'))
        # Both remote refs advance before the coordinator can run the printed command.
        self.git(self.remote, 'update-ref', 'refs/heads/main', head)
        self.git(self.tree, 'commit', '-qm', 'later head', '--allow-empty')
        self.git(self.tree, 'push', '-q', 'origin', 'feat/x-1-demo')
        del self.env['REFUSE_STAGE']
        prefix = 'python3 "$D/loop_record.py" '
        [command] = [line[len(prefix):] for line in out.splitlines() if line.startswith(prefix)]
        subprocess.run([sys.executable, SCRIPT.with_name('loop_record.py'), *shlex.split(command)],
                       cwd=self.repo, env=self.env, check=True, capture_output=True)
        row = self.stage_log()[-1]
        self.assertEqual((row['from'], row['to']), ('publish', 'merge-approval'))
        self.assertEqual(row.get('pull_pin'), dict(pull=URL, head=head, target='main', base=base))
        self.assertEqual(row['evidence'], f'{URL} at {head}')

    def test_prototyping_publish_skips_review_with_gate_evidence_at_pushed_head(self):
        self.prepare('--self')
        self.env['REVIEW_ROUTING'] = '{"project_type":"prototyping","needs_review":false}'
        self.cli(*PUBLISH, '--gate', 'true')
        self.assertEqual(self.stages()[3:], [('build', 'publish', 'allowed'),
                                             ('publish', 'merge-approval', 'allowed')])
        head = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        self.assertEqual([(e['check'], e['head'], e['result'], e['stage'], e['evidence'])
                          for e in self.checks()], [('gate', head, 'pass', 'build', 'builds/x-1/gates.json')])

    def test_publish_stops_when_routing_changes_during_gates(self):
        self.prepare('--self')
        self.env['REVIEW_ROUTING'] = '{"project_type":"prototyping","needs_review":false}'
        self.assertEqual(json.loads(subprocess.check_output(
            ['docket', 'repo', 'review-routing', '--json'], cwd=self.repo, env=self.env))['needs_review'], False)
        output = self.cli(*PUBLISH, '--gate', 'touch "$HOME/review-now-required"', code=1)
        self.assertIn('no review recorded for this head; run review before publishing', output)
        self.assertEqual(self.stages()[-1][:2], ('prepare', 'build'))
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'))
        self.assertNotIn('gh pr create', self.calls.read_text())

    def test_publish_rechecks_skipped_review_after_a_moved_base_gate_rerun(self):
        self.prepare('--self')
        self.env['REVIEW_ROUTING'] = '{"project_type":"prototyping","needs_review":false}'
        moved = self.side_commit('moved', 'base-file', 'from main')
        gate = (self.moving_gate('main', moved)
                + '; if [ "$(wc -l < "$HOME/runs")" -eq 2 ]; then touch "$HOME/review-now-required"; fi')
        output = self.cli(*PUBLISH, '--gate', gate, code=1)
        self.assertIn('no review recorded for this head', output)
        self.assertEqual(self.stages()[3:], [('build', 'publish', 'allowed')])
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'))

    def test_publish_stops_when_routing_errors_even_with_false_output(self):
        self.prepare('--self')
        self.env.update(REVIEW_ROUTING='{"project_type":"prototyping","needs_review":false}',
                        REVIEW_ROUTING_EXIT='2')
        self.assertIn('no review recorded for this head', self.cli(*PUBLISH, '--gate', 'true', code=1))
        self.assertEqual(self.stages()[-1][:2], ('prepare', 'build'))
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'))

    def test_publish_stops_when_needs_review_is_zero(self):
        self.prepare('--self')
        self.env['REVIEW_ROUTING'] = '{"project_type":"prototyping","needs_review":0}'
        self.assertIn('no review recorded for this head', self.cli(*PUBLISH, '--gate', 'true', code=1))
        self.assertEqual(self.stages()[-1][:2], ('prepare', 'build'))

    def test_prototyping_visible_publish_keeps_review_and_try_it(self):
        self.prepare('--self')
        loop = self.docs/'loop.md'
        loop.write_text(loop.read_text().replace('- Design: None: nothing a user sees changes.\n', ''))
        self.report.write_text('Visible build report')
        self.env['REVIEW_ROUTING'] = '{"project_type":"prototyping","needs_review":false}'
        _, _, body, _, _ = self.design_body(self.git(self.repo, 'rev-parse', 'HEAD'))
        self.body.write_text(body)
        self.launch('review-start', 'x-1')
        self.cli(*PUBLISH, '--gate', 'true')
        self.assertEqual(self.stages()[3:], [('build', 'review', 'allowed'), ('review', 'try-it', 'allowed'),
                                             ('try-it', 'publish', 'allowed'),
                                             ('publish', 'merge-approval', 'allowed')])

    def test_prototyping_fix_round_keeps_review_from_correct(self):
        self.use_real_documents()
        brief = Path(self.prepare())
        brief.write_text(re.sub(r'<<FILL: (.*?)>>', 'Verified fixture.', brief.read_text())
                         .replace('## Design\nVerified fixture.', NONVISUAL.rstrip()))
        self.launch('start', 'x-1')
        self.report.write_text('First report')
        self.env['REVIEW_ROUTING'] = '{"project_type":"prototyping","needs_review":false}'
        self.cli(*PUBLISH, '--gate', 'false', code=1)
        self.assertEqual(self.stages()[-1], ('prepare', 'build', 'allowed'))
        self.terms.write_text('[]')
        self.env.update(SLOT='1', SLOT_JOB='fix_round', SLOT_REPLY='{"state":"granted"}')
        findings = self.root/'findings.md'
        findings.write_text('## This round\nFix the failed gate.')
        self.launch('round', 'x-1', '--from', findings)
        (self.docs/'report-r2.md').write_text('Corrected report')
        self.launch('review-start', 'x-1')
        self.cli(*PUBLISH, '--gate', 'true')
        self.assertEqual(self.stages()[3:], [('build', 'review', 'allowed'), ('review', 'correct', 'allowed'),
                                             ('correct', 'review', 'allowed'), ('review', 'publish', 'allowed'),
                                             ('publish', 'merge-approval', 'allowed')])
        head = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        self.assertEqual([(e['check'], e['head'], e['result'], e['stage']) for e in self.checks()[-2:]],
                         [('gate', head, 'pass', 'review'), ('review', head, 'pass', 'review')])

    def test_review_start_records_entry_before_publish_without_duplicating_it(self):
        self.prepare('--self')
        self.env['REVIEW_ROUTING'] = '{"project_type":"production","needs_review":true}'
        for _ in range(2):
            self.launch('review-start', 'x-1')
        self.assertEqual(self.stages()[3:], [('build', 'review', 'allowed')])
        self.assertEqual(json.loads((self.root/'stages').read_text())['x-1'], 'review')
        head = self.git(self.tree, 'rev-parse', 'HEAD')
        self.assertEqual(self.heads()[('build', 'review')], head)
        entry = next(line for line in (self.docs/'loop.md').read_text().splitlines() if '"to": "review"' in line)
        self.cli(*PUBLISH, '--gate', 'true')
        self.assertEqual(self.stages()[3:], [('build', 'review', 'allowed'), ('review', 'publish', 'allowed'),
                                             ('publish', 'merge-approval', 'allowed')])
        self.assertIn(entry, (self.docs/'loop.md').read_text().splitlines())

    def test_stale_review_start_does_not_authorize_publish(self):
        self.prepare('--self')
        self.launch('review-start', 'x-1')
        (self.tree/'code').write_text('unreviewed change')
        self.git(self.tree, 'commit', '-qam', 'docs(x-1): publish change documents')
        self.assertIn('no review recorded for this head', self.cli(*PUBLISH, '--gate', 'true', code=1))
        self.assertEqual(self.stages()[-1][:2], ('build', 'review'))
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/x-1-demo'))

    def test_review_start_covers_a_retry_after_closeout_merged_base_and_committed_documents(self):
        self.prepare('--self')
        self.launch('review-start', 'x-1')
        reviewed = self.git(self.tree, 'rev-parse', 'HEAD')
        (self.repo/'base-file').write_text('from main')
        self.git(self.repo, 'add', 'base-file')
        self.git(self.repo, 'commit', '-qm', 'new base')
        self.git(self.repo, 'push', '-q', 'origin', 'main')
        moved = self.git(self.repo, 'rev-parse', 'HEAD')
        self.assertIn('failed at gates', self.cli(*PUBLISH, '--gate', 'false', code=1))
        self.assertEqual(self.git(self.tree, 'rev-parse', 'HEAD^^1', 'HEAD^^2').splitlines(), [reviewed, moved])
        self.assertEqual(self.stages()[-1][:2], ('build', 'review'))
        self.assertIn(URL, self.cli(*PUBLISH, '--gate', 'true'))

    def test_production_publish_accepts_a_recorded_review_pass(self):
        self.prepare('--self')
        self.env['REVIEW_ROUTING'] = '{"project_type":"production","needs_review":true}'
        self.launch('review-start', 'x-1')
        head = self.git(self.tree, 'rev-parse', 'HEAD')
        subprocess.run([sys.executable, SCRIPT.with_name('loop_record.py'), 'stage', 'x-1', '--to', 'publish',
                        '--reason', 'review passed', '--evidence', 'review.md', '--foreman', 't9',
                        '--head', head, '--review-result', 'pass', '--review-evidence', 'review.md'],
                       cwd=self.repo, env=self.env, check=True, capture_output=True)
        self.assertIn(URL, self.cli(*PUBLISH, '--gate', 'true'))
        self.assertEqual(self.stages()[3:], [('build', 'review', 'allowed'), ('review', 'publish', 'allowed'),
                                             ('publish', 'merge-approval', 'allowed')])
        self.assertEqual([(e['check'], e['head']) for e in self.checks() if e['check'] == 'review'],
                         [('review', head)])

    def test_publish_records_its_gate_run_and_review_verdict(self):
        self.prepare('--self')
        self.launch('review-start', 'x-1')
        self.cli(*PUBLISH, '--gate', 'true')
        head = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        checks = self.checks()
        self.assertEqual([(e['check'], e['head'], e['result'], e['stage']) for e in checks],
                         [('gate', head, 'pass', 'review'), ('review', head, 'pass', 'review')])
        self.assertTrue(all('tested' not in e for e in checks))

    def test_prototyping_publish_carries_gate_pass_across_a_tree_unchanged_merge_and_documents(self):
        self.prepare('--self')
        self.env['REVIEW_ROUTING'] = '{"project_type":"prototyping","needs_review":false}'
        self.git(self.repo, 'commit', '-qm', 'new base', '--allow-empty')
        self.git(self.repo, 'push', '-q', 'origin', 'main')
        start = self.git(self.tree, 'rev-parse', 'HEAD')
        command = 'git rev-parse HEAD >> "$HOME/runs"'
        self.cli('gate', 'x-1', '--gate', command)
        self.cli(*PUBLISH, '--gate', command)
        head = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        self.assertNotEqual(head, start)
        self.assertEqual((self.root/'runs').read_text().splitlines(), [start])
        self.assertEqual([(e['check'], e['head'], e.get('tested'), e['result']) for e in self.checks()],
                         [('gate', start, None, 'pass'), ('gate', head, start, 'pass')])
        self.assertEqual(self.stages()[3], ('build', 'publish', 'allowed'))

    def test_publish_reruns_instead_of_carrying_when_the_initial_merge_changes_the_tree(self):
        self.prepare('--self')
        self.launch('review-start', 'x-1')
        start = self.git(self.tree, 'rev-parse', 'HEAD')
        command = 'git rev-parse HEAD >> "$HOME/runs"'
        self.cli('gate', 'x-1', '--gate', command)
        (self.repo/'other').write_text('from main')
        self.git(self.repo, 'add', 'other')
        self.git(self.repo, 'commit', '-qm', 'changed base')
        self.git(self.repo, 'push', '-q', 'origin', 'main')
        self.cli(*PUBLISH, '--gate', command)
        head = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        self.assertEqual((self.root/'runs').read_text().splitlines(), [start, head])
        self.assertEqual([(e['head'], e.get('tested')) for e in self.checks() if e['check'] == 'gate'],
                         [(start, None), (head, None)])

    def test_moved_base_retries_log_publish_once(self):
        self.prepare('--self')
        self.launch('review-start', 'x-1')
        first = self.side_commit('first', 'one', '1')
        second = self.side_commit('second', 'two', '2', parent=first)
        self.cli(*PUBLISH, '--gate', self.moving_gate('main', first, second))
        self.assertEqual([s[:2] for s in self.stages()[3:]],
                         [('build', 'review'), ('review', 'publish'), ('publish', 'merge-approval')])
        head = self.git(self.remote, 'rev-parse', 'feat/x-1-demo')
        self.assertEqual(self.stage_log()[-1].get('pull_pin'),
                         dict(pull=URL, head=head, target='main', base=second))
        before_merge = self.git(self.tree, 'rev-parse', 'HEAD^1^1')
        first_merge = self.git(self.tree, 'rev-parse', 'HEAD^1')
        checks = self.checks()
        self.assertEqual([(e['check'], e['head'], e['result'], e['stage']) for e in checks],
                         [('gate', before_merge, 'pass', 'review'), ('review', before_merge, 'pass', 'review'),
                          ('gate', first_merge, 'pass', 'publish'), ('gate', head, 'pass', 'publish')])
        self.assertTrue(all('tested' not in e for e in checks))

    def test_regate_records_the_trial_merge_head_not_the_pr_head(self):
        self.prepare('--self')
        self.advance_base(review=True)
        for result, status, command in [('pass', 0, 'true'), ('fail', 1, 'false')]:
            before = len(self.checks())
            self.cli('regate', 'x-1', '--gate', f'git rev-parse HEAD > "$HOME/trial"; {command}', code=status)
            head = (self.root/'trial').read_text().strip()
            self.assertNotEqual(head, self.tip)
            evidence = 'gates.json' if status == 0 else 'gate-fail-1.log'
            entry, = self.checks()[before:]
            entry.pop('at')
            self.assertEqual(entry, dict(kind='check', check='gate', head=head, result=result,
                                         stage='merge-approval', foreman='t9', evidence=f'builds/x-1/{evidence}'))
            if status:
                self.assertIn(f'tip: {head}\n', (self.docs/evidence).read_text())

    def test_build_pull_request_never_carries_the_loop_record(self):
        self.prepare('--self')
        self.launch('review-start', 'x-1')
        self.cli(*PUBLISH, '--gate', 'true')
        files = self.git(self.remote, 'ls-tree', '-r', '--name-only', 'feat/x-1-demo').splitlines()
        self.assertIn('builds/x-1/pr.md', files)
        self.assertNotIn('builds/x-1/loop.md', files)

    def test_failed_gate_leaves_the_stage_for_the_fix(self):
        self.prepare('--self')
        self.cli(*PUBLISH, '--gate', 'false', code=1)
        self.assertEqual(self.stages()[-1][:2], ('prepare', 'build'))  # A failed gate publishes nothing.
        self.launch('review-start', 'x-1')
        self.cli(*PUBLISH, '--gate', 'true')
        self.assertEqual([s[1] for s in self.stages()[3:]], ['review', 'publish', 'merge-approval'])

    def test_approved_stops_on_an_interrupted_attempt_without_an_integrate_row(self):
        self.approval_build()
        self.by_hand('review', 'publish', 'merge-approval')
        child = subprocess.run([sys.executable, '-S', SCRIPT, 'approved', 'x-1'], cwd=self.repo,
                               env=dict(self.env, INTERRUPT_APPROVED='integrate'), capture_output=True,
                               text=True, timeout=15)
        self.assertEqual(child.returncode, -9, child.stdout + child.stderr)
        self.assertNotIn('gh pr merge', child.stdout)
        self.assertEqual(self.stages()[-1][:2], ('publish', 'merge-approval'))
        attempts = [json.loads(line.partition(': ')[2]) for line in (self.docs/'loop.md').read_text().splitlines()
                    if line.startswith('- Approval attempt: ')]
        self.assertEqual([(attempt['pull'], attempt['head']) for attempt in attempts], [(PULL, HEAD)])
        for args in [('x-1',), ('--pull', PULL)]:
            with self.subTest(args=args):
                out = self.cli('approved', *args, code=2)
                self.assertIn(f'interrupted approval attempt for {PULL} at {HEAD}', out)
                self.assertNotIn('gh pr merge', out)
                self.assertEqual(self.stages()[-1][:2], ('publish', 'merge-approval'))
        self.by_hand('integrate', evidence=f'{PULL} at {HEAD}')
        self.assertIn('gh pr merge', self.cli('approved', 'x-1'))
        self.assertEqual(self.stages().count(('merge-approval', 'integrate', 'allowed')), 1)

    def test_an_older_integrate_row_does_not_clear_an_interrupted_recheck(self):
        self.approval_build()
        self.by_hand('review', 'publish', 'merge-approval')
        self.cli('approved', 'x-1')
        child = subprocess.run([sys.executable, '-S', SCRIPT, 'approved', '--pull', PULL], cwd=self.repo,
                               env=dict(self.env, INTERRUPT_APPROVED='lookup'), capture_output=True,
                               text=True, timeout=15)
        self.assertEqual(child.returncode, -9, child.stdout + child.stderr)
        self.assertNotIn('gh pr merge', child.stdout)
        out = self.cli('approved', 'x-1', code=2)
        self.assertIn(f'interrupted approval attempt for {PULL} at {HEAD}', out)
        self.assertNotIn('gh pr merge', out)
        self.assertEqual(self.stages().count(('merge-approval', 'integrate', 'allowed')), 1)

    def test_approved_can_retry_a_returned_refusal(self):
        self.approval_build()
        self.by_hand('review', 'publish', 'merge-approval')
        record = self.env['RECORD']
        self.env['RECORD'] = json.dumps(dict(json.loads(record), approved=False, reason='missing'))
        out = self.cli('approved', 'x-1', code=2)
        self.assertIn('owner must press Approve', out)
        self.assertNotIn('gh pr merge', out)
        self.assertEqual(self.stages()[-1][:2], ('publish', 'merge-approval'))
        self.env['RECORD'] = record
        self.assertIn('gh pr merge', self.cli('approved', '--pull', PULL))
        self.assertEqual(self.stages()[-1], ('merge-approval', 'integrate', 'allowed'))

    def test_approved_merge_logs_integrate(self):
        self.approval_build()
        self.by_hand('review', 'publish', 'merge-approval')
        self.assertIn('gh pr merge', self.cli('approved', 'x-1'))
        self.assertEqual(self.stages()[-1], ('merge-approval', 'integrate', 'allowed'))
        self.cli('approved', 'x-1')
        self.assertEqual(self.stages()[-1][:2], ('merge-approval', 'integrate'))  # A rerun logs nothing new.

    def test_approved_pull_logs_the_pinned_integrate_row(self):
        self.approval_build()
        self.by_hand('review', 'publish', 'merge-approval')
        self.assertIn(f'gh pr merge 7 --merge --repo demo/alpha --match-head-commit {HEAD}',
                      self.cli('approved', '--pull', PULL).splitlines())
        entry = self.stage_log()[-1]
        self.assertEqual((entry['from'], entry['to'], entry['graph']), ('merge-approval', 'integrate', 'allowed'))
        self.assertEqual(entry['evidence'], f'{PULL} at {HEAD}')
        self.cli('approved', 'x-1')
        self.assertEqual(self.stage_log()[-1], entry)
        self.assertEqual(self.stages().count(('merge-approval', 'integrate', 'allowed')), 1)

    def test_approved_pull_does_not_substitute_a_different_pr_for_the_branch(self):
        self.approval_build()
        self.by_hand('review', 'publish', 'merge-approval')
        self.env['PRS'] = json.dumps([dict(self.pr, url=PULL+'0')])
        out = self.cli('approved', '--pull', PULL, code=2)
        self.assertIn('requested pull does not match the recorded build PR', out)
        self.assertNotIn('gh pr merge', out)
        self.assertEqual(self.stages()[-1][:2], ('publish', 'merge-approval'))

    def test_republish_after_approval_logs_integrate_back_through_review(self):
        self.approval_build()
        self.by_hand('review', 'publish', 'merge-approval')
        self.cli('approved', 'x-1')
        self.report.write_text('fixed after a failed merge')
        self.env['PRS'] = json.dumps([dict(url=PULL, baseRefName='main', state='OPEN', headRefName='feat/x-1-demo')])
        self.launch('review-start', 'x-1')
        self.cli(*PUBLISH, '--gate', 'true')
        self.assertEqual([s[:2] for s in self.stages()[-3:]],
                         [('integrate', 'review'), ('review', 'publish'), ('publish', 'merge-approval')])
        self.assertTrue(all(s[2] == 'allowed' for s in self.stages()))
        self.assertEqual(json.loads((self.root/'stages').read_text())['x-1'], 'merge-approval')

    def retire_merged(self):
        self.prepare('--self')
        self.launch('review-start', 'x-1')
        self.cli(*PUBLISH, '--gate', 'true')
        self.git(self.remote, 'update-ref', 'refs/heads/main', 'feat/x-1-demo')
        self.git(self.tree, 'branch', '--unset-upstream')
        self.cli(*RETIRE)

    def test_retire_releases_self_slot(self):
        self.env.update(SLOT='1')
        self.retire_merged()
        self.assertIn('slot release x-1 --json', (self.root/'slot-calls').read_text())

    def test_retire_succeeds_when_slot_already_freed(self):
        self.env.update(SLOT='1', SLOT_RELEASE_EXIT='2')  # docket freed the slot when the ticket closed
        self.retire_merged()
        self.assertEqual(json.loads((self.root/'stages').read_text())['x-1'], 'end')

    def test_retire_after_merge_logs_integrate_close_out_and_end(self):
        self.retire_merged()
        self.assertEqual([s[:2] for s in self.stages()[-3:]],
                         [('merge-approval', 'integrate'), ('integrate', 'close-out'), ('close-out', 'end')])
        self.assertTrue(all(s[2] == 'allowed' for s in self.stages()))
        self.assertEqual(json.loads((self.root/'stages').read_text())['x-1'], 'end')

    def merge_started_build(self):
        Path(self.prepare()).write_text(NONVISUAL)
        self.launch('start', 'x-1')
        self.report.write_text('tested')
        self.launch('review-start', 'x-1')
        self.cli(*PUBLISH, '--gate', 'true')
        self.git(self.remote, 'update-ref', 'refs/heads/main', 'feat/x-1-demo')
        self.git(self.tree, 'branch', '--unset-upstream')

    def test_retire_merged_spec_epic_keeps_the_epic_open(self):
        self.merge_started_build()
        self.status.write_text('open')
        self.env.update(PRIMARY_TYPE='epic', TICKET_ROWS=json.dumps([
            dict(id='x-2', parent='x-1', type='task', status='open'),
        ]))
        self.assertEqual(json.loads((self.root/'holds').read_text())['x-1']['waits_on'], URL)
        self.calls.write_text('')

        self.assertIn('ticket x-1: open for its children', self.cli('retire', 'x-1', '--spec-epic'))

        self.assertEqual(self.status.read_text(), 'open')
        self.assertEqual(json.loads((self.root/'holds').read_text()), {})
        self.assertNotIn('docket hold x-1 ', self.calls.read_text())
        self.assertFalse(self.tree.exists())
        self.assertFalse(self.git(self.repo, 'branch', '--list', 'feat/x-1-demo'))
        self.assertEqual(json.loads(self.terms.read_text()), [])
        self.assertEqual([s[:2] for s in self.stages()[-3:]],
                         [('merge-approval', 'integrate'), ('integrate', 'close-out'), ('close-out', 'end')])
        self.assertTrue(all(s[2] == 'allowed' for s in self.stages()))
        self.assertEqual(self.stage_log()[-1]['evidence'], 'retire --spec-epic')

    def test_retire_does_not_infer_spec_provenance_from_epic_children(self):
        self.merge_started_build()
        self.status.write_text('open')
        self.env.update(PRIMARY_TYPE='epic', TICKET_ROWS=json.dumps([
            dict(id='x-2', parent='x-1', type='task', status='open'),
        ]))

        out = self.cli(*KEEP, '--waits-on', 'x-2', code=1)

        self.assertIn('hold requires a ready approved ticket', out)
        self.assertTrue(self.tree.exists())
        self.assertEqual(self.status.read_text(), 'open')
        self.assertNotEqual(self.stages()[-1][1], 'end')

    def test_spec_epic_refuses_a_build_without_a_pull_request(self):
        self.prepare_without_start()
        self.env.update(PRIMARY_TYPE='epic', TICKET_ROWS=json.dumps([
            dict(id='x-2', parent='x-1', type='task', status='open'),
        ]))

        self.assertIn('--spec-epic needs a merged single-ticket build',
                      self.cli('retire', 'x-1', '--spec-epic', code=2))

        self.assertTrue(self.tree.exists())

    def test_spec_epic_refuses_a_code_ticket(self):
        self.merge_started_build()
        self.calls.write_text('')

        self.assertIn('--spec-epic needs an open epic', self.cli('retire', 'x-1', '--spec-epic', code=2))

        self.assertTrue(self.tree.exists())
        self.assertNotEqual(self.stages()[-1][1], 'end')

    def test_spec_epic_refuses_when_only_unrelated_children_are_open(self):
        self.merge_started_build()
        self.calls.write_text('')
        self.env.update(PRIMARY_TYPE='epic', TICKET_ROWS=json.dumps([
            dict(id='x-2', parent='x-1', type='task', status='closed'),
            dict(id='x-3', parent='x-9', type='task', status='open'),
        ]))

        self.assertIn('--spec-epic needs an unfinished child', self.cli('retire', 'x-1', '--spec-epic', code=2))

        self.assertTrue(self.tree.exists())

    def test_retire_records_declared_scores_from_the_first_publish(self):
        self.prepare('--self')
        self.by_hand('review', 'correct')
        self.launch('review-start', 'x-1')
        self.cli(*PUBLISH, '--gate', 'true')
        loop = self.docs / 'loop.md'
        prefix = '- Stage log: '
        lines = loop.read_text().splitlines()
        # Pin the two stage timestamps so elapsed time does not depend on the test machine.
        for index, line in enumerate(lines):
            if line.startswith(prefix):
                entry = json.loads(line[len(prefix):])
                if entry.get('to') in ('build', 'publish'):
                    entry['at'] = ('2026-12-19T10:00:00Z' if entry['to'] == 'build'
                                   else '2026-12-19T10:12:30Z')
                    lines[index] = prefix + json.dumps(entry)
        lines.extend(['- Fix rounds: 1', '- Switch model: demo/first', '- Fallback model: demo/second',
                      '- Restart model: demo/second'])
        loop.write_text('\n'.join(lines) + '\n')
        self.git(self.remote, 'update-ref', 'refs/heads/main', 'feat/x-1-demo')
        self.git(self.tree, 'branch', '--unset-upstream')
        self.cli(*RETIRE)
        scores = [json.loads(line.split(': ', 1)[1]) for line in loop.read_text().splitlines()
                  if line.startswith('- Scores: ')]
        self.assertEqual(scores, [dict(first_pass_clean=False, fix_rounds=1,
                                       minutes_to_publish=12.5, model_switches=2)])

    def test_replaying_end_after_work_branch_retire_preserves_stage_log(self):
        self.work_branch()
        self.prepare('--self')
        self.launch('review-start', 'x-1')
        self.cli(*PUBLISH, '--gate', 'true')
        self.env['PR_BASE'] = 'work'
        self.git(self.remote, 'update-ref', 'refs/heads/work', 'feat/x-1-demo')
        self.git(self.tree, 'branch', '--unset-upstream')
        self.cli(*RETIRE)
        self.assertEqual([row for row in self.stages() if row[1] == 'end'],
                         [('close-out', 'end', 'allowed')])
        loop = self.docs/'loop.md'
        before = loop.read_bytes()
        retry = subprocess.run(
            [sys.executable, SCRIPT.with_name('loop_record.py'), 'stage', 'x-1', '--to', 'end',
             '--reason', 'build retired', '--evidence', 'retire --close verified', '--foreman', 't9'],
            cwd=self.repo, env=self.env, capture_output=True, text=True)
        self.assertEqual(retry.returncode, 2, retry.stderr)
        self.assertIn('end is already logged', retry.stderr)
        self.assertEqual(loop.read_bytes(), before)
        tally = subprocess.check_output([sys.executable, SCRIPT.with_name('loop_record.py'), 'tally', loop],
                                        cwd=self.repo, env=self.env, text=True)
        self.assertIn('off-graph steps: 0 in 0 builds', tally)

    def test_records_pull_request_carries_the_loop_record_with_its_log(self):
        self.use_real_documents()
        self.retire_merged()
        self.cli(*RECORDS)
        loop = self.git(self.remote, 'show', 'chore/x-1-records:builds/x-1/loop.md')
        self.assertIn('"from": "close-out"', loop)
        self.assertIn('"to": "end"', loop)
        self.assertIn('- Scores: {"first_pass_clean": true,', loop)

    def test_code_ticket_logs_research_close_out_edge_off_graph(self):
        self.prepare('--self')
        self.by_hand('review', 'close-out')
        self.assertEqual(self.stages()[-1], ('review', 'close-out', 'off-graph'))

    def test_code_ticket_logs_research_prepare_edge_off_graph(self):
        self.prepare('--self')
        self.by_hand('review', 'prepare')
        self.assertEqual(self.stages()[-1], ('review', 'prepare', 'off-graph'))

    def accept_research_results(self):
        question, = json.loads(self.env['ANSWERS'])
        question.update(status='answered', answer={'review': {'decision': 'accept', 'comments': []}})
        self.env['ANSWERS'] = json.dumps([question])
        self.status.write_text('closed')

    def assert_research_log_ended(self):
        self.assertEqual(self.stages()[-3:], [('build', 'review', 'allowed'),
                                              ('review', 'close-out', 'allowed'),
                                              ('close-out', 'end', 'allowed')])
        self.assertTrue(all(flag == 'allowed' for _, _, flag in self.stages()))
        self.assertEqual([e['evidence'] for e in self.stage_log()[-2:]], ['x-q-results'] * 2)
        self.assertEqual(json.loads((self.root/'stages').read_text())['x-1'], 'end')
        self.assertEqual(self.status.read_text(), 'closed')
        self.assertEqual((self.root/'notes').read_text(), 'Research sources and findings\n')
        self.assertNotRegex(self.calls.read_text(), r'(?m)^docket (close|update|release|hold|note|question new)\b')

    def test_retire_research_after_accept_cleans_up_and_ends_on_graph(self):
        self.prepare('--self')
        self.research_report()
        self.accept_research_results()
        out = self.cli('retire', 'x-1', '--review')
        self.assert_retired_without_changes(out, build_name='x-1-build')
        self.assert_research_log_ended()

    def test_retire_on_review_does_not_advance_the_factory_log(self):
        self.prepare('--self')
        self.research_report()
        before = self.stages()
        self.assertEqual(before[-1][:2], ('prepare', 'build'))
        self.cli('retire', 'x-1', '--review')
        self.assertEqual(self.stages(), before)
        self.assertEqual(json.loads((self.root/'stages').read_text())['x-1'], 'build')

    def test_retire_on_open_review_leaves_the_factory_log_at_review(self):
        self.prepare('--self')
        self.by_hand('review')
        self.research_report()
        before = self.stages()
        self.cli('retire', 'x-1', '--review')
        self.assertEqual(self.stages(), before)
        self.assertEqual(json.loads((self.root/'stages').read_text())['x-1'], 'review')

    def test_retire_research_after_open_review_cleanup_ends_log_once(self):
        self.prepare('--self')
        self.by_hand('review')
        self.research_report()
        self.cli('retire', 'x-1', '--review')
        self.accept_research_results()
        self.cli('retire', 'x-1', '--review')
        self.assert_research_log_ended()
        loop = self.docs/'loop.md'
        before = loop.read_bytes()
        self.cli('retire', 'x-1', '--review')
        self.assertEqual(loop.read_bytes(), before)

    def test_research_sent_back_after_retire_rebuilds_on_graph(self):
        Path(self.prepare()).write_text(NONVISUAL)
        self.launch('start', 'x-1')
        self.report.write_text('Research report for the first build.\n')
        self.finish_mockup_terminal()
        self.launch('review-start', 'x-1')
        self.research_report()
        self.cli('retire', 'x-1', '--review')
        self.assertFalse(self.tree.exists())
        before = self.stages()
        self.assertEqual(before[-1], ('build', 'review', 'allowed'))

        question, = json.loads(self.env['ANSWERS'])
        question.update(status='answered', answer={'review': {'decision': 'send_back', 'comments': [
            {'note': 'notes/research/results.md', 'section': '', 'text': 'Add a source.'},
        ]}})
        self.env.update(ANSWERS=json.dumps([question]), SLOT='1')
        fills = self.root/'fills.md'
        template = (SCRIPT.parents[1]/'brief-template.md').read_text()
        fills.write_text(''.join(f'## {heading}\n'
                                 f'{NONVISUAL.splitlines()[1] if heading == "Design" else heading}\n'
                                 for heading in re.findall(r'<<FILL: (.*?)>>', template)))
        go = ('go', 'x-1', '--name', 'x-1-build', '--branch', 'feat/x-1-demo', '--worktree', self.tree, '--from', fills)
        self.assertEqual(self.launch(*go).splitlines()[-1], 't1')

        self.assertEqual(self.stages(), before + [('review', 'prepare', 'allowed'),
                                                 ('prepare', 'build', 'allowed')])
        self.assertTrue(all(flag == 'allowed' for _, _, flag in self.stages()))
        self.assertIn('x-q-results', self.stage_log()[-2]['evidence'])
        self.assertTrue((self.docs/'brief-r2.md').exists())
        self.assertEqual(self.report.read_text(), 'Research report for the first build.\n')

    def prepare_without_start(self):
        Path(self.prepare()).write_text(NONVISUAL)
        self.env['NO_PR'] = '1'
        self.calls.write_text('')

    def test_retire_closes_prepared_only_build(self):
        self.prepare_without_start()

        out = self.cli(*RETIRE)

        self.assert_retired_without_changes(out, build_name='x-1-build')
        self.assertEqual(self.status.read_text(), 'closed')
        self.assertEqual(self.stages(), [('start', 'select', 'allowed'), ('select', 'prepare', 'allowed'),
                                         ('prepare', 'end', 'allowed')])
        self.assertNotIn('remove_terminals', out)
        self.assertNotIn('remove_scratch', out)
        calls = self.calls.read_text().splitlines()
        self.assertIn('hc ls --all --label role=issue-chat --label ticket=x-1 --json', calls)
        self.assertIn('hc ls --all --json', calls)
        self.assertFalse(any(line.startswith(('hc kill ', 'hc rm ')) for line in calls))

    def test_retire_keeps_prepared_only_build_ticket_with_its_ask(self):
        self.prepare_without_start()
        self.env['ANSWERS'] = '[]'

        out = self.cli(*KEEP, '--question', 'Proceed?')

        self.assert_retired_without_changes(out, build_name='x-1-build')
        self.assertEqual(self.status.read_text(), 'open')
        self.assertIn('x-1: x-q-123', out)
        calls = self.calls.read_text()
        self.assertEqual(calls.count('docket question new'), 1)
        self.assertIn('docket note x-1 needs review', calls)
        self.assertIn('hc ls --all --json', calls)
        self.assertNotIn('role=issue-chat', calls)
        self.assertNotIn('hc kill ', calls)
        self.assertNotIn('hc rm ', calls)
        self.assertEqual(self.stages()[-1], ('prepare', 'end', 'allowed'))

    def test_retire_refuses_started_build_missing_terminal(self):
        self.prepare_without_start()
        self.launch('start', 'x-1')
        self.assertEqual(self.stages()[-1], ('prepare', 'build', 'allowed'))
        loop = self.docs/'loop.md'
        loop.write_text(''.join(line for line in loop.read_text().splitlines(keepends=True)
                                if not line.startswith('- Terminal:')))

        self.assertIn('refused at check_retire x-1: missing Terminal in loop.md', self.cli(*RETIRE, code=2))
        self.assertTrue(self.tree.exists())
        self.assertNotIn('docket close ', self.calls.read_text())

    def test_retire_refuses_empty_terminal_field_even_at_prepare(self):
        self.prepare_without_start()
        with (self.docs/'loop.md').open('a') as loop:
            print('- Terminal:', file=loop)

        self.assertIn('refused at check_retire x-1: missing Terminal in loop.md', self.cli(*RETIRE, code=2))
        self.assertTrue(self.tree.exists())

    def test_retire_refuses_unpublished_prepared_branch_commit(self):
        self.prepare_without_start()
        self.git(self.tree, 'commit', '-qm', 'unpublished', '--allow-empty')
        head = self.git(self.tree, 'rev-parse', 'HEAD')

        self.assertIn('no pull requests found', self.cli(*RETIRE, code=2))
        self.assertEqual(self.git(self.tree, 'rev-parse', 'HEAD'), head)
        self.assertEqual(self.git(self.repo, 'rev-parse', 'refs/heads/feat/x-1-demo'), head)
        self.assertEqual(self.stages()[-1], ('select', 'prepare', 'allowed'))
        self.assertNotIn('docket close ', self.calls.read_text())

    def test_retiring_an_unchanged_build_logs_abandon_to_end(self):
        self.prepare('--self')
        self.cli(*RETIRE)
        self.assertEqual(self.stages()[-1], ('build', 'end', 'allowed'))

    def test_retire_keep_abandon_reuses_runner_end_without_an_ask(self):
        self.prepare('--self')
        self.by_hand('end')
        before = self.stage_log()
        self.calls.write_text('')

        self.cli('retire', 'x-1', '--keep', 'owner abandoned', '--abandon')

        self.assertFalse(self.tree.exists())
        self.assertFalse(self.git(self.repo, 'branch', '--list', 'feat/x-1-demo'))
        self.assertEqual(self.status.read_text(), 'open')
        self.assertEqual(self.stage_log(), before)
        calls = self.calls.read_text()
        for call in ('docket question ', 'docket step ', 'docket hold x-1 ', 'docket stage '):
            self.assertNotIn(call, calls)

    def test_retire_keep_abandon_refuses_without_a_logged_end(self):
        self.prepare('--self')
        out = self.cli('retire', 'x-1', '--keep', 'owner abandoned', '--abandon', code=2)
        self.assertIn('--abandon needs an already logged end', out)
        self.assertTrue(self.tree.exists())
        self.assertEqual(self.stages()[-1][1], 'build')

    def test_retire_keep_abandon_accepts_end_from_prepare_without_a_terminal(self):
        self.prepare_without_start()
        self.by_hand('end')
        before = self.stage_log()
        out = self.cli('retire', 'x-1', '--keep', 'owner abandoned', '--abandon')
        self.assert_retired_without_changes(out, build_name='x-1-build')
        self.assertNotIn('remove_terminals', out)
        self.assertEqual(self.stage_log(), before)

    def abandoned_published_build(self):
        self.prepare('--self')
        self.git(self.tree, 'commit', '-qm', 'superseded', '--allow-empty')
        tip = self.git(self.tree, 'rev-parse', 'HEAD')
        self.git(self.tree, 'push', '-q', 'origin', 'feat/x-1-demo')
        self.env.update(STATE='CLOSED', PR_HEAD=tip)
        self.by_hand('end')
        self.calls.write_text('')
        return tip

    def test_retire_keep_abandon_removes_a_published_branch_with_a_closed_pull(self):
        tip = self.abandoned_published_build()

        self.cli('retire', 'x-1', '--keep', 'owner abandoned', '--abandon')

        self.assertFalse(self.tree.exists())
        self.assertFalse(self.git(self.repo, 'branch', '--list', 'feat/x-1-demo'))
        self.assertEqual(self.git(self.remote, 'rev-parse', 'refs/heads/feat/x-1-demo'), tip)

    def test_retire_keep_abandon_removes_a_published_branch_without_a_pull(self):
        tip = self.abandoned_published_build()
        self.env['NO_PR'] = '1'

        self.cli('retire', 'x-1', '--keep', 'owner abandoned', '--abandon')

        self.assertFalse(self.tree.exists())
        self.assertFalse(self.git(self.repo, 'branch', '--list', 'feat/x-1-demo'))
        self.assertEqual(self.git(self.remote, 'rev-parse', 'refs/heads/feat/x-1-demo'), tip)

    def test_retire_keep_abandon_refuses_an_unpublished_commit_with_a_closed_pull(self):
        published = self.abandoned_published_build()
        self.git(self.tree, 'commit', '-qm', 'local only', '--allow-empty')
        tip = self.git(self.tree, 'rev-parse', 'HEAD')

        out = self.cli('retire', 'x-1', '--keep', 'owner abandoned', '--abandon', code=2)

        self.assertIn(f'commits not on origin: {tip}\n', out)
        self.assertEqual(self.git(self.tree, 'rev-parse', 'HEAD'), tip)
        self.assertEqual(self.git(self.repo, 'rev-parse', 'refs/heads/feat/x-1-demo'), tip)
        self.assertEqual(self.git(self.remote, 'rev-parse', 'refs/heads/feat/x-1-demo'), published)
        self.assertNotIn('hc kill ', self.calls.read_text())

    def test_retire_keep_abandon_refuses_a_stale_remote_tracking_ref(self):
        tip = self.abandoned_published_build()
        self.git(self.remote, 'update-ref', '-d', 'refs/heads/feat/x-1-demo')
        self.git(self.repo, 'config', 'remote.origin.fetch', '+refs/heads/main:refs/remotes/origin/main')

        out = self.cli('retire', 'x-1', '--keep', 'owner abandoned', '--abandon', code=2)

        self.assertIn(f'commits not on origin: {tip}\n', out)
        self.assertEqual(self.git(self.tree, 'rev-parse', 'HEAD'), tip)
        self.assertEqual(self.git(self.repo, 'rev-parse', 'refs/heads/feat/x-1-demo'), tip)
        self.assertNotIn('hc kill ', self.calls.read_text())
        self.assertEqual(self.git(self.repo, 'rev-parse', 'origin/feat/x-1-demo'), tip)

    def test_retire_keep_abandon_checks_origin_in_the_linked_code_repo(self):
        code, remote = self.root/'src', self.root/'src.git'
        self.git(self.root, 'clone', '-q', '--bare', self.repo, remote)
        self.git(self.root, 'clone', '-q', remote, code)
        self.git(code, 'config', 'user.name', 'test')
        self.git(code, 'config', 'user.email', 'test@example.org')
        self.git(self.repo, 'worktree', 'remove', self.tree)
        self.git(code, 'worktree', 'add', '-qb', 'feat/x-1-demo', self.tree)
        self.env.update(CODE_CWD=str(code), BRANCHES=json.dumps(dict(
            code_repo=str(code), work_branch='main', default_branch='main')))
        tip = self.abandoned_published_build()

        self.cli('retire', 'x-1', '--keep', 'owner abandoned', '--abandon')

        self.assertFalse(self.tree.exists())
        self.assertFalse(self.git(code, 'branch', '--list', 'feat/x-1-demo'))
        self.assertTrue(self.git(self.repo, 'branch', '--list', 'feat/x-1-demo'))
        self.assertEqual(self.git(remote, 'rev-parse', 'refs/heads/feat/x-1-demo'), tip)

    def test_retire_keep_abandon_refuses_a_published_branch_with_an_open_pull(self):
        tip = self.abandoned_published_build()
        self.env['PRS'] = json.dumps([dict(headRefName='feat/x-1-demo', state=state) for state in ('CLOSED', 'OPEN')])

        out = self.cli('retire', 'x-1', '--keep', 'owner abandoned', '--abandon', code=2)

        self.assertIn('OPEN pull request for feat/x-1-demo', out)
        self.assertEqual(self.git(self.tree, 'rev-parse', 'HEAD'), tip)
        self.assertEqual(self.git(self.repo, 'rev-parse', 'refs/heads/feat/x-1-demo'), tip)
        self.assertEqual(self.git(self.remote, 'rev-parse', 'refs/heads/feat/x-1-demo'), tip)
        self.assertNotIn('hc kill ', self.calls.read_text())

    def test_retire_keep_abandon_keeps_existing_waits_after_merge(self):
        self.prepare('--self')
        self.launch('review-start', 'x-1')
        self.cli(*PUBLISH, '--gate', 'true')
        self.git(self.remote, 'update-ref', 'refs/heads/main', 'feat/x-1-demo')
        self.git(self.tree, 'branch', '--unset-upstream')
        self.by_hand('end')
        before = self.stage_log()
        holds = self.root/'holds'
        waits = {'x-1': {'reason': 'wait for pull', 'waits_on': URL}}
        holds.write_text(json.dumps(waits))

        self.cli('retire', 'x-1', '--keep', 'owner abandoned', '--abandon')

        self.assertEqual(json.loads(holds.read_text()), waits)
        self.assertEqual(self.stage_log(), before)
        self.assertFalse(self.tree.exists())

    def test_retire_keep_abandon_refuses_a_live_child_after_end(self):
        self.prepare_without_start()
        self.launch('start', 'x-1')
        self.by_hand('end')
        terminals = json.loads(self.terms.read_text())
        terminals.append(dict(address='tchild', parent=terminals[0]['address'], state='live'))
        self.terms.write_text(json.dumps(terminals))
        self.calls.write_text('')

        out = self.cli('retire', 'x-1', '--keep', 'owner abandoned', '--abandon', code=2)

        self.assertIn('live child tchild', out)
        self.assertTrue(self.tree.exists())
        self.assertNotIn('hc kill', self.calls.read_text())

    def test_retire_keep_abandon_refuses_unpublished_commits_after_end(self):
        self.prepare_without_start()
        self.git(self.tree, 'commit', '-qm', 'unpublished', '--allow-empty')
        self.by_hand('end')
        head = self.git(self.tree, 'rev-parse', 'HEAD')
        out = self.cli('retire', 'x-1', '--keep', 'owner abandoned', '--abandon', code=2)
        self.assertIn('no pull requests found', out)
        self.assertEqual(self.git(self.repo, 'rev-parse', 'refs/heads/feat/x-1-demo'), head)
        self.assertEqual(self.git(self.tree, 'rev-parse', 'HEAD'), head)

    def test_retire_keep_logs_new_dependency_hold_before_abandoning(self):
        self.prepare('--self', '--also', 'x-2')
        self.cli(*KEEP, '--waits-on', 'x-4')
        prefix = '- Stage log: '
        rows = [json.loads(line[len(prefix):]) for line in (self.docs/'loop.md').read_text().splitlines()
                if line.startswith(prefix)]
        holds = [row for row in rows if row['kind'] == 'event']
        self.assertEqual([(row['event'], row['cause'], row['state'], row['fact']) for row in holds],
                         [('hold', 'owner', 'build', 'x-1 waits on x-4: needs review'),
                          ('hold', 'owner', 'build', 'x-2 waits on x-4: needs review')])
        self.assertEqual(rows[-1]['to'], 'end')

    def test_preparing_again_after_retiring_an_unconfirmed_design_round_stays_on_graph(self):
        self.env.update(DESIGN='{}', NO_PR='yes')
        brief = Path(self.prepare())
        brief.write_text('## Design\nDesign round: mockups only\n')
        ended = [dict(self.terminals[0], state='finished'), self.terminals[1]]
        self.env['TERMS'] = json.dumps(ended)
        self.assertIn('startup unconfirmed for t1', self.launch('start', 'x-1', code=1))
        self.assertIn('- Terminal: t1', (self.docs/'loop.md').read_text().splitlines())
        self.assertEqual(self.stages()[-1], ('select', 'prepare', 'allowed'))

        self.cli('retire', 'x-1', '--design-round', '--discard-design-branch')
        # File the old brief aside so the fake docket can reuse the brief path.
        brief.rename(brief.with_name('brief-retired.md'))
        self.launch('prepare', 'x-1', '--name', 'x-1-retry', '--worktree', self.tree, '--branch', 'feat/x-1-demo')

        self.assertEqual(self.stages()[2:], [('prepare', 'end', 'allowed'), ('start', 'select', 'allowed'),
                                            ('select', 'prepare', 'allowed')])

    def test_discard_design_round_for_a_closed_ticket(self):
        self.mockups()
        self.status.write_text('closed')
        self.calls.write_text('')
        tip = self.git(self.tree, 'rev-parse', 'HEAD')
        stages = self.stages()
        self.assertEqual(stages[-1], ('prepare', 'design', 'allowed'))

        out = self.cli('retire', 'x-1', '--design-round', '--discard-design-branch')

        self.assertIn('ticket x-1: kept closed', out)
        self.assertFalse(self.tree.exists())
        self.assertFalse(self.git(self.repo, 'branch', '--list', 'feat/x-1-demo'))
        self.assertEqual(self.git(self.repo, 'rev-parse', 'refs/heads/archive/feat/x-1-demo'), tip)
        self.assertEqual(self.status.read_text(), 'closed')
        self.assertNotIn('docket update ', self.calls.read_text())
        self.assertNotIn('docket note ', self.calls.read_text())
        self.assertEqual(self.stages(), stages)

    def test_design_round_retire_leaves_the_stage_at_design(self):
        self.mockups()
        self.assertEqual(self.stages()[-1][1], 'design')
        self.cli('retire', 'x-1', '--design-round', '--discard-design-branch')
        self.assertEqual(self.stages()[-1][1], 'design')
        self.assertNotIn('- Scores:', (self.docs/'loop.md').read_text())


# FactoryStageTest reuses CloseoutTest's fixtures; run only its own tests.
for _name in [n for n in vars(CloseoutTest) if n.startswith('test_')]:
    setattr(FactoryStageTest, _name, None)
