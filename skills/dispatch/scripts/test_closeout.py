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
FOOTER = '🤖 Generated with [Claude Code](https://claude.com/claude-code)'
PUBLISH = ('publish', 'x-1', '--title', 'Demo')
RETIRE = ('retire', 'x-1', '--close', 'verified')
RECORDS = ('records', '--ticket', 'x-1', '--title', 'Records')

FAKE = '''
import json, os, sys
from pathlib import Path
root = Path.home()
tool = Path(sys.argv[0]).name
args = sys.argv[1:]
with (root/'calls').open('a') as f:
    print(tool, *args, file=f)
if tool == 'gh':
    if args[:2] == ['pr','list']:
        print(os.getenv('PRS','[]'))
    elif args[:2] in (['pr','create'], ['pr','edit']):
        (root/'body').write_bytes(Path(args[args.index('--body-file')+1]).read_bytes())
        print(os.environ['URL'])
    elif args[:2] == ['pr','view']:
        print(json.dumps(dict(url=os.environ['URL'],state=os.getenv('STATE','MERGED'),
                              headRefName='feat/demo',baseRefName='main')))
    else: sys.exit(95)
elif tool == 'docket':
    if args == ['question','ls','--json']: print(os.environ['ANSWERS'])
    elif args == ['ready','--go','--json']: print('[{"id":"x-1","pickup":"unclaimed"}]')
    elif 'DOCKET_PATH' in os.environ and args[0] in ('doc', 'check'):
        os.environ['PATH'] = os.environ['DOCKET_PATH']
        os.execvp('docket', ['docket', *args])
    elif args[:2] == ['doc', 'path']:
        docs = Path.cwd()/'builds'/args[3]
        suffix = '-r2' if '--next' in args and args[2] in ('brief','report') and (docs/'report.md').exists() else ''
        print(docs/(args[2]+suffix+'.md'))
    elif args[0] == 'capacity': print('{"running":0,"next":["x-1"]}')
    elif args[0] == 'show':
        status = (root/'status').read_text() if args[1]=='x-1' else 'in_progress'
        print(json.dumps(dict(status=status)))
    elif args[0] == 'close':
        (root/'status').write_text('closed')
        print('{"status":"closed"}')
    elif args[0] == 'update': (root/'status').write_text(args[-1])
    elif args[:2] == ['hold','--list']: print('{}')
    elif args[0] not in ('hold','check'): sys.exit(96)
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


class CloseoutTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.repo = self.root / 'demo'
        self.tree = self.root / 'build'
        self.remote = self.root / 'origin.git'
        self.answer = dict(kind='confirm', pull=URL, status='answered', answer='accept')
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
        p = subprocess.run([sys.executable, SCRIPT, *args], cwd=self.repo, env=self.env,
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

    def test_publish(self):
        (self.tree/'.pi').mkdir()
        (self.tree/'.pi/log').touch()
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
        self.assertFalse(any(line.startswith('docket ') and not line.startswith('docket doc path ')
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
        brief.write_text(re.sub('<<FILL: .*?>>', 'done', brief.read_text()))
        self.launch('start', 'x-1')
        self.assertIn(URL, self.publish())
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        self.cli(*RETIRE)
        self.assertEqual(self.status.read_text(), 'closed')
        self.assertIn('docket close x-2 --reason verified', self.calls.read_text())

    def use_real_documents(self):
        self.env['DOCKET_PATH'] = os.environ['PATH']
        subprocess.check_output(['docket', 'init', '--prefix', 'x'], cwd=self.repo)
        subprocess.check_output(['docket', 'new', 'Fixture'], cwd=self.repo)
        self.git(self.repo, 'add', 'docket.toml', 'tickets')
        self.git(self.repo, 'commit', '-qm', 'init docket')
        self.git(self.repo, 'push', '-q', 'origin', 'main')

    def test_fix_round(self):
        self.use_real_documents()
        brief = Path(self.prepare())
        brief.write_text('ready')
        self.launch('start', 'x-1')
        self.report.write_text('obsolete')
        corrected = self.docs/'report-r2.md'
        corrected.write_text('verified')
        loop = self.docs/'loop.md'
        with loop.open('a') as record:
            record.write(f'- Report: {corrected}\n')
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
        self.assertEqual(brief.read_text(), 'ready')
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
        brief.write_text('ready')
        self.launch('start', 'x-1')
        self.report.write_text('first')
        self.publish()
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        self.cli(*RETIRE)
        second = Path(self.launch('prepare', 'x-1', '--name', 'build', '--branch', 'feat/demo'))
        second.write_text('ready again')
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
        self.launch('prepare', 'x-1', '--self', '--name', 'third', '--branch', 'docs/third')
        self.assertIn('Author: coordinator', (self.docs/'loop.md').read_text())
        self.assertEqual(self.report.read_text(), 'first')
        self.assertEqual(sorted(p.name for p in self.docs.iterdir()),
                         ['brief-r2.md', 'brief.md', 'loop.md', 'pr.md', 'report-r2.md', 'report.md'])

    def test_self_keep_all_after_preview_failure(self):
        self.prepare('--self', '--also', 'x-2')
        self.env['FAIL_PREVIEW'] = '1'
        out = self.cli('retire', 'x-1', '--keep', 'more work', code=1)
        self.assertNotIn('remove_terminals', out)
        for ticket in ('x-1', 'x-2'):
            self.assertIn(f'docket hold {ticket} --reason more work', self.calls.read_text())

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

    def test_gate_failure(self):
        out = self.cli(*PUBLISH, '--gate', 'true', '--gate', 'false', code=1)
        self.assertIn('completed', out)
        self.assertNotIn('feat/demo', self.git(self.remote, 'branch'))
        self.publish()

    def approval_build(self):
        self.use_real_documents()
        brief = Path(self.prepare())
        brief.write_text('ready')
        self.launch('start', 'x-1')
        self.pr = dict(url=URL, state='OPEN', headRefName='feat/demo', baseRefName='main')
        self.env['PRS'] = json.dumps([self.pr])
        self.calls.write_text('')

    def test_approved(self):
        self.approval_build()
        old = dict(self.pr, state='MERGED', url=URL+'0')
        self.env['PRS'] = json.dumps([old, self.pr])
        self.assertEqual(self.cli('approved', 'x-1'), f'approved {URL}\ngh pr merge 1 --merge\n')
        self.assertNotIn('gh pr merge', self.calls.read_text())

    def test_approved_refusals(self):
        self.approval_build()
        for answers, reason in [([], 'no answer'), ([dict(self.answer, status='open')], 'no answer'),
                                ([dict(self.answer, answer='decline')], 'declined'),
                                ([dict(self.answer, pull=URL+'0')], 'wrong URL')]:
            with self.subTest(reason=reason, answers=answers):
                self.env['ANSWERS'] = json.dumps(answers)
                error = self.cli('approved', 'x-1', '--approved-in-chat', code=2)
                self.assertIn(reason, error)
                self.assertNotIn('gh pr merge', error)

    def test_approved_pr_state(self):
        self.approval_build()
        self.env['PRS'] = '[]'
        self.assertIn('no pull request', self.cli('approved', 'x-1', code=2))
        self.env.update(PRS=json.dumps([dict(self.pr, state='MERGED')]), ANSWERS='[]')
        self.assertEqual(self.cli('approved', 'x-1'), f'already merged {URL}\n')

    def test_approved_chat(self):
        self.approval_build()
        self.config.write_text('repos = []')
        self.assertIn('--approved-in-chat', self.cli('approved', 'x-1', code=2))
        self.assertEqual(self.cli('approved', 'x-1', '--approved-in-chat'),
                         f'approved {URL}\ngh pr merge 1 --merge\n')
        self.assertNotIn('question ls', self.calls.read_text())

    def test_unmerged(self):
        self.env['STATE'] = 'OPEN'
        self.assertIn('MERGED', self.cli(*RETIRE, code=2))

    def test_approval(self):
        for answers in ([], [dict(self.answer, pull=URL+'0')], [dict(self.answer, answer='decline')],
                        [dict(self.answer, status='open')], [dict(self.answer, kind='choice')]):
            with self.subTest(answers=answers):
                self.env['ANSWERS'] = json.dumps(answers)
                self.assertIn('accept', self.cli(*RETIRE, '--approved-in-chat', code=2))

    def test_chat_and_hold(self):
        self.config.write_text('repos = []')
        self.assertIn('--approved-in-chat', self.cli(*RETIRE, code=2))
        self.cli('retire', 'x-1', '--keep', 'needs review', '--approved-in-chat')
        self.assertEqual(self.status.read_text(), 'open')
        self.assertIn('docket hold x-1 --reason needs review', self.calls.read_text())
        self.assertNotIn('question ls', self.calls.read_text())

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

    def test_retire(self):
        (self.tree/'.pi').mkdir()
        (self.tree/'.pi/log').touch()
        self.publish()
        self.git(self.tree, 'push', '-q', 'origin', 'HEAD:main')
        out = self.cli(*RETIRE)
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
