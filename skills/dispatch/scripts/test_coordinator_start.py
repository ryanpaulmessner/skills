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


class CoordinatorStartTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.repo = self.root / 'demo'
        subprocess.run(['git', 'init', '-q', self.repo], check=True)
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
import json, os, sys
from pathlib import Path
name = Path(sys.argv[0]).name
args = sys.argv[1:]
with open(os.environ['LOG'], 'a') as log:
    print(json.dumps([name, *args]), file=log)
if name == 'docket' and args == ['coordinator', '--json']:
    print(os.environ['DOCKET_REPLY'])
elif name == 'hc' and args == ['ls', '--json']:
    print(os.environ['LIST'])
elif name == 'hc' and args[0] == 'get':
    launched = Path(os.environ['LOG']).with_name('launched')
    if args[1] == 't9' and launched.exists():
        row = json.loads(launched.read_text())
    else:
        row = next(t for t in json.loads(os.environ['LIST'])['terminals'] if t['address'] == args[1])
    if row['state'] == 'live':
        row.update(json.loads(os.environ['VERIFY']))
    print(json.dumps(row))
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
    listing['terminals'] = [t for t in listing['terminals']
                            if not isinstance(t, dict) or t.get('role', 'coordinator') == role]
    if '--all' not in args:
        listing['terminals'] = [t for t in listing['terminals'] if not t or t['state'] == 'live']
    print(json.dumps(listing))
elif name == 'hc' and args[0] == 'run':
    if os.environ['RUN_ERROR']:
        sys.exit('launch failed')
    labels = dict(args[i+1].split('=', 1) for i, arg in enumerate(args) if arg == '--label')
    row = dict(address='t9', state='live', cwd=args[args.index('--cwd') + 1], labels=labels)
    Path(os.environ['LOG']).with_name('launched').write_text(json.dumps(row))
    print(json.dumps({'address': 't9', 'state': 'live'}))
elif name == 'herdr-app' and os.environ['APP'] == 'off':
    print('app unavailable', file=sys.stderr)
    sys.exit('connection refused')
elif name == 'herdr-app' and args == ['ls']:
    print(os.environ['LAYOUT'])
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
               help_text='  --session-id <uuid>', verify=None, run_error=''):
        (self.root / 'launched').unlink(missing_ok=True)
        spaces = [
            {'id': 'sp1', 'name': 'demo', 'tabs': [{'terminals': [{'terminal': 't1'}]}]},
            {'id': 'sp2', 'name': 'other', 'tabs': [{'terminals': [{'terminal': 't2'}]}]},
            {'id': 'sp3', 'name': 'demo', 'tabs': [{'terminals': [{'terminal': 't3'}]}]},
        ]
        env = dict(os.environ, PATH=str(self.root), DOCKET_REPLY=self.docket,
                   HOME=str(self.root), HELP=help_text, TZ='UTC',
                   VERIFY=json.dumps(verify or {}), RUN_ERROR=run_error,
                   LIST=listing, LOG=str(self.log), APP=app, LAYOUT=json.dumps({'spaces': spaces}))
        env.pop('HC_TERMINAL_ID', None)
        if caller:
            env['HC_TERMINAL_ID'] = caller
        self.log.write_text('')
        result = subprocess.run([sys.executable, SCRIPT, *args], cwd=self.repo,
                                env=env, capture_output=True, text=True)
        self.calls = [json.loads(line) for line in self.log.read_text().splitlines()]
        if '--headless' in args:
            self.assertFalse(any(c[0] == 'herdr-app' for c in self.calls))
        if '--expect' in args:
            self.assertFalse(any(c[:2] == ['hc', 'run'] for c in self.calls))
        return result

    def after(self, *rows, args=(), **kwargs):
        result = self.launch(*args, listing=json.dumps({'terminals': rows}), **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        run, = [c for c in self.calls if c[:2] == ['hc', 'run']]
        return result.stdout, run

    def assert_resume(self, run):
        self.assertEqual(run[run.index('--') + 1:-1], ['claude', '--resume', SESSION])
        self.assertRegex(run[-1], r'closed.*resumed.*new terminal.*\$HC_TERMINAL_ID.*dispatch/recovery\.md'
                         r'.*docket ready --go --json.*go-state\.py.*find your builds.*each live build.*new address')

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
                        self.assertEqual(run[run.index('--') + 1:-1], ['claude', '--resume', SESSION])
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
        for args in [('--headless',), ('--json',), ('--headless', '--json', '--focus'),
                     ('--headless', '--json', '--focus', '--expect', 't4'), ('--resume-from', 't4'),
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

    def test_codex_harness_starts_fresh_codex(self):
        os.environ['COORDINATOR_HARNESS'] = 'codex'
        self.addCleanup(os.environ.pop, 'COORDINATOR_HARNESS')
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

    def test_live_wins_and_expect_never_consults_history(self):
        live = dict(self.finished, state='live', address='t9')
        result = self.launch('--fresh', listing=json.dumps({'terminals': [self.finished, live]}))
        self.assertEqual(result.stdout, 'demo: already running at t9\n')
        self.assertFalse(any(c[1] in ('get', 'read', 'run') for c in self.calls))
        self.assert_refused([self.finished])
        self.assertFalse(any('--all' in c or c[1] in ('get', 'read') for c in self.calls))

    def test_global_start(self):
        out, run = self.after(args=['--global', '--focus'])
        self.assertEqual(out, 'global: started at t9\n')
        command, flag, session, prompt = run[run.index('--') + 1:]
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
        self.assertEqual(run[run.index('--') + 1:-1], ['claude', '--resume', SESSION])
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
        self.assertEqual(len(self.calls), 1)

    def test_incomplete_listing_is_not_empty(self):
        result = self.launch(listing='{"terminals":[{"state":"live","cwd":"","address":"t5"}]}')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(len(self.calls), 1)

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
        command, flag, session, prompt = args[args.index('--') + 1:]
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
