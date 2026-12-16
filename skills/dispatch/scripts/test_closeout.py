import json
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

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
if tool == 'docket' and args == ['branch', '--json']:
    assert Path.cwd() == root/'demo'
    if 'BRANCHES' not in os.environ:
        print("error: unknown command 'branch'. Did you mean 'docket graph'?", file=sys.stderr)
        sys.exit(2)
    print(os.environ['BRANCHES'])
    sys.exit(0)
with (root/'calls').open('a') as f:
    print(tool, *args, file=f)
if tool == 'gh':
    if args == ['repo','view','--json','nameWithOwner','--jq','.nameWithOwner']:
        print('test/demo')
    elif args == ['repo','view','--json','url','--jq','.url']:
        print(os.getenv('GH_TARGET', 'https://github.com/demo/alpha'))
    elif args[:2] == ['pr','list']:
        print(os.getenv('PRS','[]'))
    elif args[:2] in (['pr','create'], ['pr','edit']):
        (root/'body').write_bytes(Path(args[args.index('--body-file')+1]).read_bytes())
        print(os.environ['URL'])
    elif args[:2] == ['pr','view']:
        if os.getenv('NO_PR'): sys.exit('no pull requests found for branch')
        print(json.dumps(dict(url=os.environ['URL'],state=os.getenv('STATE','MERGED'),
                              headRefName=args[2] if args[2].startswith('chore/x-1-records') else 'feat/demo',
                              isCrossRepository=bool(os.getenv('FORK')),baseRefName=os.getenv('PR_BASE','main'))))
    else: sys.exit(95)
elif tool == 'docket':
    if args == ['guard','paths','--json'] or args == ['pull','checkout',os.environ['URL'],'--json']:
        key = 'GUARD' if args[0] == 'guard' else 'CHECKOUT'
        if key not in os.environ:
            print('error: unknown command ' + args[1], file=sys.stderr)
            sys.exit(2)
        print(os.environ[key])
    elif args == ['pull','show',os.environ['URL'],'--json']:
        assert Path.cwd() == root/'demo'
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
    elif args == ['question','ls','--json']: print(os.environ['ANSWERS'])
    elif args == ['ready','--go','--json']: print('[{"id":"x-1","pickup":"unclaimed"}]')
    elif args == ['stalled','--json']: print(os.getenv('STALLED', '{"tickets":[],"skipped":[]}'))
    elif args == ['doc','show','loop','x-1','--json'] and ('DOCKET_PATH' not in os.environ or 'LEGACY_LOOP' in os.environ):
        if 'LOOP' in os.environ:
            print(os.environ['LOOP'])
        else:
            print('error: unknown command show', file=sys.stderr)
            sys.exit(2)
    elif 'DOCKET_PATH' in os.environ and args[0] in ('doc', 'check'):
        os.environ['PATH'] = os.environ['DOCKET_PATH']
        os.execvp('docket', ['docket', *args])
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
        print(json.dumps(dict(id=args[1], labels=labels, status=status, parent=os.getenv('EPIC'))))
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
    elif args[:2] == ['hold','--list']: print(os.getenv('HOLDS', '{}'))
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
        assert '--all' in args or ('--label' in args and not terms)
        for i, arg in enumerate(args):
            if arg == '--label':
                key, value = args[i+1].split('=', 1)
                terms = [t for t in terms if t.get('listed_labels', t.get('labels', {})).get(key) == value]
        for t in terms: t.pop('labels', None)
        print(json.dumps(dict(terminals=terms)))
    elif args[0] == 'run':
        path.write_text(os.environ['TERMS'])
        print('{"address":"t1"}')
    elif args[0] == 'get': print(json.dumps(next(t for t in terms if t['address']==args[1])))
    else:
        t = next(t for t in terms if t['address']==args[1])
        if args[0] == 'kill': t['state']='finished'
        elif args[0] == 'rm' and t['state']=='finished': terms.remove(t)
        else: sys.exit(98)
        path.write_text(json.dumps(terms))
'''


NONVISUAL = '## Design\nNone: nothing a user sees changes.\n'


class CloseoutTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.repo = self.root / 'demo'
        self.tree = self.root / 'build'
        self.remote = self.root / 'origin.git'
        self.answer = dict(kind='confirm', pull=URL, evidence=[URL], status='answered', answer='accept')
        self.env = dict(os.environ, HOME=str(self.root), XDG_CONFIG_HOME=str(self.root),
                        GIT_CONFIG_NOSYSTEM='1', PATH=f'{self.root}:/usr/bin:/bin',
                        URL=URL, ANSWERS=json.dumps([self.answer]))
        for name in ('docket', 'hc', 'devserve', 'gh'):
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

    def work_branch(self):
        self.env['BRANCHES'] = '{"work_branch":"work","default_branch":"main"}'
        self.git(self.repo, 'switch', '-qc', 'work')
        self.git(self.repo, 'commit', '-qm', 'integration', '--allow-empty')
        self.git(self.repo, 'push', '-q', 'origin', 'work')
        self.git(self.repo, 'switch', '-q', 'main')
        return self.git(self.repo, 'rev-parse', 'origin/work')

    def test_work_publish_retire(self):
        base = self.work_branch()
        main = self.git(self.repo, 'rev-parse', 'HEAD')
        self.assertIn(URL, self.publish())
        self.assertIn('gh pr create --base work', self.calls.read_text())
        self.assertEqual(self.git(self.remote, 'merge-base', 'feat/demo', 'work'), base)
        self.assertIn('into work', self.cli(*RETIRE, code=2))
        self.env['PR_BASE'] = 'work'
        self.git(self.remote, 'update-ref', 'refs/heads/work', 'feat/demo')
        self.git(self.tree, 'branch', '--unset-upstream')
        self.cli(*RETIRE)
        self.assertEqual(self.git(self.repo, 'rev-parse', 'HEAD'), main)
        self.assertFalse(self.tree.exists())

    def test_work_approved(self):
        self.approval_build()
        self.work_branch()
        self.assertIn('different base', self.cli('approved', 'x-1', code=2))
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
        self.assertFalse(self.git(self.remote, 'branch', '--list', 'feat/demo'))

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

    def test_design_publish_merges_work_and_adds_documents_once(self):
        base = self.work_branch()
        (self.tree/'code').write_text('new')
        _, head, body, _, _ = self.design_body(base)
        self.body.write_text(body)
        self.report.write_text('final report')
        self.assertIn(URL, self.publish())
        self.assertEqual(self.git(self.remote, 'rev-parse', 'feat/demo~2'), head)
        self.assertEqual(self.git(self.remote, 'rev-parse', 'feat/demo~1^2'), base)
        self.assertEqual(self.git(self.remote, 'show', 'feat/demo:builds/x-1/report.md'), 'final report')
        # Docket's window requires Captured to name the pull request's actual head.
        final = self.git(self.remote, 'rev-parse', 'feat/demo')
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
        self.assertEqual(self.git(self.remote, 'branch', '--list', 'feat/demo'), '')
        self.assertFalse((self.root/'body').exists())
        for reply, code in (('{"version":1,"complete":true,"gaps":[]}', '1'), ('', '0'),
                            ('{"version":2,"complete":true,"gaps":[]}', '0')):
            self.env.update(CHECK_BODY=reply, CHECK_BODY_EXIT=code)
            self.assertIn('docket pull check-body', self.publish(1))
        self.env.update(CHECK_BODY='{"version":1,"complete":true,"gaps":[]}', CHECK_BODY_EXIT='0')
        self.assertIn(URL, self.publish())
        final = self.git(self.remote, 'rev-parse', 'feat/demo')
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
        self.assertEqual(self.git(self.remote, 'rev-parse', 'feat/demo'), final)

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
        self.assertEqual(self.git(self.remote, 'rev-parse', 'feat/demo'), head)
        self.assertEqual((self.root/'body').read_text(), body)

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
                         ['builds/x-1/pr.md', 'builds/x-1/report.md', 'code'])
        self.assertEqual(self.git(self.remote, 'show', 'feat/demo:code'), 'new')
        self.assertIn('Co-Authored-By:', self.git(self.remote, 'log', '-1', '--format=%B', 'feat/demo'))
        self.assertEqual(self.calls.read_text().count('gh pr create'), 1)
        self.assertEqual((self.root/'body').read_bytes(), self.body.read_bytes())
        self.assertTrue((self.tree/'.pi/log').exists())
        self.assertTrue(nested.exists())
        self.assertFalse(any(line.startswith('docket ') and not line.startswith(('docket doc path ', 'docket doc show loop ',
                                                                 'docket guard paths --json'))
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
                         'chore(x-1): merge main into feat/demo')

    def test_corrected_body(self):
        self.prepare('--self')
        self.cli(*PUBLISH, '--gate', 'true')
        self.calls.write_text('')
        pr = dict(url=URL, baseRefName='main', body=self.body.read_text())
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
        self.env['PRS'] = json.dumps([dict(url=URL, baseRefName='main')])
        self.body.write_text(self.body.read_text().replace('Demo', 'Corrected'))
        self.cli(*PUBLISH, '--gate', 'false', code=1)
        self.cli(*PUBLISH, '--gate', 'true')
        self.assertEqual((self.root/'body').read_bytes(), self.body.read_bytes())

    def test_existing_pr(self):
        self.env['PRS'] = json.dumps([dict(url=URL, baseRefName='main')])
        self.assertIn(URL, self.publish())
        self.assertNotIn('create', self.calls.read_text())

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
                             '--branch', 'feat/demo', *args)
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
        brief = Path(self.launch('prepare', 'x-1', '--name', 'build', '--branch', 'feat/demo'))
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
        self.assertNotIn('hc ', self.calls.read_text())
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
        self.cli(*PUBLISH, '--gate', 'test ! -e builds/x-1/report.md')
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
        self.cli(*PUBLISH, '--gate', 'test ! -e builds/x-1/report.md')
        self.assertEqual(self.git(self.remote, 'show', 'feat/demo:builds/x-1/report-r2.md'), 'verified')
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        self.cli(*RETIRE)
        self.assertFalse(self.tree.exists())
        next_brief = self.launch('prepare', 'x-1', '--name', 'another', '--branch', 'feat/another')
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
        second = Path(self.launch('prepare', 'x-1', '--name', 'build', '--branch', 'feat/demo'))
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
                         ['brief-r2.md', 'brief.md', 'loop.md', 'pr.md', 'report-r2.md', 'report.md'])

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

    def test_keep_step(self):
        out = self.cli(*KEEP, '--step', 'Run demo; see green', '--copy', 'demo', '--then', 'Ship')
        self.assertIn('x-s-123', out)
        calls = self.calls.read_text()
        self.assertIn('docket step create Run demo; see green --ticket x-1 --then Ship --copy demo --json', calls)
        self.assertNotIn('docket hold x-1', calls)
        self.assertIn('docket note x-1 needs review', calls)
        self.assertIn('open, waiting on the owner (x-s-123)', out)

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

    def test_no_gate(self):
        self.assertIn('gate', self.cli(*PUBLISH, code=2))

    def test_quiet_steps(self):
        self.prepare('--self')
        out = self.cli(*PUBLISH, '--gate', 'echo noise; echo warning >&2')
        self.assertEqual(list(self.docs.glob('gate-fail-*.log')), [])
        self.assertEqual(out.splitlines(), [
            'check_publish x-1: ok', 'merge main: ok', 'documents x-1: ok',
            'gates feat/demo: ok', 'push feat/demo: ok', 'pull_request feat/demo: ok',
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

    def test_gate_failure(self):
        out = self.cli(*PUBLISH, '--gate', 'true', '--gate', 'false', code=1)
        self.assertIn('completed', out)
        self.assertNotIn('feat/demo', self.git(self.remote, 'branch'))
        self.publish()

    def approval_build(self):
        self.use_real_documents()
        brief = Path(self.prepare())
        brief.write_text(NONVISUAL)
        self.launch('start', 'x-1')
        self.pr = dict(url=PULL, state='OPEN', headRefOid=HEAD, headRefName='feat/demo', baseRefName='main')
        self.env.update(PRS=json.dumps([self.pr]), URL=PULL, ANSWERS='[]', RECORD=RECORD)
        # Keep ls-remote on the local bare repo, but advertise a GitHub origin.
        git = self.root / 'git'
        git.write_text('''#!/bin/sh
if [ "$*" = 'remote get-url --all origin' ]; then
    echo "${ORIGIN-git@github.com:demo/alpha.git}"
else
    exec /usr/bin/git "$@"
fi
''')
        git.chmod(0o755)
        self.calls.write_text('')

    def test_approved(self):
        self.approval_build()
        old = dict(self.pr, state='MERGED', url=URL+'0')
        self.env['PRS'] = json.dumps([old, self.pr])
        self.assertEqual(self.cli('approved', 'x-1'),
                         f'approved {PULL}\ngh pr merge 7 --merge --match-head-commit {HEAD}\n')
        calls = self.calls.read_text()
        self.assertIn(f'docket pull show {PULL} --json', calls)
        self.assertNotIn('question ls', calls)
        self.assertNotIn('gh pr merge', calls)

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
        self.env.update(ORIGIN='not parsed', CHECKOUT=json.dumps(dict(checkout=str(self.repo), reason='tracked')))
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
        self.assertEqual(self.cli('approved', '--pull', PULL),
                         f'approved {PULL}\ngh pr merge 7 --merge --match-head-commit {HEAD}\n')
        self.env['RECORD'] = RECORD + ' garbage'
        self.assertIn('press Approve', self.cli('approved', '--pull', PULL, code=2))
        for url in (PULL+'/', PULL+'?x', PULL[:-1]+'07', PULL.replace('https:', 'http:')):
            self.assertIn('invalid pull', self.cli('approved', '--pull', url, code=2))
        self.assertNotIn('gh pr', self.calls.read_text())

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

    def test_finished_scratch(self):
        labels = dict(ticket='x-1', scratch='1')
        self.terminals[1]['labels'] = labels  # also a child: remove only once
        self.terminals.extend(dict(address=t, state='finished', labels=labels) for t in ('t3', 't4'))
        self.terms.write_text(json.dumps(self.terminals))
        out = self.cli(*RETIRE)
        self.assertEqual(json.loads(self.terms.read_text()), [])
        self.assertIn('remove_terminals t1: ok removed t2 t1 t3 t4', out.splitlines())

    def test_live_scratch_refuses_before_removal(self):
        self.terminals.append(dict(address='t3', state='live', labels=dict(ticket='x-1', scratch='1')))
        self.terms.write_text(json.dumps(self.terminals))
        self.assertIn('live scratch terminal t3', self.cli(*RETIRE, code=2))
        self.assertEqual(json.loads(self.terms.read_text()), self.terminals)
        self.assertNotIn('hc rm', self.calls.read_text())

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
