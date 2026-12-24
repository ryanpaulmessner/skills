import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from uuid import UUID

SESSION = 'ba384330-39d1-4d86-a514-955f0ba36851'

SCRIPT = Path(__file__).resolve().with_name('coordinator-start')
# Herdr's own environment may carry a build's harness choice; claude and pi launches clear it.
CLEAR = ['/usr/bin/env', '-u', 'COORDINATOR_HARNESS']


class CoordinatorStartTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.repo = self.root / 'demo'
        subprocess.run(['git', 'init', '-q', self.repo], check=True)
        self.entry = SCRIPT
        (self.root / 'dirname').symlink_to(shutil.which('dirname'))
        (self.root / 'python3').symlink_to(sys.executable)
        self.log = self.root / 'calls'
        self.log.touch()
        self.finished = dict(state='finished', address='t4', cwd=str(self.repo),
                             finished_ms=1700000000000, reason='killed', exit_code=129,
                             labels={'session': SESSION})
        self.docket = '{}'
        (self.root / 'git').symlink_to(shutil.which('git'))
        for name in ('hc', 'herdr-app', 'docket'):
            stub = self.root / name
            stub.write_text(f'#!{sys.executable}\n' + '''
import json, os, re, sys
from pathlib import Path
name = Path(sys.argv[0]).name
args = sys.argv[1:]
with open(os.environ['LOG'], 'a') as log:
    print(json.dumps([name, *args]), file=log)
if name == 'docket' and args[0] == 'show' and args[2:] == ['--json']:
    if args[1] == 'demo-missing': sys.exit('unknown ticket')
    print(json.dumps(dict(id=args[1], status='closed' if args[1]=='demo-closed' else 'open', type='task' if args[1]=='demo-task' else 'epic',
                          parent='demo-a' if args[1]=='demo-child' else None)))
elif name == 'docket' and args == ['coordinator', '--json']:
    print(os.environ['DOCKET_REPLY'])
elif name == 'hc' and args == ['--version']:
    print(os.environ['HC_VERSION'])
elif name == 'hc' and args == ['ls', '--json']:
    print(os.environ['LIST'])
elif name == 'hc' and args[0] == 'get':
    if os.getenv('BLOCK_GET'):
        import signal
        signal.alarm(12)
        signal.pause()
    launched = Path(os.environ['LOG']).with_name('launched')
    records = json.loads(launched.read_text()) if launched.exists() else {}
    if args[1] in records:
        row = records[args[1]]
    else:
        row = next(t for t in json.loads(os.environ['LIST'])['terminals'] if t['address'] == args[1])
    if row.get('role') != 'shell':
        row.setdefault('labels', {}).setdefault('role', row.get('role', 'coordinator'))
    if row['state'] == 'live':
        row.setdefault('status', {'app': 'claude-code', 'state': 'idle'})
        row.setdefault('foreground', {'name': 'claude'})
        row.update(json.loads(os.environ['VERIFY']))
    print(json.dumps(row))
elif name == 'hc' and args[0] in ('label', 'kill'):
    print('{}')
elif name == 'hc' and args[0] == 'read':
    row = next(t for t in json.loads(os.environ['LIST'])['terminals'] if t['address'] == args[1])
    print(json.dumps({'complete': True, 'text': row['screen']}))
elif name == 'hc' and args[0] == 'exec':
    if os.environ['HELP'] == 'error':
        sys.exit(1)
    print(os.environ['HELP'])
elif name == 'hc' and args[0] == 'ls' and '--label' in args:
    role = args[args.index('--label') + 1].removeprefix('role=')
    if os.environ['LIST'] == 'error':
        sys.exit('hc unavailable')
    listing = json.loads(os.environ['LIST'])
    launched = Path(os.environ['LOG']).with_name('launched')
    if launched.exists():
        listing['terminals'].extend(json.loads(launched.read_text()).values())
    listing['terminals'] = [t for t in listing['terminals']
                            if not isinstance(t, dict) or t.get('role', 'coordinator') == role]
    if '--all' not in args:
        listing['terminals'] = [t for t in listing['terminals'] if not t or t['state'] == 'live']
    print(json.dumps(listing))
elif name == 'hc' and args[0] == 'run':
    if os.environ['RUN_ERROR']:
        sys.exit('launch failed' if os.environ['RUN_ERROR'] == '1' else os.environ['RUN_ERROR'])
    term_name = args[args.index('--name') + 1]
    if not re.fullmatch(r'[a-z0-9][a-z0-9._-]{0,31}', term_name):
        print(f'bad name "{term_name}"', file=sys.stderr)
        sys.exit(6)
    labels = dict(args[i+1].split('=', 1) for i, arg in enumerate(args) if arg == '--label')
    launched = Path(os.environ['LOG']).with_name('launched')
    records = json.loads(launched.read_text()) if launched.exists() else {}
    occupied = {t['address'] for t in json.loads(os.environ['LIST'])['terminals']}
    number = 9
    while 't' + str(number) in occupied or 't' + str(number) in records:
        number += 1
    address = 't' + str(number)
    records[address] = dict(address=address, state='live', cwd=args[args.index('--cwd') + 1],
                            role=labels['role'], labels=labels, name=args[args.index('--name') + 1])
    launched.write_text(json.dumps(records))
    print(json.dumps({'address': address, 'state': 'live'}))
elif name == 'herdr-app' and os.environ['APP'] == 'off':
    print('app unavailable', file=sys.stderr)
    sys.exit('connection refused')
elif name == 'herdr-app' and args == ['ls']:
    layout = json.loads(os.environ['LAYOUT'])
    launched = Path(os.environ['LOG']).with_name('launched')
    records = json.loads(launched.read_text()) if launched.exists() else {}
    for t in [*json.loads(os.environ['LIST'])['terminals'], *records.values()]:
        space = t.get('labels', {}).get('herdr.space')
        if space and t['state'] == 'live':
            tab = {'id': 'tab-' + t['address'], 'terminals': [{'terminal': t['address']}]}
            if os.environ['APP'].startswith('split') and t['role'] == 'owner-chat':
                app = 'pi' if os.environ['APP'] == 'split-agent' else None
                tab['terminals'].insert(0, {'terminal': 't99', 'app': app})
            layout['spaces'].append({'id': space, 'name': space, 'tabs': [tab]})
    print(json.dumps(layout))
elif name == 'herdr-app' and args[:2] == ['do', 'tab.rename']:
    if os.environ['APP'] == 'reject-rename':
        sys.exit('rename refused')
    print('{}')
elif name == 'herdr-app' and args[:2] == ['do', 'agent.focus']:
    if os.environ['APP'] == 'reject':
        print(json.dumps({'error': 'focus refused'}, indent=2))
        sys.exit(1)
    print('{}')
else:
    sys.exit(2)
''')
            stub.chmod(0o755)

    def launch(self, *args, listing='{"terminals":[]}', app='on', caller=None,
               help_text='  --session-id <uuid>', verify=None, run_error='', concurrent=False,
               hc_version='hc 0.1.23', spaces=None):
        (self.root / 'launched').unlink(missing_ok=True)
        spaces = spaces or [
            {'id': 'sp1', 'name': 'demo', 'tabs': [{'terminals': [{'terminal': 't1'}]}]},
            {'id': 'sp2', 'name': 'other', 'tabs': [{'terminals': [{'terminal': 't2'}]}]},
            {'id': 'sp3', 'name': 'demo', 'tabs': [{'terminals': [{'terminal': 't3'}]}]},
        ]
        env = dict(os.environ, PATH=str(self.root), DOCKET_REPLY=self.docket,
                   HOME=str(self.root), HELP=help_text, TZ='UTC',
                   VERIFY=json.dumps(verify or {}), RUN_ERROR=run_error,
                   LIST=listing, LOG=str(self.log), APP=app, LAYOUT=json.dumps({'spaces': spaces}),
                   HC_VERSION=hc_version)
        env.pop('HC_TERMINAL_ID', None)
        if caller:
            env['HC_TERMINAL_ID'] = caller
        self.log.write_text('')
        cmd = [self.entry, *args]
        if concurrent:
            other = subprocess.Popen(cmd, cwd=self.repo, env=env, stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE, text=True)
        result = subprocess.run(cmd, cwd=self.repo, env=env, capture_output=True, text=True,
                                timeout=10 if '--issue' in args else None)
        if concurrent:
            out, err = other.communicate(timeout=10)
            self.assertEqual(other.returncode, 0, err)
            self.assertEqual(out, result.stdout)
        self.calls = [json.loads(line) for line in self.log.read_text().splitlines()]
        if '--headless' in args:
            for call in self.calls:
                if call[0] == 'herdr-app':
                    self.assertIn('--pair', args)
                    self.assertIn(call[1:3], [['ls'], ['do', 'tab.rename']])
        if '--expect' in args and '--pair' not in args:
            self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        return result

    def after(self, *rows, args=(), **kwargs):
        result = self.launch(*args, listing=json.dumps({'terminals': rows}), **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        return result.stdout, run

    def assert_resume(self, run):
        self.assertEqual(run[run.index('--') + 1:-1], CLEAR + ['claude', '--resume', SESSION])
        self.assertRegex(run[-1], r'closed.*resumed.*new terminal.*\$HC_TERMINAL_ID.*dispatch/recovery\.md'
                         r'.*docket ready --go --json.*go-state\.py.*find your builds.*each live build.*new address')

    def test_untested_hc_warns_once_without_refusing_coordinator_start(self):
        result = self.launch('--headless', '--json', hc_version='hc 0.1.24')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {'address': 't9'})
        self.assertEqual(len(result.stderr.splitlines()), 1, result.stderr)
        self.assertIn('untested hc 0.1.24', result.stderr)
        self.assertIn(f'python3 {SCRIPT.with_name("hc-contract.py")}', result.stderr)

    def test_pinned_hc_starts_coordinator_without_warning(self):
        result = self.launch('--headless', '--json', hc_version='hc 0.1.23')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, '')

    def test_issue_start_and_reuse(self):
        coord = self.live('coordinator', 't4')
        other = self.live('issue-chat', 't5')
        other['labels']['ticket'] = 'demo-other'
        args = ('--issue', 'demo-task', '--headless', '--json', '--chat-agent', 'pi', '--chat-model', 'm')
        out, run = self.after(coord, other, args=args, concurrent=True)
        self.assertEqual(json.loads(out), {'chat': dict(address='t9', role='issue-chat', ticket='demo-task')})
        self.assertIn('herdr.space=custom', run)
        self.assertIn('ticket=demo-task', run)
        self.assertIn('role=issue-chat', run)
        self.assertEqual(run[run.index('--')+1:][:6], CLEAR + ['pi', '--model', 'm'])
        for word in ('demo-task', 'issue-chat.md', 'docket', 'notes', 'questions', 'steps', 'pull requests', 'build documents'):
            self.assertIn(word, run[-1])
        self.assertNotIn('demo-other', run[-1])
        listing = json.dumps({'terminals': list(json.loads((self.root/'launched').read_text()).values())})
        self.assertEqual(self.launch(*args, listing=listing).stdout, out)
        self.assertFalse(any('run' in c for c in self.calls))
        result = self.launch('--issue', 'demo-task', '--focus', listing=listing)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(any('run' in c for c in self.calls))
        self.assertIn(['herdr-app', 'do', 'agent.focus', '--terminal', 't9'], self.calls)
        self.assertIn(['herdr-app', 'do', 'tab.rename', '--id', 'tab-t9', '--name', 'chat demo-task'], self.calls)

    def test_issue_local_repo_only(self):
        remote = self.live('issue-chat', 'far/t1')
        remote['labels']['ticket'] = 'demo-task'
        scoped = self.live('coordinator', 't2')
        scoped['labels']['scope'] = 'demo-epic'
        _, run = self.after(remote, scoped, args=('--issue', 'demo-task', '--focus'))
        self.assertIn('herdr.space=demo', run)

    def test_issue_docket_wire_contract(self):
        args = (str(self.repo), '--issue', 'demo-task', '--headless', '--json')
        result = self.launch(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, '')
        self.assertEqual(result.stdout.rstrip(), '{"chat":{"address":"t9","role":"issue-chat","ticket":"demo-task"}}')
        self.assertLessEqual(len(result.stdout.encode()), 4096)
        row = json.loads((self.root / 'launched').read_text())['t9']
        self.assertEqual((row['state'], row['cwd']), ('live', str(self.repo)))
        self.assertEqual(row['labels']['role'], 'issue-chat')
        self.assertEqual(row['labels']['ticket'], 'demo-task')
        self.assertEqual(row['labels']['herdr.space'], 'demo')
        self.assertNotIn('scratch', row['labels'])
        runs = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(len(runs), 1)
        self.assertIn('--bg', runs[0])
        self.assertEqual(self.calls[-1], ['hc', 'get', 't9', '--json'])
        self.assertFalse(any(c[1] in ('send', 'interrupt', 'wait', 'read') for c in self.calls))

    def test_issue_rejects_oversized_reply(self):
        result = self.launch('--issue', 'demo-' + 'x' * 4096, '--headless', '--json')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, '')
        self.assertIn('reply too large', result.stderr)
        self.assertLessEqual(len(result.stderr.encode()), 4096)

    def test_issue_rejects_unverified_launch(self):
        labels = {'role': 'issue-chat', 'ticket': 'demo-task', 'herdr.space': 'demo'}
        for change in [dict(state='finished'), dict(cwd=str(self.root)), dict(address='far/t9'),
                       dict(labels=dict(labels, scratch='1')), dict(labels=dict(labels, ticket='other')),
                       dict(labels=dict(labels, role='owner-chat')), dict(labels=dict(labels, **{'herdr.space': ''}))]:
            with self.subTest(change=change):
                result = self.launch('--issue', 'demo-task', '--headless', '--json', verify=change)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, '')

    def test_issue_deadline_includes_lock(self):
        lock = os.open(self.repo, os.O_RDONLY)
        try:
            fcntl.flock(lock, fcntl.LOCK_EX)
            result = self.launch('--issue', 'demo-task', '--headless', '--json')
        finally:
            os.close(lock)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, '')
        self.assertIn('timed out', result.stderr)
        self.assertEqual(len(result.stderr.splitlines()), 1)
        self.assertFalse(any('run' in c for c in self.calls))

    def test_issue_deadline_after_run_reports_address(self):
        from unittest.mock import patch
        with patch.dict(os.environ, BLOCK_GET='1'):
            result = self.launch('--issue', 'demo-task', '--headless', '--json')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, '')
        self.assertIn('timed out', result.stderr)
        self.assertIn('t9', result.stderr)
        self.assertEqual(len(result.stderr.splitlines()), 1)
        row = json.loads((self.root / 'launched').read_text())['t9']
        self.assertEqual((row['role'], row['labels']['ticket']), ('issue-chat', 'demo-task'))

    def test_issue_headless_failure_does_not_print_prompt(self):
        result = self.launch('--issue', 'demo-task', '--headless', '--json', run_error='launch failed ' + 'x' * 6000)
        self.assertNotEqual(result.returncode, 0)
        self.assertLessEqual(len(result.stderr.encode()), 4096)
        self.assertEqual(result.stdout, '')
        self.assertIn('launch failed', result.stderr)
        self.assertNotIn('issue-chat.md', result.stderr)

    def test_issue_refusals(self):
        for flags in [('--pair',), ('--global',), ('--scope', 'demo-a'), ('--expect', 't1', '--focus'),
                      ('--agent', 'pi'), ('--model', 'test'), ('--fresh',), ('--unsupported',),
                      ('--resume-from', 't1', '--headless', '--json')]:
            self.assertEqual(self.launch('--issue', 'demo-task', *flags).returncode, 2)
            self.assertFalse(any('run' in c for c in self.calls))
        for key in ('demo-closed', 'demo-missing', 'bad id'):
            self.assertNotEqual(self.launch('--issue', key, '--headless', '--json').returncode, 0)
            self.assertFalse(any('run' in c for c in self.calls))

    def test_pair_starts_together_then_focuses_only_chat(self):
        result = self.launch('--pair', caller='t3')
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = json.loads((self.root / 'launched').read_text())
        self.assertEqual([(r['name'], r['labels']['role'], r['labels']['herdr.space'])
                          for r in rows.values()], [('demo', 'coordinator', 'sp3'),
                                                   ('demo-chat', 'owner-chat', 'sp3')])
        self.assertEqual([c[-1] for c in self.calls if 'agent.focus' in c], ['t10'])
        result = self.launch('--pair', listing=json.dumps({'terminals': list(rows.values())}))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(any('run' in c for c in self.calls))
        self.assertEqual([c[-1] for c in self.calls if 'agent.focus' in c], ['t10'])

    def live(self, role, address, space='custom'):
        return dict(state='live', address=address, cwd=str(self.repo), role=role,
                    labels={'role': role, 'herdr.space': space})

    def test_pair_focus_expected_coordinator_starts_then_reuses_chat(self):
        args = ('--pair', '--focus', '--expect', 't4')
        rows = [self.live('coordinator', 't4')]
        for first in (True, False):
            result = self.launch(*args, listing=json.dumps({'terminals': rows}))
            self.assertEqual(result.returncode, 0, result.stderr)
            runs = [c for c in self.calls if 'run' in c]
            if first:
                run, = runs
                self.assertIn('role=owner-chat', run)
                self.assertIn('herdr.space=custom', run)
                rows.append(self.live('owner-chat', 't9'))
            else:
                self.assertFalse(runs)
            self.assertEqual([c[-1] for c in self.calls if 'agent.focus' in c], ['t9'])
            self.assertEqual([c[3:] for c in self.calls if 'tab.rename' in c], [
                ['--id', 'tab-t4', '--name', 'coordinator'],
                ['--id', 'tab-t9', '--name', 'chat']])

    def test_pair_expect_refuses_wrong_or_duplicate_coordinator(self):
        for rows in ([self.live('coordinator', 't5')],
                     [self.live('coordinator', 't4'), self.live('coordinator', 't5')]):
            result = self.launch('--pair', '--focus', '--expect', 't4',
                                 listing=json.dumps({'terminals': rows}))
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertFalse(any('run' in c or 'do' in c for c in self.calls))

    def test_pair_names_chat_beside_plain_shell(self):
        shell = dict(address='t99', state='live', role='shell', labels={'where': 'demo / 2'})
        result = self.launch('--pair', app='split', listing=json.dumps({'terminals': [shell]}))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(['herdr-app', 'do', 'tab.rename', '--id', 'tab-t10', '--name', 'chat'], self.calls)

    def test_pair_skips_chat_beside_agent_or_unknown_terminal(self):
        for app, labels in [('split-agent', {}), ('split', {'role': 'build'}),
                            ('split', {'ticket': 'sk-1'}), ('split', None)]:
            with self.subTest(app=app, labels=labels):
                rows = [] if labels is None else [dict(address='t99', state='live', role='other', labels=labels)]
                result = self.launch('--pair', app=app, listing=json.dumps({'terminals': rows}))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual([c[-1] for c in self.calls if 'tab.rename' in c], ['coordinator'])

    def test_pair_tab_names_best_effort(self):
        for app, names in [('reject-rename', ['coordinator', 'chat']), ('off', [])]:
            result = self.launch('--pair', app=app)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual([c[-1] for c in self.calls if 'tab.rename' in c], names)
            self.assertEqual(result.stderr, 'herdr-app unavailable; running in the background\n'
                             if app == 'off' else '')

    def test_pair_refuses_duplicate_or_unverified_roles_before_start(self):
        for role in ('owner-chat', 'coordinator'):
            row = self.live(role, 't2')
            for rows in ([row, self.live(role, 't3')], [dict(row, labels={'role': 'build'})],
                         [row, self.live('coordinator' if role == 'owner-chat' else 'owner-chat',
                                         't3', 'different')]):
                with self.subTest(rows=rows):
                    result = self.launch('--pair', listing=json.dumps({'terminals': rows}))
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertFalse(any('run' in c or 'agent.focus' in c for c in self.calls))

    def test_pair_resumes_only_local_chat_in_live_coordinator_space(self):
        chat = dict(self.finished, role='owner-chat', labels={'role': 'owner-chat', 'session': SESSION})
        out, run = self.after(self.live('coordinator', 't1'), self.live('owner-chat', 'host/t5'),
                              dict(self.live('owner-chat', 't6'), cwd=str(self.root)), chat,
                              args=('--pair',), caller='t3')
        self.assertIn('herdr.space=custom', run)
        self.assertIn('demo-chat: resumed t4', out)
        self.assertEqual(run[run.index('--') + 1:-1], CLEAR + ['claude', '--resume', SESSION])
        self.assertIn('dispatch/chat.md', run[-1])
        self.assertNotIn('dispatch/recovery.md', run[-1])

    def test_owner_chat_reports_failed_reads_as_unknown(self):
        chat = (SCRIPT.parent.parent / 'chat.md').read_text()
        rule = next(line for line in chat.splitlines() if line.startswith('- **Answer from records.**'))
        self.assertIn('fails or says unavailable', rule)
        self.assertIn('unknown', rule)
        self.assertIn('which read failed and why', rule)
        self.assertIn('never report it as a no', rule)

    def test_pair_refuses_changed_role_in_finished_record(self):
        chat = dict(self.finished, role='owner-chat', labels={'role': 'coordinator', 'session': SESSION})
        rows = [self.live('coordinator', 't1'), chat]
        result = self.launch('--pair', listing=json.dumps({'terminals': rows}))
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertFalse(any('run' in c for c in self.calls))

    def test_pair_replaces_coordinator_and_focuses_surviving_chat(self):
        _, run = self.after(self.live('owner-chat', 't9'), args=('--pair', '--agent', 'pi'))
        self.assertIn('herdr.space=custom', run)
        self.assertIn('role=coordinator', run)
        self.assertEqual(self.non_codex_command(run)[0], 'pi')
        self.assertEqual([c[-1] for c in self.calls if 'agent.focus' in c], ['t9'])

    def test_pair_pi_launch_and_recovery_by_role(self):
        result = self.launch('--pair', '--agent', 'pi', '--model', 'provider/loop',
                             '--chat-agent', 'pi', '--chat-model', 'provider/chat')
        self.assertEqual(result.returncode, 0, result.stderr)
        runs = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(len(runs), 2)
        for run, model in zip(runs, ['provider/loop', 'provider/chat']):
            session = run[run.index('--session-id') + 1]
            self.assertEqual(UUID(session).version, 4)
            self.assertIn('session=' + session, run)
            self.assertEqual(run[run.index('--') + 1:-1], CLEAR + ['pi', '--model', model, '--session-id', session])
        rows = json.loads((self.root / 'launched').read_text())
        chat = dict(self.finished, role='owner-chat', labels=rows['t10']['labels'])
        _, resumed = self.after(rows['t9'], chat, args=('--pair',))
        self.assertEqual(resumed[resumed.index('--') + 1:-1], CLEAR + ['pi', '--session-id', session])
        self.assertIn('dispatch/chat.md', resumed[-1])

    def test_pair_headless_start_and_reuse(self):
        args = ('--pair', '--headless', '--json')
        expected = ('{"coordinator":{"address":"t9","role":"coordinator"},'
                    '"chat":{"address":"t10","role":"owner-chat"}}\n')
        result = self.launch(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, expected)
        self.assertCountEqual([c for c in self.calls if 'tab.rename' in c], [
            ['herdr-app', 'do', 'tab.rename', '--id', 'tab-t9', '--name', 'coordinator'],
            ['herdr-app', 'do', 'tab.rename', '--id', 'tab-t10', '--name', 'chat'],
        ])
        rows = json.loads((self.root / 'launched').read_text())
        self.assertEqual([r['labels']['herdr.space'] for r in rows.values()], ['demo', 'demo'])
        result = self.launch(*args, listing=json.dumps({'terminals': list(rows.values())}))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, expected)
        self.assertFalse(any('run' in c for c in self.calls))
        self.assertFalse(any(c[0] == 'herdr-app' for c in self.calls))

    def test_pair_headless_naming_failure_is_silent(self):
        for app in ('off', 'reject-rename'):
            with self.subTest(app=app):
                result = self.launch('--pair', '--headless', '--json', app=app)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr, '')
                self.assertEqual(json.loads(result.stdout)['chat']['address'], 't10')

    def test_pair_headless_expected_coordinator_starts_then_reuses_chat(self):
        args = (str(self.repo), '--pair', '--headless', '--json', '--expect', 't4')
        expected = ('{"coordinator":{"address":"t4","role":"coordinator"},'
                    '"chat":{"address":"t9","role":"owner-chat"}}\n')
        coordinator = self.live('coordinator', 't4')
        stdout, run = self.after(coordinator, args=args)
        self.assertEqual(stdout, expected)
        self.assertEqual([c for c in self.calls if 'tab.rename' in c], [
            ['herdr-app', 'do', 'tab.rename', '--id', 'tab-t9', '--name', 'chat'],
        ])
        self.assertIn('role=owner-chat', run)
        self.assertIn('herdr.space=custom', run)
        rows = [coordinator, self.live('owner-chat', 't9')]
        result = self.launch(*args, listing=json.dumps({'terminals': rows}))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, expected)
        self.assertFalse(any('run' in c for c in self.calls))

    def test_pair_headless_expect_refuses_wrong_ended_or_scoped_coordinator(self):
        scoped = self.live('coordinator', 't4')
        scoped['labels']['scope'] = 'feature'
        wrong_role = self.live('coordinator', 't4')
        wrong_role['labels']['role'] = 'owner-chat'
        for row in (self.live('coordinator', 't5'), self.finished, scoped, wrong_role):
            with self.subTest(row=row):
                result = self.launch('--pair', '--headless', '--json', '--expect', 't4',
                                     listing=json.dumps({'terminals': [row]}))
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(result.stdout, '')
                self.assertEqual(result.stderr, 'coordinator-start: t4 is not a live coordinator for demo\n')
                self.assertFalse(any('run' in c for c in self.calls))

    def test_pair_headless_expect_refuses_chat_in_another_space(self):
        rows = [self.live('coordinator', 't4'), self.live('owner-chat', 't9', 'other')]
        result = self.launch('--pair', '--headless', '--json', '--expect', 't4',
                             listing=json.dumps({'terminals': rows}))
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn('different herdr.space labels', result.stderr)
        self.assertFalse(any('run' in c for c in self.calls))

    def test_pair_resume_from_only_selects_coordinator(self):
        args = ('--pair', '--headless', '--json', '--resume-from', 't4')
        result = self.launch(*args, listing=json.dumps({'terminals': [self.finished]}))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(result.stdout.splitlines()), 1)
        coordinator, chat = [c for c in self.calls if 'run' in c]
        self.assert_resume(coordinator)
        self.assertNotIn('--resume', chat)
        result = self.launch(*args)
        self.assertEqual(result.returncode, 1)
        self.assertFalse(any('run' in c for c in self.calls))

    def test_headless_start_and_reuse(self):
        for target, role, folder in [(str(self.repo), 'coordinator', self.repo),
                                     ('--global', 'global-coordinator', self.root)]:
            args = ('--headless', '--json', target)
            out, run = self.after(args=args)
            self.assertEqual(out, '{"address":"t9"}\n')
            self.assertIn('--outlive-parent', run)
            self.assertIn(f'role={role}', run)
            self.assertIn(f'session={run[run.index("--session-id") + 1]}', run)
            self.assertFalse(any(a.startswith('herdr.space=') for a in run))
            self.assertIn(['hc', 'get', 't9', '--json'], self.calls)
            live = dict(state='live', address='t8', cwd=str(folder), role=role, labels={'role': role})
            for flags in [(), ('--fresh',)]:
                result = self.launch(*args, *flags, listing=json.dumps({'terminals': [live]}))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, '{"address":"t8"}\n')
                self.assertIn(['hc', 'get', 't8', '--json'], self.calls)
                self.assertFalse(any('run' in c for c in self.calls))

    def test_headless_verifies_live_identity(self):
        for change in [dict(state='finished'), dict(address='t7'), dict(labels={}),
                       dict(labels={'role': 'global-coordinator'}), dict(cwd=str(self.root))]:
            result = self.launch('--headless', '--json', '.', verify=change)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertEqual(result.stdout, '')
            self.assertIn('t9', result.stderr)

    def test_headless_recovery_and_fresh(self):
        last_global = dict(self.finished, role='global-coordinator', cwd=str(self.root))
        for target, last in [('.', self.finished), ('--global', last_global)]:
            for flags in [(), ('--resume-from', 't4'), ('--fresh',)]:
                with self.subTest(target=target, flags=flags):
                    out, run = self.after(last, args=('--headless', '--json', *flags, target))
                    self.assertEqual(out, '{"address":"t9"}\n')
                    if '--fresh' in flags:
                        self.assertIn('--session-id', run)
                        self.assertNotIn(SESSION, run)
                    else:
                        self.assertEqual(run[run.index('--') + 1:-1], CLEAR + ['claude', '--resume', SESSION])
                        self.assertIn(f'session={SESSION}', run)

    def test_headless_resume_refuses_stale_or_unresumable_target(self):
        last = self.finished
        newer = dict(last, address='t5', finished_ms=last['finished_ms'] + 1)
        for rows in [[], [newer], [last, newer], [last, dict(newer, state='live')],
                     [dict(last, exit_code=0)], [dict(last, cwd=str(self.root))],
                     [dict(last, role='global-coordinator')], [dict(last, labels={'session': 'bad'})]]:
            with self.subTest(rows=rows):
                result = self.launch('--headless', '--json', '--resume-from', 't4', '.',
                                     listing=json.dumps({'terminals': rows}))
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(result.stdout, '')
                self.assertIn('t4', result.stderr)
                self.assertFalse(any(c[1] in ('run', 'exec') for c in self.calls))

    def test_headless_resume_launch_failure_never_retries_fresh(self):
        result = self.launch('--headless', '--json', '--resume-from', 't4', '.', run_error='1',
                             listing=json.dumps({'terminals': [self.finished]}))
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertEqual(result.stdout, '')
        self.assertEqual(result.stderr, 'coordinator-start: hc run failed: launch failed\n')
        run, = [c for c in self.calls if c[1] == 'run']
        self.assert_resume(run)

    def test_headless_usage_errors(self):
        for args in [('--pair', '--global'), ('--headless',), ('--json',), ('--headless', '--json', '--focus'),
                     ('--headless', '--json', '--focus', '--expect', 't4'), ('--resume-from', 't4'),
                     ('--headless', '--json', '--expect', 't4'), ('--pair', '--expect', 't4'),
                     ('--pair', '--headless', '--json', '--expect', 't4', '--resume-from', 't5'),
                     ('--headless', '--json', '--fresh', '--resume-from', 't4')]:
            result = self.launch(*args)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, '')
            self.assertTrue(result.stderr)
            self.assertEqual(self.calls, [])

    def test_resume_latest_finished_by_time_in_callers_space(self):
        old = dict(self.finished, address='t2', finished_ms=1, exit_code=0)
        other = dict(old, address='t3', finished_ms=1800000000000, cwd=str(self.root))
        out, run = self.after(other, self.finished, old, caller='t3')
        self.assertEqual(out, 'demo: last coordinator t4 ended by hang-up at 2023-11-14T22:13:20+00:00\n'
                         'demo: resumed t4 at t9\n')
        self.assert_resume(run)
        self.assertEqual(run[:run.index('--')], [
            'hc', 'run', '--bg', '--outlive-parent', '--json', '--name', 'demo',
            '--cwd', str(self.repo), '--label', 'role=coordinator', '--label',
            'herdr.space=sp3', '--label', f'session={SESSION}'])
        self.assertFalse(any(c[1] == 'read' for c in self.calls))

    def test_fresh_override_or_normal_exit_never_revives_old_session(self):
        normal = dict(self.finished, address='t5', finished_ms=1800000000000, exit_code=0, reason='exited')
        for rows, args in [([self.finished], ['--fresh']), ([normal, self.finished], [])]:
            with self.subTest(args=args):
                out, run = self.after(*rows, args=args)
                self.assertIn('--session-id', run)
                self.assertNotIn(SESSION, run)
                self.assertRegex(run[-1], r'orient.*dispatch.*ready --go --json.*report')
                self.assertEqual('hang-up' in out, bool(args))
                self.assertTrue(out.endswith('demo: started at t9\n'))

    def test_legacy_requires_final_footer_and_checkout_file(self):
        footer = f'claude --resume {SESSION}'
        row = dict(self.finished, labels={}, screen=footer)
        out, run = self.after(row)
        self.assertIn('session file missing', out)
        self.assertIn('--session-id', run)
        import re
        project = self.root / '.claude/projects' / re.sub('[^a-zA-Z0-9]', '-', str(self.repo))
        project.mkdir(parents=True)
        (project / f'{SESSION}.jsonl').touch()
        for bad in ['', footer + '; echo bad', footer + '\nmore', 'claude --resume not-a-uuid']:
            out, run = self.after(dict(row, screen=bad))
            self.assertIn('no valid resume footer', out)
            self.assertNotIn('--resume', run)
        out, run = self.after(dict(row, screen='prior\n' + footer + '\n'))
        self.assert_resume(run)
        self.assertIn(f'session={SESSION}', run)

    def test_relative_history_is_not_the_callers_checkout(self):
        out, run = self.after(dict(self.finished, cwd=''))
        self.assertEqual(out, 'demo: started at t9\n')
        self.assertNotIn('--resume', run)

    def test_signal_and_termination(self):
        for code, signal in [(None, 1), (None, 15), (143, None)]:
            with self.subTest(code=code, signal=signal):
                out, run = self.after(dict(self.finished, signal=signal, exit_code=code))
                self.assertIn('hang-up' if signal == 1 else 'termination', out)
                self.assert_resume(run)

    def test_unsupported_flag_keeps_original_launch(self):
        for help_text in ['error', '--resume <uuid>']:
            _, run = self.after(help_text=help_text)
            self.assertNotIn('--session-id', run)
            self.assertFalse(any(arg.startswith('session=') for arg in run))
            self.assertTrue(any(c[:2] == ['hc', 'exec'] for c in self.calls))

    def test_shell_left_by_restart_is_replaced_and_resumed(self):
        # hc reopens kept terminals as plain shells that keep their labels.
        zsh = dict(argv=['/usr/bin/zsh'], foreground={'name': 'zsh', 'argv': ['/usr/bin/zsh']})
        for shell in [dict(zsh, status=None),
                      dict(zsh, status={'app': 'claude-code', 'state': 'idle'})]:
            with self.subTest(shell=shell):
                stale = dict(self.finished, state='live', finished_ms=None, **shell)
                listing = json.dumps({'terminals': [stale]})
                refused = self.launch('--focus', '--expect', 't4', listing=listing)
                self.assertNotEqual(refused.returncode, 0)
                self.assertFalse(any(c[:2] == ['hc', 'label'] for c in self.calls))
                result = self.launch('--focus', listing=listing)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, 'demo: started at t9\n')
                self.assertIn('t4 has no agent', result.stderr)
                runs = [i for i, c in enumerate(self.calls) if c[:2] == ['hc', 'run']]
                self.assertEqual(len(runs), 1)
                before = self.calls[:runs[0]]
                self.assertLess(before.index(['hc', 'label', 't4', 'role=']),
                                before.index(['hc', 'kill', 't4']))
                self.assert_resume(self.calls[runs[0]])
                self.assertIn(['herdr-app', 'do', 'agent.focus', '--terminal', 't9'], self.calls)
                _, run = self.after(stale, args=['--fresh'])
                self.assertNotIn('--resume', run)
                self.assertIn(['hc', 'label', 't4', 'role='], self.calls)

    def test_busy_shell_is_never_closed(self):
        busy = dict(self.finished, state='live', status=None, argv=['/usr/bin/zsh'],
                    foreground={'name': 'nvim', 'argv': ['nvim']})
        result = self.launch(listing=json.dumps({'terminals': [busy]}))
        self.assertIn('t4 has no agent but is in use', result.stderr)
        self.assertFalse(any(c[1] in ('run', 'label', 'kill') for c in self.calls))

    def test_blocked_agent_is_still_live(self):
        busy = dict(self.finished, state='live', status={'app': 'claude-code', 'state': 'blocked'})
        result = self.launch(listing=json.dumps({'terminals': [busy]}))
        self.assertEqual(result.stdout, 'demo: already running at t4\n')
        self.assertFalse(any(c[1] in ('run', 'label') for c in self.calls))

    def test_pair_owner_chat_bare_shell_is_replaced_and_resumed(self):
        zsh = dict(argv=['/usr/bin/zsh'], foreground={'name': 'zsh', 'argv': ['/usr/bin/zsh']})
        coord = self.live('coordinator', 't1')
        for shell in [dict(zsh, status=None),
                      dict(zsh, status={'app': 'claude-code', 'state': 'idle'})]:
            with self.subTest(shell=shell):
                stale_chat = dict(
                    self.finished, address='t2fx', state='live', finished_ms=None,
                    role='owner-chat',
                    labels={'role': 'owner-chat', 'session': SESSION, 'herdr.space': 'custom'},
                    **shell,
                )
                listing = json.dumps({'terminals': [coord, stale_chat]})
                result = self.launch('--pair', listing=listing)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout, 'demo: already running at t1\ndemo-chat: started at t9\n')
                self.assertIn('t2fx has no agent', result.stderr)
                self.assertIn("resuming t2fx's session", result.stderr)
                runs = [i for i, c in enumerate(self.calls) if c[:2] == ['hc', 'run']]
                self.assertEqual(len(runs), 1)
                before = self.calls[:runs[0]]
                self.assertLess(before.index(['hc', 'label', 't2fx', 'role=']),
                                before.index(['hc', 'kill', 't2fx']))
                run = self.calls[runs[0]]
                self.assertIn('role=owner-chat', run)
                self.assertIn('herdr.space=custom', run)
                self.assertEqual(run[run.index('--') + 1:-1], CLEAR + ['claude', '--resume', SESSION])
                self.assertIn(['herdr-app', 'do', 'agent.focus', '--terminal', 't9'], self.calls)

                # Headless --pair (docket pair button) replaces the bare shell cleanly.
                headless = self.launch('--pair', '--headless', '--json', listing=listing)
                self.assertEqual(headless.returncode, 0, headless.stderr)
                self.assertEqual(headless.stderr, '')
                self.assertEqual(
                    json.loads(headless.stdout),
                    {'coordinator': {'address': 't1', 'role': 'coordinator'},
                     'chat': {'address': 't9', 'role': 'owner-chat'}},
                )

                # --fresh still retires the bare shell and starts a new chat without --resume.
                _, fresh_run = self.after(coord, stale_chat, args=('--pair', '--fresh'))
                self.assertNotIn('--resume', fresh_run)
                self.assertIn(['hc', 'label', 't2fx', 'role='], self.calls)
                self.assertIn(['hc', 'kill', 't2fx'], self.calls)

    def test_pair_owner_chat_bare_shell_without_valid_session_starts_fresh(self):
        zsh = dict(argv=['/usr/bin/zsh'], foreground={'name': 'zsh', 'argv': ['/usr/bin/zsh']}, status=None)
        coord = self.live('coordinator', 't1')
        for labels in [{'role': 'owner-chat', 'herdr.space': 'custom'},
                       {'role': 'owner-chat', 'session': 'not-a-uuid', 'herdr.space': 'custom'}]:
            with self.subTest(labels=labels):
                stale_chat = dict(self.finished, address='t2fx', state='live', finished_ms=None,
                                  role='owner-chat', labels=labels, **zsh)
                _, run = self.after(coord, stale_chat, args=('--pair',))
                self.assertIn('role=owner-chat', run)
                self.assertNotIn('--resume', run)
                self.assertIn('--session-id', run)
                self.assertIn(['hc', 'label', 't2fx', 'role='], self.calls)
                self.assertIn(['hc', 'kill', 't2fx'], self.calls)

    def test_pair_owner_chat_live_agent_stays_already_running(self):
        rows = [self.live('coordinator', 't1'), self.live('owner-chat', 't2fx')]
        result = self.launch('--pair', listing=json.dumps({'terminals': rows}))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, 'demo: already running at t1\ndemo-chat: already running at t2fx\n')
        self.assertFalse(any(c[1] in ('run', 'label', 'kill') for c in self.calls))
        self.assertIn(['herdr-app', 'do', 'agent.focus', '--terminal', 't2fx'], self.calls)

    def test_pair_both_bare_shells_are_replaced_and_resumed(self):
        zsh = dict(argv=['/usr/bin/zsh'], foreground={'name': 'zsh', 'argv': ['/usr/bin/zsh']}, status=None)
        chat_session = 'e1829b60-7203-4980-ade7-9f4ad162850a'
        stale_coord = dict(self.finished, address='t4', state='live', finished_ms=None,
                           role='coordinator', labels={'role': 'coordinator', 'session': SESSION}, **zsh)
        stale_chat = dict(self.finished, address='t2fx', state='live', finished_ms=None,
                          role='owner-chat',
                          labels={'role': 'owner-chat', 'session': chat_session, 'session-agent': 'pi'},
                          **zsh)
        result = self.launch('--pair', listing=json.dumps({'terminals': [stale_coord, stale_chat]}))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, 'demo: started at t9\ndemo-chat: started at t10\n')
        runs = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(len(runs), 2)
        self.assertEqual(runs[0][runs[0].index('--') + 1:-1], CLEAR + ['claude', '--resume', SESSION])
        self.assertEqual(runs[1][runs[1].index('--') + 1:-1], CLEAR + ['pi', '--session-id', chat_session])
        self.assertIn(['hc', 'label', 't4', 'role='], self.calls)
        self.assertIn(['hc', 'kill', 't4'], self.calls)
        self.assertIn(['hc', 'label', 't2fx', 'role='], self.calls)
        self.assertIn(['hc', 'kill', 't2fx'], self.calls)

    def test_pair_owner_chat_busy_or_unverified_shell_is_never_closed(self):
        coord = self.live('coordinator', 't1')
        cases = [
            dict(argv=['/usr/bin/zsh'], foreground={'name': 'nvim', 'argv': ['nvim']}),
            dict(argv=None, foreground=None),
        ]
        for shell in cases:
            with self.subTest(shell=shell):
                busy = dict(self.finished, address='t2fx', state='live', finished_ms=None,
                            role='owner-chat', status=None,
                            labels={'role': 'owner-chat', 'session': SESSION}, **shell)
                result = self.launch('--pair', listing=json.dumps({'terminals': [coord, busy]}))
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('t2fx has no agent but is in use', result.stderr)
                self.assertFalse(any(c[1] in ('run', 'label', 'kill') for c in self.calls))

    def test_retire_refuses_all_when_any_stale_shell_is_busy(self):
        idle = dict(self.finished, address='t4', state='live', finished_ms=None, status=None,
                    argv=['/usr/bin/zsh'], foreground={'name': 'zsh', 'argv': ['/usr/bin/zsh']})
        busy = dict(self.finished, address='t5', state='live', finished_ms=None, status=None,
                    argv=['/usr/bin/zsh'], foreground={'name': 'nvim', 'argv': ['nvim']})
        result = self.launch(listing=json.dumps({'terminals': [idle, busy]}))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('t5 has no agent but is in use', result.stderr)
        self.assertFalse(any(c[1] in ('run', 'label', 'kill') for c in self.calls))

    def test_live_wins_and_expect_never_consults_history(self):
        live = dict(self.finished, state='live', address='t9')
        result = self.launch('--fresh', listing=json.dumps({'terminals': [self.finished, live]}))
        self.assertEqual(result.stdout, 'demo: already running at t9\n')
        self.assertEqual([c for c in self.calls if c[1] in ('get', 'read', 'run')],
                         [['hc', 'get', 't9', '--json']])
        self.assert_refused([self.finished])
        self.assertFalse(any('--all' in c or c[1] in ('get', 'read') for c in self.calls))

    def test_scope_launch_and_recovery(self):
        repo = self.live('coordinator', 't1')
        ended = dict(self.finished, labels=dict(session=SESSION, scope='demo-a'))
        args = ('--scope', 'demo-a', '--headless', '--json')
        out, run = self.after(repo, ended, args=(*args, '--resume-from', 't4'))
        self.assertEqual(json.loads(out), {'address': 't9'})
        self.assertIn('scope=demo-a', run)
        self.assertIn('role=coordinator', run)
        self.assertIn('--resume', run)
        self.assertIn('--scope demo-a', run[-1])
        _, run = self.after(ended)
        self.assertNotIn('--resume', run)
        self.after(self.finished, args=('--scope', 'demo-a', '--focus'))
        self.assertTrue(any('tab.rename' in c and 'coordinator demo-a' in c for c in self.calls))

    def test_scope_lookup(self):
        scoped = self.live('coordinator', 't2')
        scoped['labels']['scope'] = 'demo-a'
        repo = self.live('coordinator', 't1')
        listing = json.dumps({'terminals': [repo, scoped]})
        for args, address in [((), 't1'), (('--scope', 'demo-a'), 't2')]:
            result = self.launch(*args, '--headless', '--json', listing=listing)
            self.assertEqual(json.loads(result.stdout), {'address': address})
            result = self.launch(*args, '--focus', '--expect', 't2', listing=listing)
            self.assertEqual(result.returncode == 0, address == 't2')
        duplicate = json.dumps({'terminals': [scoped, dict(scoped, address='t3')]})
        self.assertIn('duplicate', self.launch('--scope', 'demo-a', listing=duplicate).stderr)

    def test_scope_requires_top_level_epic_and_single_role(self):
        for args in [('demo-child',), ('demo-task',), ('demo/a',), ('',),
                     ('demo-a', '--pair'), ('demo-a', '--global')]:
            self.assertNotEqual(self.launch('--scope', *args).returncode, 0)
            self.assertFalse(any('run' in c for c in self.calls))

    def test_global_start(self):
        out, run = self.after(args=['--global', '--focus'])
        self.assertEqual(out, 'global: started at t9\n')
        command, flag, session, prompt = self.non_codex_command(run)
        self.assertEqual((command, flag, UUID(session).version), ('claude', '--session-id', 4))
        self.assertEqual(run[:run.index('--')], [
            'hc', 'run', '--bg', '--outlive-parent', '--json', '--name', 'global',
            '--cwd', str(self.root), '--label', 'role=global-coordinator', '--label',
            'herdr.space=global', '--label', f'session={session}'])
        self.assertIn('dispatch/global.md', prompt)
        self.assertNotIn('ready --go', prompt)
        self.assertIn(['herdr-app', 'do', 'agent.focus', '--terminal', 't9'], self.calls)

    def test_global_reuse(self):
        rows = [dict(state='live', address='t4', cwd=str(self.root), role='global-coordinator')]
        result = self.launch('--global', '--fresh', listing=json.dumps({'terminals': rows}))
        self.assertEqual(result.stdout, 'global: already running at t4\n')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(['herdr-app', 'do', 'agent.focus', '--terminal', 't4'], self.calls)
        self.assertFalse(any('run' in c for c in self.calls))

    def test_global_and_repo_never_adopt_each_other(self):
        home = dict(state='live', address='t4', cwd=str(self.root))
        rows = [home, dict(home, address='t5', role=None)]
        result = self.launch('--global', listing=json.dumps({'terminals': rows}))
        self.assertEqual(result.stdout, 'global: started at t9\n')
        for cwd in (self.root, self.repo):
            out, _ = self.after(dict(home, cwd=str(cwd), role='global-coordinator'))
            self.assertEqual(out, 'demo: started at t9\n')

    def global_expect(self, *rows, app='on'):
        return self.launch('--global', '--focus', '--expect', 't4', app=app,
                           listing=json.dumps({'terminals': rows}))

    def test_global_focus_exact(self):
        row = dict(state='live', cwd=str(self.root), role='global-coordinator')
        result = self.global_expect(dict(row, address='t5'), dict(row, address='t4'))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, 'global: focused t4\n')
        self.assertIn(['herdr-app', 'do', 'agent.focus', '--terminal', 't4'], self.calls)

    def test_global_focus_refuses_wrong_target_even_if_docket_reports_it(self):
        self.docket = json.dumps({str(self.root): {'source': 'global', 'address': 't4'}})
        row = dict(state='live', cwd=str(self.root), role='global-coordinator', address='t4')
        for other in [dict(row, address='t5'), dict(row, state='finished'),
                      dict(row, role='coordinator'), dict(row, role=None)]:
            result = self.global_expect(other)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(result.stdout, '')
            self.assertEqual(result.stderr, 'coordinator-start: t4 is not a live coordinator for global\n')
            self.assertFalse(any('agent.focus' in c for c in self.calls))

    def test_global_focus_refused_by_app(self):
        row = dict(state='live', cwd=str(self.root), role='global-coordinator', address='t4')
        result = self.global_expect(row, app='reject')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, '')
        self.assertEqual(len(result.stderr.splitlines()), 1)
        self.assertIn('focus refused', result.stderr)

    def test_global_resume(self):
        last = dict(self.finished, role='global-coordinator', cwd=str(self.root))
        out, run = self.after(last, args=['--global'])
        self.assertEqual(out, 'global: last coordinator t4 ended by hang-up at 2023-11-14T22:13:20+00:00\n'
                         'global: resumed t4 at t9\n')
        self.assertEqual(run[run.index('--') + 1:-1], CLEAR + ['claude', '--resume', SESSION])
        self.assertIn(f'session={SESSION}', run)
        self.assertRegex(run[-1], r'resumed.*\$HC_TERMINAL_ID.*dispatch/global\.md')
        self.assertNotIn('find your builds', run[-1])

    def test_global_fresh(self):
        last = dict(self.finished, role='global-coordinator', cwd=str(self.root))
        out, run = self.after(last, args=['--global', '--fresh'])
        self.assertEqual(out, 'global: last coordinator t4 ended by hang-up at 2023-11-14T22:13:20+00:00'
                         '; starting fresh (--fresh)\nglobal: started at t9\n')
        self.assertIn('--session-id', run)
        self.assertNotIn(SESSION, run)
        self.assertIn('dispatch/global.md', run[-1])

    def test_global_rejects_repo_argument(self):
        result = self.launch('--global', '.')
        self.assertEqual(result.returncode, 2)
        self.assertIn('--global cannot be used with a repo', result.stderr)
        self.assertEqual(self.calls, [])

    def test_expect_requires_focus(self):
        result = self.launch('--expect', 't4', self.repo)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, '')
        self.assertIn('--expect requires --focus', result.stderr)
        self.assertEqual(self.calls, [])

    def expect(self, rows, app='on'):
        return self.launch('--focus', '--expect', 't4', self.repo,
                           listing=json.dumps({'terminals': rows}), app=app)

    def assert_refused(self, rows):
        result = self.expect(rows)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, '')
        self.assertEqual(result.stderr, 'coordinator-start: t4 is not a live coordinator for demo\n')
        self.assertFalse(any('agent.focus' in c for c in self.calls))

    def test_expect_refuses_global_address_for_repo(self):
        row = dict(state='live', address='t4', cwd=str(self.root), role='global-coordinator')
        for entry in ({'source': 'global', 'address': 't4'},  # legacy fallback
                      {'source': 'covered', 'global_address': 't4'}):
            with self.subTest(entry=entry):
                self.docket = json.dumps({'global': {'source': 'global', 'address': 't4'},
                                          str(self.repo): entry})
                self.assert_refused([row])

    def test_expect_refuses_config_address_without_repo_role_and_checkout(self):
        self.docket = json.dumps({str(self.repo): {'source': 'repo_config', 'address': 't4'}})
        row = dict(state='live', address='t4', cwd=str(self.repo), role=None)
        self.assert_refused([row])
        self.assert_refused([dict(row, cwd=str(self.root), role='coordinator')])

    def test_expect_focuses_exact_address_even_if_listed_second(self):
        row = {'state': 'live', 'cwd': str(self.repo)}
        result = self.expect([dict(row, address='t5'), dict(row, address='t4')])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, 'demo: focused t4\n')
        self.assertEqual(result.stderr, '')
        self.assertEqual([c for c in self.calls if 'agent.focus' in c],
                         [['herdr-app', 'do', 'agent.focus', '--terminal', 't4']])

    def test_expect_refuses_anything_but_the_live_repo_coordinator(self):
        target = {'state': 'live', 'address': 't4', 'cwd': str(self.repo)}
        for case, rows in {
            'gone': [],
            'replacement': [dict(target, address='t5')],
            'finished': [dict(target, state='finished')],
            'wrong repo': [dict(target, cwd=str(self.root))],
            'wrong role': [dict(target, role='builder')],
        }.items():
            with self.subTest(case=case):
                result = self.expect(rows)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, '')
                self.assertRegex(result.stderr, r'^coordinator-start: .*t4.*\n$')
                self.assertFalse(any('agent.focus' in c for c in self.calls))

    def test_expect_reports_app_failure_without_claiming_focus(self):
        row = {'state': 'live', 'address': 't4', 'cwd': str(self.repo)}
        for app, reason in [('off', 'app unavailable'), ('reject', 'focus refused')]:
            with self.subTest(app=app):
                result = self.expect([row], app=app)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, '')
                self.assertEqual(len(result.stderr.splitlines()), 1)
                self.assertIn(reason, result.stderr)

    def test_expect_reports_one_line_if_core_lookup_fails(self):
        for listing in ('error', '{"terminals":[null]}'):
            with self.subTest(listing=listing):
                result = self.launch('--focus', '--expect', 't4', self.repo, listing=listing)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, '')
                self.assertEqual(len(result.stderr.splitlines()), 1)
                self.assertFalse(any('agent.focus' in c for c in self.calls))

    def test_unreadable_core_never_means_empty(self):
        result = self.launch(listing='error')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.calls, [['hc', '--version'],
                                      ['hc', 'ls', '--all', '--label', 'role=coordinator', '--json']])

    def test_incomplete_listing_is_not_empty(self):
        result = self.launch(listing='{"terminals":[{"state":"live","cwd":"","address":"t5"}]}')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.calls, [['hc', '--version'],
                                      ['hc', 'ls', '--all', '--label', 'role=coordinator', '--json']])

    def test_closed_window_on_reuse_still_names_the_terminal(self):
        row = {'state': 'live', 'cwd': str(self.repo), 'address': 't4'}
        result = self.launch(listing=json.dumps({'terminals': [row]}), app='off')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('herdr-app unavailable', result.stderr)
        self.assertIn('t4', result.stdout)
        self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

    def test_closed_window_keeps_background_launch_and_reports_it(self):
        result = self.launch(app='off')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('herdr-app unavailable', result.stderr)
        self.assertIn('t9', result.stdout)

    def test_launch_is_named_labelled_and_interactive_without_focus(self):
        result = self.launch()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, 'demo: started at t9\n')
        self.assertEqual(result.stderr, '')
        launches = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(len(launches), 1)
        args = launches[0]
        command, flag, session, prompt = self.non_codex_command(args)
        self.assertEqual(UUID(session).version, 4)
        self.assertEqual(flag, '--session-id')
        self.assertEqual(args[:args.index('--')], [
            'hc', 'run', '--bg', '--outlive-parent', '--json', '--name', 'demo',
            '--cwd', str(self.repo), '--label', 'role=coordinator', '--label', 'herdr.space=demo',
            '--label', f'session={session}'])
        self.assertEqual(command, 'claude')
        self.assertRegex(prompt, r'orient.*dispatch.*ready --go --json.*report')
        self.assertFalse(any('agent.focus' in c for c in self.calls))

    def test_join_callers_matching_space_in_a_new_tab(self):
        result = self.launch('--focus', caller='t3')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, 'demo: started at t9\n')
        self.assertEqual(result.stderr, '')
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual([arg for arg in run if arg.startswith('herdr.')], ['herdr.space=sp3'])
        self.assertIn(['herdr-app', 'do', 'agent.focus', '--terminal', 't9'], self.calls)

    def test_different_caller_space_keeps_repo_label(self):
        result = self.launch(caller='t2')
        self.assertEqual(result.returncode, 0, result.stderr)
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertIn('herdr.space=demo', run)

    def test_worktree_coordinator_does_not_own_main_checkout(self):
        linked = self.root / 'linked'
        subprocess.run(['git', '-C', self.repo, 'worktree', 'add', '--orphan', '-q',
                        '-b', 'other', linked], check=True)
        row = {'state': 'live', 'cwd': str(linked), 'address': 't4'}
        result = self.launch(linked, '--focus', listing=json.dumps({'terminals': [row]}))
        self.assertEqual(result.returncode, 0, result.stderr)
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--cwd') + 1], str(self.repo))
        self.assertIn(['herdr-app', 'do', 'agent.focus', '--terminal', 't9'], self.calls)

    def test_reuse_resolves_launch_folder(self):
        alias = self.root / 'alias'
        alias.symlink_to(self.repo)
        row = {'state': 'live', 'cwd': str(alias), 'address': 't4'}
        result = self.launch(listing=json.dumps({'terminals': [row]}), caller='t3')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, 'demo: already running at t4\n')
        self.assertEqual(result.stderr, '')
        self.assertIn(['herdr-app', 'do', 'agent.focus', '--terminal', 't4'], self.calls)
        self.assertFalse(any(call[:2] == ['hc', 'run'] for call in self.calls))

    def test_explicit_claude_overrides_both_entry_points(self):
        # Exercise the real wrapper and the exact child argv, never a live terminal.
        agent = self.root / 'claude'
        agent.write_text(f'#!{sys.executable}\nimport os,sys,json\n'
                         'print(json.dumps([os.getenv("COORDINATOR_HARNESS"), *sys.argv[1:]]))\n')
        agent.chmod(0o755)
        (self.root / 'codex').symlink_to(agent)
        os.environ['COORDINATOR_HARNESS'] = 'codex'
        self.addCleanup(os.environ.pop, 'COORDINATOR_HARNESS')

        def child(run):
            command = run[run.index('--') + 1:]
            output = subprocess.check_output(command, text=True,
                                             env=dict(os.environ, PATH=str(self.root)))
            harness, *args = json.loads(output)
            self.assertIsNone(harness)
            return args

        for entry in (SCRIPT, SCRIPT.with_name('coordinator-start-codex')):
            with self.subTest(entry=entry.name):
                self.entry = entry
                pair = ('--pair', '--agent', 'claude', '--chat-agent', 'claude')
                result = self.launch(*pair)
                self.assertEqual(result.returncode, 0, result.stderr)
                coord, chat = [c for c in self.calls if c[:2] == ['hc', 'run']]
                self.assertIn('orient', child(coord)[-1])
                self.assertIn('dispatch/chat.md', child(chat)[-1])
                roles = [self.live('coordinator', 't1'), self.live('owner-chat', 't2')]
                result = self.launch(*pair, listing=json.dumps({'terminals': roles}))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))

                ended_chat = dict(self.finished, role='owner-chat')
                _, resumed = self.after(roles[0], ended_chat, args=pair)
                self.assertEqual(child(resumed)[:-1], ['--resume', SESSION])
                self.assertIn('dispatch/chat.md', resumed[-1])

                result = self.launch('--pair', '--agent', 'codex', '--chat-agent', 'claude')
                self.assertEqual(result.returncode, 0, result.stderr)
                coord, chat = [c for c in self.calls if c[:2] == ['hc', 'run']]
                self.assertIn('session-agent=codex', coord)
                output = subprocess.check_output(coord[coord.index('--') + 1:], text=True,
                                                 env={'PATH': str(self.root), 'HOME': str(self.root)})
                self.assertEqual(json.loads(output)[:2], ['codex', '--no-daemon'])
                self.assertIn('dispatch/chat.md', child(chat)[-1])

                ended = dict(self.finished, labels=dict(session=SESSION, scope='demo-a'))
                _, run = self.after(ended, args=('--scope', 'demo-a', '--agent', 'claude',
                                                '--headless', '--json', '--resume-from', 't4'))
                args = child(run)
                self.assertEqual(args[:-1], ['--resume', SESSION])
                self.assertIn('--scope demo-a', args[-1])
                self.assertIn('scope=demo-a', run)

                ended = dict(self.finished, labels={'session-agent': 'codex'})
                _, run = self.after(ended, args=('--agent', 'claude'))
                self.assertEqual(child(run)[0], '--session-id')

    def test_generic_defaults_to_claude_even_inside_codex(self):
        os.environ['COORDINATOR_HARNESS'] = 'codex'
        self.addCleanup(os.environ.pop, 'COORDINATOR_HARNESS')
        ended = dict(self.finished, labels={'session-agent': 'codex'})
        result = self.launch('--pair', listing=json.dumps({'terminals': [ended]}))
        self.assertEqual(result.returncode, 0, result.stderr)
        coord, chat = [c for c in self.calls if c[:2] == ['hc', 'run']]
        for run in (coord, chat):
            self.assertEqual(self.non_codex_command(run)[0], 'claude')
            self.assertNotIn('--resume', run)
        result = self.launch('--pair', '--chat-agent', 'codex')
        self.assertEqual(result.returncode, 0, result.stderr)
        coord, chat = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(self.non_codex_command(coord)[0], 'claude')
        self.assertIn('session-agent=codex', chat)

    def test_codex_pair_uses_relative_wrapper_for_both_roles(self):
        self.entry = SCRIPT.with_name('coordinator-start-codex')
        result = self.launch('--pair', '--headless', '--json')
        self.assertEqual(result.returncode, 0, result.stderr)
        runs = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(len(runs), 2)
        for call in runs:
            self.assertIn('session-agent=codex', call)
            self.assertEqual(call[call.index('--') + 1], str(SCRIPT.with_name('codex-docket')))
            self.assertNotIn('--session-id', call)
        self.assertIn(str(SCRIPT.parents[1]/'chat.md'), runs[1][-1])
        self.assertEqual(json.loads(result.stdout)['chat']['address'], 't10')

    def test_codex_harness_starts_fresh_codex(self):
        self.entry = SCRIPT.with_name('coordinator-start-codex')
        out, run = self.after(self.finished)
        command = run[run.index('--') + 1:]
        self.assertEqual(command[0], str(SCRIPT.with_name('codex-docket')))
        self.assertRegex(command[1], r'orient.*dispatch')
        self.assertEqual(len(command), 2)
        self.assertFalse(any(part.startswith('session=') for part in run))
        self.assertTrue(out.endswith('demo: started at t9\n'))

    def test_other_machines_coordinator_does_not_cover_this_one(self):
        remote = dict(state='live', address='box/t1', cwd=str(self.root), role='global-coordinator')
        out, run = self.after(remote, args=['--global'])
        self.assertIn('role=global-coordinator', run)

    def test_mixed_case_repo_name_derives_hc_name_and_keeps_space_name(self):
        repo = self.init_repo('MyApp')
        spaces = [{'id': 'sp-mixed', 'name': 'MyApp', 'tabs': [{'terminals': [{'terminal': 't7'}]}]}]
        result = self.launch(repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--name') + 1], 'myapp')
        self.assertIn('herdr.space=MyApp', run)
        self.assertEqual(result.stdout, 'MyApp: started at t9\n')

        joined = self.launch(repo, caller='t7', spaces=spaces)
        self.assertEqual(joined.returncode, 0, joined.stderr)
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--name') + 1], 'myapp')
        self.assertIn('herdr.space=sp-mixed', run)

    def test_refused_characters_and_leading_non_alnum_derive_hc_name(self):
        cases = [
            ('_My App@2', 'my-app-2'),
            ('+++', 'repo'),
        ]
        for folder, expected in cases:
            with self.subTest(folder=folder):
                repo = self.init_repo(folder)
                result = self.launch(repo)
                self.assertEqual(result.returncode, 0, result.stderr)
                run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
                self.assertEqual(run[run.index('--name') + 1], expected)
                self.assertIn(f'herdr.space={folder}', run)

    def test_long_repo_name_is_cut_to_32_characters(self):
        folder = 'MyVeryLongRepositoryNameThatExceedsLimit'
        repo = self.init_repo(folder)
        result = self.launch(repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--name') + 1], 'myverylongrepositorynamethatexce')
        self.assertEqual(len(run[run.index('--name') + 1]), 32)
        self.assertIn(f'herdr.space={folder}', run)

    def test_valid_repo_name_stays_unchanged(self):
        repo = self.init_repo('my_app-1.0')
        result = self.launch(repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        self.assertEqual(run[run.index('--name') + 1], 'my_app-1.0')
        self.assertIn('herdr.space=my_app-1.0', run)

    def non_codex_command(self, run):
        argv = run[run.index('--') + 1:]
        self.assertEqual(argv[:3], ['/usr/bin/env', '-u', 'COORDINATOR_HARNESS'])
        return argv[3:]

    def init_repo(self, folder_name):
        repo = self.root / folder_name
        subprocess.run(['git', 'init', '-q', repo], check=True)
        return repo
