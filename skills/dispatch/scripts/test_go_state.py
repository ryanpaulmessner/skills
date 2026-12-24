from datetime import datetime, timedelta, timezone
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().with_name('go-state.py')
GO = {'by': 'owner', 'at': '2026-12-13T21:47:13Z'}
ABANDON = dict(id='a-q-0123456789abcdef', kind='abandon', ticket='a-1',
               reason='Scope changed', acceptance='2026-12-21T12:00:00Z#1', state='pending')
SEND_BACK = dict(id='a-q-28a5193e18c43196', ticket='a-1', kind='review', status='answered',
                 created='2026-12-20T00:01:06.688957219Z', answered='2026-12-20T01:00:00.123456789Z',
                 answer={'review': {'decision': 'send_back', 'comments': [
                     dict(note='notes/research/probe.md', section='Summary', text='Add a comparison')]}})


def ticket(ticket_id, status, go=None, kind='task', blocked_by=(), labels=()):
    return {'id': ticket_id, 'title': ticket_id, 'status': status, 'type': kind,
            'go': go, 'blocked_by': list(blocked_by), 'labels': list(labels)}


def board_with_reports(root, keys, report_name='report-r2.md'):
    return dict(board='empty', stale_holds=[], finished_epics=[], go_outside_queue=[],
                needs_design=[], needs_attention=[], skipped_builds=[],
                unreported=[dict(id=key, report=str(root/'builds'/key/report_name)) for key in keys])


class GoStateTest(unittest.TestCase):
    def run_script(self, tickets, queued=(), running=(), ready=(), pickup=None, builds=(),
                   published=(), holds=None, other=(), stalled=(), skipped=(), questions=(), steps=(),
                   why=None, board=None, labels=None, peer=None, scope=None, chats=(),
                   reviewed=(), limits=None, preparations=(), capacity=None, read_grants=False,
                   report_time=None, report_name='report-r2.md', review_files=(), publishing=(),
                   live_builds=(), live_report_times=None, loop_addresses=None, hc_failure=None,
                   instructions=(), home_paths=False, pulls=None, pull_records=None,
                   capacity_waiting=(), capacity_granted=(), limited=None):
        if limited is not None:
            limits = limited
        if capacity_waiting or capacity_granted:
            capacity = dict(waiting=list(capacity_waiting), granted=list(capacity_granted), **(capacity or {}))
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        subprocess.run(['git', 'init', '-q', temp.name], check=True)
        subprocess.run(['git', '-C', temp.name, 'remote', 'add', 'origin', 'git@github.com:demo/alpha.git'], check=True)
        root = Path(temp.name).resolve()
        for key in publishing:
            lock = (root/'.git'/f'dispatch-publish-{key}.lock').open('a')
            self.addCleanup(lock.close)
            fcntl.flock(lock, fcntl.LOCK_EX)
        if other:
            (root / 'other').mkdir()
            (root / 'config/docket').mkdir(parents=True)
            (root / 'config/docket/config.toml').write_text(f'repos = ["{root}/other"]\n')
        for key, state in preparations:
            folder = root / 'builds' / key
            folder.mkdir(parents=True)
            tree = root / 'worktrees' / key
            if state != 'missing worktree':
                tree.mkdir(parents=True)
            brief = folder / 'brief.md'
            if state != 'missing brief':
                brief.write_text('<<FILL: Goal>>\n' if state == 'unfilled' else '## Goal\nRun the build.\n')
            tree_path = f'~/worktrees/{key}' if home_paths else tree
            brief_path = f'~/builds/{key}/brief.md' if home_paths else brief
            (folder / 'loop.md').write_text(
                f'- Tickets: {key}\n- Worktree: {tree_path}\n- Brief: {brief_path}\n'
                + ('- Launch: started\n- Terminal: t0\n' if state == 'launched' else ''))
        terminals = []
        for key, status, current in builds:
            folder = root / 'builds' / key
            folder.mkdir(parents=True)
            address = f't{len(terminals)}'
            terminals.append({'address': address, 'state': 'live', 'status': status})
            path = f'~/builds/{key}' if home_paths else folder
            (folder / 'loop.md').write_text(
                f'- Branch: fix/{key}\n- Terminal: {address}\n- Report: {path}/{report_name}\n')
            report = folder / (report_name if current else 'report.md')
            report.touch()
            if report_time is not None:
                os.utime(report, (report_time, report_time))
            with (folder / 'loop.md').open('a') as loop:
                for ticket_id, name in reviewed:
                    if ticket_id == key:
                        loop.write(f'- Reviewed: {path}/{name} at 2026-12-17T01:00:00Z\n')
        for key, name, modified, text in review_files:
            review = root / 'builds' / key / name
            review.write_text(text)
            os.utime(review, (modified, modified))
        build_labels = {}
        for key, status, metadata in live_builds:
            folder = root / 'builds' / key
            folder.mkdir(parents=True)
            address = f't{len(terminals)}'
            terminals.append({'address': address, 'state': 'live', 'status': status})
            build_labels[address] = {'ticket': key, **metadata}
            brief = folder / 'brief.md'
            brief.touch()
            os.utime(brief, (100, 100))
            report = folder / report_name
            modified = (live_report_times or {}).get(key)
            if modified is not None:
                report.touch()
                os.utime(report, (modified, modified))
            recorded = (loop_addresses or {}).get(key, address)
            (folder / 'loop.md').write_text(
                f'- Branch: fix/{key}\n- Terminal: {recorded}\n- Brief: {brief}\n- Report: {report}\n')
        if labels is not None or builds or live_builds:
            hc = root / 'hc'
            hc.write_text(f'''#!{sys.executable}
import json,sys,os
from pathlib import Path
args = sys.argv[1:]
if args == ['get','t91','--json']:
    Path('own').touch(exist_ok=False)
    print(json.dumps(dict(labels={labels!r})))
elif args == ['ls','--label','role=coordinator','--json']:
    print(json.dumps(dict(terminals=[dict(address='t92',state='live',cwd=os.getcwd())] if {peer!r} else [])))
elif args == ['get','t92','--json']:
    print(json.dumps(dict(labels=dict(role='coordinator',scope={peer!r}))))
elif args == ['ls', '--all', '--label', 'role=issue-chat', '--json']:
    print(json.dumps(dict(terminals=[dict(address=t) for t in {chats!r}])))
elif args[0] == 'get':
    if {hc_failure!r} == 'get': sys.exit(2)
    address = args[1]
    status = next(row['status'] for row in {terminals!r} if row['address'] == address)
    row = dict(address=address, state='live', labels={build_labels!r}.get(address, {{}}),
               status=dict(state='working' if {hc_failure!r} == 'resumed' else status))
    if {hc_failure!r} == 'missing labels': del row['labels']
    if {hc_failure!r} == 'missing status': del row['status']
    print(json.dumps(row))
else:
    assert args in (['ls', '--all', '--json'], ['ls', '--json'])
    if {hc_failure!r} == 'ls': sys.exit(2)
    rows = {terminals!r}
    if {hc_failure!r} == 'missing state': del rows[0]['state']
    if {hc_failure!r} == 'unrelated missing state': del rows[1]['state']
    if {hc_failure!r} == 'duplicate candidate': rows.append(rows[0])
    if {hc_failure!r} == 'duplicate unrelated': rows.append(rows[1])
    print(json.dumps(dict(terminals=rows)))
''')
            hc.chmod(0o755)
        if builds or live_builds:
            gh = root / 'gh'
            gh.write_text(
                f'#!{sys.executable}\nimport json,sys\n'
                'assert sys.argv[1:4] == ["pr", "list", "--head"]\n'
                f'if {published is None}: sys.exit(1)\n'
                'assert sys.argv[5:7] == ["--state", "open"]\n'
                f'print(json.dumps([{{}}] if sys.argv[4] in {published!r} else []))\n')
            gh.chmod(0o755)
        if pulls is not None:
            gh = root / 'gh'
            gh.write_text(
                f'#!{sys.executable}\nimport json,sys\n'
                'assert sys.argv[1:3] == ["pr", "view"]\n'
                f'views = {pulls!r}\n'
                'if sys.argv[3] not in views: sys.exit(2)\n'
                'print(json.dumps(views[sys.argv[3]]))\n')
            gh.chmod(0o755)
        if callable(board):
            board = board(root)
        if callable(instructions):
            instructions = instructions(root)
        docket = root / 'docket'
        docket.write_text(
            f'#!{sys.executable}\nimport json,sys\n'
            f'tickets={tickets!r}\nqueued={queued!r}\nready={ready!r}\npickup={pickup or {}!r}\n'
            'from pathlib import Path\n'
            f'if Path.cwd().name == "other": tickets={other!r}\n'
            f'if sys.argv[1] in ("stalled", "ready") and {bool(scope)!r}:\n'
            f'    assert sys.argv[-3:] == ["--scope", {scope!r}, "--json"]\n'
            '    del sys.argv[-3:-1]\n'
            '    Path(sys.argv[1]).touch()\n'
            'if sys.argv[1:]==["ls","--json"]: print(json.dumps([dict({"body":""}, **t) for t in tickets]))\n'
            'elif sys.argv[1:]==["stalled","--json"]:\n'
            f'    print(json.dumps({{"tickets": {stalled!r}, "skipped": {skipped!r}, **{board or {}!r}}}))\n'
            'elif sys.argv[1:]==["instruction","list","--json"]:\n'
            f'    rows = {instructions!r}\n'
            '    if rows == "legacy": print("error: unknown command \'instruction\'.", file=sys.stderr); sys.exit(2)\n'
            '    if rows == "failed": print("error: cannot read instructions", file=sys.stderr); sys.exit(2)\n'
            '    if rows == "unreadable": print("{not json"); sys.exit(0)\n'
            '    print(json.dumps(rows))\n'
            'elif sys.argv[1:] in (["question","ls","--json"], ["step","list","--all","--json"]):\n'
            '    Path(sys.argv[1]).touch(exist_ok=False)\n'
            f'    rows = {questions!r} if sys.argv[1] == "question" else {steps!r}\n'
            '    if rows is None: sys.exit(2)\n'
            '    print(json.dumps(rows))\n'
            'elif sys.argv[1:]==["hold","--list","--json"]:\n'
            f'    holds={holds if holds is not None else {}!r}\n'
            '    if holds == "fail": sys.exit(2)\n'
            '    print(json.dumps(holds))\n'
            'elif sys.argv[1:3]==["pull","show"] and sys.argv[4:]==["--json"]:\n'
            f'    records = {pull_records or {}!r}\n'
            '    if sys.argv[3] not in records: sys.exit(2)\n'
            '    print(json.dumps(records[sys.argv[3]]))\n'
            'elif sys.argv[1:]==["guard","paths","--json"]:\n'
            '    print("error: unknown command guard", file=sys.stderr); sys.exit(2)\n'
            'elif sys.argv[1:4]==["doc","show","loop"]:\n'
            '    print("error: unknown command show", file=sys.stderr); sys.exit(2)\n'
            'elif sys.argv[1:4]==["doc","path","loop"]:\n'
            f'    print(json.dumps({{"path": "{root}/builds/" + sys.argv[4] + "/loop.md"}}))\n'
            'elif sys.argv[1:]==["ready","--go","--json"]:\n'
            '    if queued is None: sys.exit(2)\n'
            f'    why = {why or {}!r}\n'
            '    print(json.dumps([dict(t, pickup=pickup.get(t["id"], "unclaimed"),\n'
            '                           **({"why": why[t["id"]]} if t["id"] in why else {}))\n'
            '                      for t in tickets if t["id"] in queued]))\n'
            'elif sys.argv[1:]==["ready","--json"]:\n'
            '    if ready is None: sys.exit(2)\n'
            '    if ready == {}: print("{}"); sys.exit()\n'
            '    print(json.dumps([t for t in tickets if t["id"] in ready or\n'
            '                      (t["id"] in queued and pickup.get(t["id"]) != "needs_design")]))\n'
            'elif sys.argv[1:]==["capacity","--json"]:\n'
            '    Path("capacity").touch(exist_ok=False)\n'
            f'    extra = {capacity!r}\n'
            '    if extra == "fail": sys.exit(2)\n'
            f'    print(json.dumps({{"ids": {running!r}, "running": {len(running) if running is not None else None},'
            ' **(extra or {})}))\n'
            'else: sys.exit(2)\n')
        docket.chmod(0o755)
        env = os.environ.copy()
        env.pop('HC_TERMINAL_ID', None)
        if labels is not None:
            env['HC_TERMINAL_ID'] = 't91'
        self.root = root
        state = root / 'state' / 'dispatch'
        if limits is not None:
            state.mkdir(parents=True, exist_ok=True)
            text = limits if isinstance(limits, str) else json.dumps(limits)
            (state / 'limited.json').write_text(text)
        command = [sys.executable, str(SCRIPT)] + (['--grants'] if read_grants else [])
        result = subprocess.run(command, capture_output=True, text=True,
                                cwd=temp.name, env={**env, 'PATH': temp.name + os.pathsep + os.defpath, 'HOME': str(root),
                                                    'XDG_DATA_HOME': temp.name,
                                                    'XDG_STATE_HOME': str(root / 'state'),
                                                    'XDG_CONFIG_HOME': str(root / 'config')})
        return result, (json.loads(result.stdout) if result.stdout else None)

    def test_session_scope(self):
        repo = dict(role='coordinator')
        board = dict(board='empty', stale_holds=[], finished_epics=[], go_outside_queue=[],
                     needs_design=[], needs_attention=[], skipped_builds=[], unreported=[])
        baseline, _ = self.run_script([], board=board)
        plain, _ = self.run_script([], board=board, labels=repo)
        self.assertEqual((plain.returncode, plain.stdout), (4, baseline.stdout))
        for scope, labels, peer in [('a-1', dict(repo, scope='a-1'), None), ('repo', repo, 'a-1')]:
            rows = [dict(ticket(key, 'open', kind='epic'), parent=None,
                         body='- 2026-01-01 user: [instruction abc] change') for key in ('a-1', 'a-2')]
            result, out = self.run_script(rows, board=board, labels=labels, peer=peer, scope=scope)
            self.assertEqual(result.returncode, 4, result.stderr)
            self.assertEqual([i['ticket'] for i in out['pending_instructions']],
                             ['a-1' if scope == 'a-1' else 'a-2'])
            self.assertTrue((self.root/'own').exists())
            self.assertTrue((self.root/'stalled').exists())
        for bad in ('', 'a/1', 'a_1', None):
            result, _ = self.run_script([], board=board, labels=dict(repo, scope=bad))
            self.assertEqual(result.returncode, 1)

    def test_scoped_legacy_reads(self):
        rows = [dict(ticket(key, 'open', kind='epic'), parent=None) for key in ('a-1', 'a-2')]
        rows += [dict(ticket(key, 'open', GO), parent=key[:3]) for key in ('a-1.1', 'a-2.1')]
        result, out = self.run_script(rows, queued=['a-1.1'], scope='a-1',
                                      labels=dict(role='coordinator', scope='a-1'))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['go_outside_queue'], [])
        self.assertTrue((self.root/'ready').exists())

    def test_pending_abandon_of_current_build_makes_board_work(self):
        def instructions(root):
            return [dict(ABANDON, build=dict(brief=str(root/'builds/a-1/brief.md'), terminal='t0'))]

        result, out = self.run_script([], preparations=[('a-1', 'launched')],
                                      board=board_with_reports(Path.cwd(), []), read_grants=True,
                                      instructions=instructions)
        self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
        self.assertEqual(out['board'], 'work')
        self.assertEqual(out['pending_abandons'], instructions(self.root))
        self.assertEqual(out['pending_instructions'], [])

    def test_abandon_only_lists_for_current_pending_typed_record(self):
        def instructions(root):
            brief = root/'builds/a-1/brief.md'
            row = dict(ABANDON, build=dict(brief=str(brief), terminal='t0'))
            return [dict(row, id='a-q-old-brief', build=dict(brief=str(brief.with_name('brief-r2.md')), terminal='t0')),
                    dict(row, id='a-q-old-terminal', build=dict(row['build'], terminal='t2')),
                    dict(row, id='a-q-stale', state='stale'), dict(row, id='a-q-handled', state='handled')]

        ordinary = dict(ticket('a-1', 'open'), body='- 2026-01-01 user: [instruction ordinary] abandon a-1')
        question = dict(id='a-q-ordinary', ticket='a-1', kind='confirm', status='answered',
                        ask='Abandon this build?', answer={'text': 'yes'})
        result, out = self.run_script([ordinary], preparations=[('a-1', 'launched')],
                                      stalled=[dict(id='a-1', accounted=dict(kind='building'))],
                                      questions=[question], read_grants=True, instructions=instructions)
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertFalse(out.get('pending_abandons'))
        self.assertEqual(out['pending_instructions'], [dict(id='ordinary', kind='ordinary', ticket='a-1')])

    def test_abandon_matches_the_effective_restart_terminal(self):
        def instructions(root):
            folder = root/'builds/a-1'
            with (folder/'loop.md').open('a') as loop:
                loop.write('- Restart: 2026-12-21T11:00:00Z\n- Restart terminal: t5\n')
            return [dict(ABANDON, id=f'a-q-{terminal}',
                         build=dict(brief=str(folder/'brief.md'), terminal=terminal))
                    for terminal in ('t0', 't5')]

        result, out = self.run_script([], preparations=[('a-1', 'launched')],
                                      read_grants=True, instructions=instructions)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([row['id'] for row in out['pending_abandons']], ['a-q-t5'])

    def test_abandon_list_failure_is_unknown(self):
        for listing in ('failed', 'unreadable', None, {}, [ABANDON]):
            with self.subTest(listing=listing):
                result, out = self.run_script([], read_grants=True, instructions=listing)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIsNone(out)
                self.assertTrue(result.stderr.startswith('go-state:'), result.stderr)

    def test_old_docket_without_instruction_command_keeps_empty_board(self):
        result, out = self.run_script([], read_grants=True, instructions='legacy')
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertFalse(out.get('pending_abandons'))

    def test_scoped_coordinator_only_sees_its_own_pending_abandons(self):
        def instructions(root):
            return [dict(ABANDON, id=f'a-q-{key}', ticket=key,
                         build=dict(brief=str(root/'builds'/key/'brief.md'), terminal='t0'))
                    for key in ('a-1.1', 'a-2.1')]

        rows = [dict(ticket(key, 'open', kind='epic'), parent=None) for key in ('a-1', 'a-2')]
        rows += [dict(ticket(key, 'in_progress'), parent=key[:3]) for key in ('a-1.1', 'a-2.1')]
        result, out = self.run_script(rows, board=board_with_reports(Path.cwd(), []),
                                      labels=dict(role='coordinator', scope='a-1'), scope='a-1',
                                      preparations=[('a-1.1', 'launched'), ('a-2.1', 'launched')],
                                      instructions=instructions, read_grants=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([row['ticket'] for row in out['pending_abandons']], ['a-1.1'])

    def test_pending_instruction_kinds_on_empty_board(self):
        row = dict(ticket('a-1', 'in_progress'), body=(
            '- 2026-01-01 user: [instruction stop stop round 2 terminal t2] resume a-1\n'
            '- 2026-01-01 user: [instruction resume] resume a-1\n'
            '- 2026-01-01 user: [instruction change] change the export\n'
            '- 2026-01-01 user: [instruction wrong-ticket] resume a-2\n'
            '- 2026-01-01 user: [instruction extra-text] resume a-1 after lunch\n'
            '- 2026-01-01 user: [instruction wrong-case] Resume a-1\n'
            '- 2026-01-01 user: [instruction extra-space] resume  a-1'))
        result, out = self.run_script([row], board=dict(board='empty'), read_grants=True)
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['pending_instructions'], [
            dict(id='stop', ticket='a-1', kind='stop'),
            dict(id='resume', ticket='a-1', kind='resume'),
            dict(id='change', ticket='a-1', kind='ordinary'),
            dict(id='wrong-ticket', ticket='a-1', kind='ordinary'),
            dict(id='extra-text', ticket='a-1', kind='ordinary'),
            dict(id='wrong-case', ticket='a-1', kind='ordinary'),
            dict(id='extra-space', ticket='a-1', kind='ordinary'),
        ])

    def test_abandon_text_is_an_ordinary_instruction(self):
        row = dict(ticket('a-1', 'in_progress'), body=(
            '- 2026-01-01 user: [instruction terse] abandon a-1\n'
            '- 2026-01-01 user: [instruction prose] Do not abandon this build'))
        result, out = self.run_script([row], board=dict(board='empty'), read_grants=True)
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['pending_instructions'], [
            dict(id='terse', ticket='a-1', kind='ordinary'),
            dict(id='prose', ticket='a-1', kind='ordinary'),
        ])

    def test_docket_board_replaces_local_rules(self):
        board = dict(board='work', stale_holds=[dict(id='a-1', reason='duplicate', age_minutes=1)],
                     finished_epics=[], go_outside_queue=[], needs_design=[], needs_attention=[],
                     skipped_builds=[dict(id='a-2', kind='turn_ended', terminal='t2', reason='offline')],
                     unreported=[], unreported_reason=None)
        row = dict(id='a-1', status='in_progress', body=(
            '- 2026-01-01 user: [instruction old] earlier\n'
            '- 2026-01-01 user: [instruction old acting] started\n'
            '- 2026-01-01 user: [instruction old done] verified\n'
            '- 2026-01-01 user: [instruction abc] change'))
        result, out = self.run_script([row], queued=None, board=board, skipped=['not a build'], questions=None)
        self.assertEqual(out['pending_instructions'], [dict(id='abc', ticket='a-1', kind='ordinary')])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['skipped'], board['skipped_builds'])
        self.assertEqual(out['stale_holds'], board['stale_holds'])
        self.assertNotIn('needs_design', out)
        board.update(board='empty', skipped_builds=[], go_outside_queue=[{'id': 'a-3'}])
        self.assertEqual(self.run_script([], board=board)[0].returncode, 3)
        board.update(unreported=None, unreported_reason='no history')
        result, out = self.run_script([], board=board)
        self.assertEqual(result.returncode, 1)
        self.assertIn('no history', result.stderr)

    def test_reports_capacity_grants_even_when_the_board_is_empty(self):
        grant = dict(ticket='a-1', job='fix_round', slot='shared',
                     at='2099-01-01T00:00:00Z', expires='2099-01-01T00:10:00Z')
        board = dict(board='empty', stale_holds=[], finished_epics=[], go_outside_queue=[],
                     needs_design=[], needs_attention=[], skipped_builds=[], unreported=[])
        for summary in (board, None):
            with self.subTest(board=summary):
                result, out = self.run_script([], board=summary, read_grants=True, capacity={
                    'granted': [grant], 'next': ['a-2'], 'remaining': 0})
                self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
                self.assertEqual(out['board'], 'work')
                self.assertEqual(out['granted'], [grant])

    def test_background_board_read_does_not_acknowledge_a_project_pause(self):
        board = dict(board='empty', stale_holds=[], finished_epics=[], go_outside_queue=[],
                     needs_design=[], needs_attention=[], skipped_builds=[], unreported=[])
        result, out = self.run_script([], board=board, capacity='fail')
        self.assertEqual(result.returncode, 4, result.stderr or result.stdout)
        self.assertNotIn('granted', out)

    def test_slot_counts_without_a_grant_do_not_make_work(self):
        row = ticket('a-1', 'open', GO)
        result, out = self.run_script([row], queued=['a-1'], pickup={'a-1': 'waiting_for_slot'}, read_grants=True,
                                      capacity={'granted': [], 'next': ['a-1'], 'remaining': 5})
        self.assertEqual(result.returncode, 4, result.stderr or result.stdout)
        self.assertNotIn('granted', out)
        self.assertEqual(out['waiting_for_slot'], [{'id': 'a-1', 'prepared': False}])

    def test_capacity_grants_respect_the_coordinator_scope(self):
        rows = [dict(ticket(key, 'open', kind='epic'), parent=None) for key in ('a-1', 'a-2')]
        rows += [dict(ticket(key, 'open', GO), parent=key[:3]) for key in ('a-1.1', 'a-2.1')]
        grants = [dict(ticket=row['id'], job='design_round', slot='shared',
                       at='2099-01-01T00:00:00Z', expires='2099-01-01T00:10:00Z') for row in rows[2:]]
        board = dict(board='empty', stale_holds=[], finished_epics=[], go_outside_queue=[],
                     needs_design=[], needs_attention=[], skipped_builds=[], unreported=[])
        labels = dict(role='coordinator')
        for own, peer, expected in [('a-1', None, grants[:1]), (None, 'a-1', grants[1:])]:
            with self.subTest(own=own, peer=peer):
                result, out = self.run_script(rows, board=board, read_grants=True, capacity={'granted': grants},
                                              labels=dict(labels, scope=own) if own else labels,
                                              peer=peer, scope=own or 'repo')
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(out['granted'], expected)

    def test_only_rescope_gets_an_hour_after_a_wait_ends(self):
        at = (datetime.now(timezone.utc) - timedelta(minutes=5)).isoformat()
        result, out = self.run_script([ticket('a-done', 'closed')], holds={
            'a-1': dict(at=at, waits_on='a-done', reason='dependency'),
            'a-2': dict(at=at, waits_on='rescope', reason='planning'),
        })
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['stale_holds'], [{'id': 'a-1', 'reason': 'dependency', 'age_minutes': 5}])

    def test_unresolved_ticket_is_not_evidence_of_closure(self):
        at = (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat()
        result, out = self.run_script([], holds={
            'a-1': dict(at=at, waits_on='b-1', reason='remote dependency')})
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['stale_holds'], [])

    def test_stop_uses_docket_board(self):
        row = dict(ticket('a-1', 'in_progress'), body=(
            '- 2026-01-01 user: [instruction 012345abcdef stop round 1 terminal t2] stop\n'
            '- 2026-01-01 user: [instruction 012345abcdef done] held\n'))
        board = dict(board='empty', stale_holds=[], finished_epics=[], go_outside_queue=[],
                     needs_design=[], needs_attention=[], skipped_builds=[], unreported=[])
        held = dict(id='a-1', accounted=dict(kind='held', reason='Scratch stop'))
        result, out = self.run_script([row], board=board, stalled=[held], holds={})
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['stale_holds'], [])
        self.assertEqual(out['unreported'], [])

    def test_old_publish_queue_hold_only_stales_if_the_waiter_is_gone(self):
        reason = 'Publish queued behind a-1'
        rows = [dict(id=key, accounted=dict(kind='held', reason=reason)) for key in ('a-2', 'a-3')]
        board = dict(board='empty', stale_holds=[], finished_epics=[], go_outside_queue=[],
                     needs_design=[], needs_attention=[], skipped_builds=[], unreported=[], tickets=rows)
        stamp = (datetime.now(timezone.utc) - timedelta(minutes=90)).isoformat()
        holds = {row['id']: dict(at=stamp, reason=reason, waits_on='a-1') for row in rows}
        result, out = self.run_script([], board=board, holds=holds, publishing=['a-2'])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['stale_holds'], [dict(id='a-3', reason=reason, age_minutes=90)])

    def test_old_parked_repo_hold_does_not_go_stale(self):
        project = '/projects/library'
        wait = dict(waits_on=f'parked-repo:{project}', parked_repo=project)
        board = dict(board='empty', stale_holds=[], finished_epics=[], go_outside_queue=[],
                     needs_design=[], needs_attention=[], skipped_builds=[], unreported=[],
                     parked_holds={'a-1': wait})
        for reason in ('Wait for the library project', 'limit:openai-codex/gpt-6.3-astra'):
            with self.subTest(reason=reason):
                result, out = self.run_script(
                    [], board=board, stalled=[dict(id='a-1', accounted=dict(kind='held', reason=reason))],
                    holds={'a-1': dict(wait, at='2000-01-01T00:00:00Z', reason=reason)})
                self.assertIn(result.returncode, (0, 4), result.stderr)
                self.assertEqual(out['stale_holds'], [])
                self.assertNotIn('ready_to_resume', out)
                self.assertEqual(result.returncode, 4)

    def test_returned_parked_repo_hold_is_ready_to_resume(self):
        project = '/projects/library'
        wait = dict(waits_on=f'parked-repo:{project}', parked_repo=project, ready_to_resume=True)
        board = dict(board='work', stale_holds=[], finished_epics=[], go_outside_queue=[],
                     needs_design=[], needs_attention=[], skipped_builds=[], unreported=[],
                     parked_holds={'a-1': wait, 'a-2': dict(wait, ready_to_resume='true')})
        result, out = self.run_script(
            [], board=board, stalled=[dict(id='a-1', accounted=dict(kind='held', reason='Wait for library'))],
            holds={})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out.get('ready_to_resume'), [dict(id='a-1', parked_repo=project)])
        self.assertEqual(out['stale_holds'], [])

    def test_parked_repo_hold_preserves_duplicate_ask_diagnostic(self):
        project = '/projects/library'
        stale = dict(id='a-1', reason='limit:openai-codex/gpt-6.3-astra', age_minutes=90,
                     other_open_ask='a-q-0123456789abcdef')
        board = dict(board='empty', stale_holds=[stale], finished_epics=[], go_outside_queue=[],
                     needs_design=[], needs_attention=[], skipped_builds=[], unreported=[],
                     parked_holds={'a-1': dict(waits_on=f'parked-repo:{project}', parked_repo=project)})
        result, out = self.run_script([], board=board, holds={})
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['stale_holds'], [stale])
        self.assertNotIn('ready_to_resume', out)

    def test_old_holds_without_owner_or_unfinished_ticket_are_stale(self):
        now = datetime.now(timezone.utc)
        old = (now - timedelta(minutes=90, seconds=10)).isoformat().replace('+00:00', 'Z')
        holds = {f'a-{i}': {'at': old, 'waits_on': target, 'reason': target}
                 for i, target in enumerate(['rescope', 'owner', 'a-open', 'a-done', 'rescope',
                                             'a-busy', 'b-open', 'b-done'])}
        # Docket emits RFC 3339 timestamps with up to nine fractional digits.
        seconds = old.split('.')[0].removesuffix('Z')
        holds['a-0']['at'] = seconds + '.905031462Z'
        holds['a-3']['at'] = seconds + '.9Z'
        holds['a-4']['at'] = (now - timedelta(minutes=59)).isoformat()
        result, out = self.run_script(
            [ticket('a-open', 'open'), ticket('a-done', 'closed'), ticket('a-busy', 'in_progress')],
            holds=holds, other=[ticket('b-open', 'open'), ticket('b-done', 'closed')])
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['stale_holds'], [
            {'id': 'a-0', 'reason': 'rescope', 'age_minutes': 90},
            {'id': 'a-3', 'reason': 'a-done', 'age_minutes': 90},
            {'id': 'a-7', 'reason': 'b-done', 'age_minutes': 90},
        ])

    def test_reports_waiting_on_owner_or_unfinished_ticket_are_not_unreported(self):
        now = datetime.now(timezone.utc).isoformat()
        holds = {f'a-{i}': {'at': now, 'waits_on': target, 'reason': target}
                 for i, target in enumerate(['owner', 'a-open', 'rescope', 'a-done', 'b-busy'])}
        result, out = self.run_script(
            [ticket(key, 'in_progress') for key in holds] +
            [ticket('a-open', 'open'), ticket('a-done', 'closed')],
            builds=[(key, 'idle', True) for key in holds], holds=holds,
            other=[ticket('b-busy', 'in_progress')])
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual([r['id'] for r in out['unreported']], ['a-2', 'a-3'])

    def test_linked_holds_wait_on_the_ask_not_its_ticket(self):
        old = (datetime.now(timezone.utc) - timedelta(minutes=90)).isoformat()
        question = 'a-q-0123456789abcdef'
        step = 'a-s-0123456789abcdef'
        answered = 'a-q-1123456789abcdef'
        holds = {f'a-{i}': dict(at=old, waits_on=target, reason='check')
                 for i, target in enumerate([question, step, answered, 'b-s-0123456789abcdef'])}
        holds['a-3']['ask_text'] = 'Connect display'
        result, out = self.run_script(
            [ticket(key, 'in_progress') for key in holds], holds=holds,
            builds=[(key, 'done', True) for key in holds],
            questions=[dict(id=question, status='open'), dict(id=answered, status='answered')],
            steps=[dict(id=step, state='open')], other='must not read tickets')
        self.assertEqual(result.returncode, 0, result.stderr)  # An answered question is work for the coordinator.
        self.assertEqual(out['stale_holds'], [{'id': 'a-2', 'reason': 'check', 'age_minutes': 90,
                                               'question_answered': True}])
        self.assertEqual([r['id'] for r in out['unreported']], ['a-2'])

    def test_duplicate_owner_hold_names_other_ask_immediately(self):
        ask = 'a-q-0123456789abcdef'
        hold = dict(at=datetime.now(timezone.utc).isoformat(), waits_on='owner',
                    reason='Connect display', other_open_ask=ask)
        result, out = self.run_script([ticket('a-1', 'in_progress')], holds={'a-1': hold},
                                      questions=[dict(id=ask, status='open', ticket='a-1')])
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['stale_holds'], [{'id': 'a-1', 'reason': 'Connect display',
                                              'age_minutes': 0, 'other_open_ask': ask}])

    def test_owner_hold_beside_pull_request_in_review_is_stale_at_once(self):
        now = datetime.now(timezone.utc).isoformat()
        holds = {'a-1': dict(at=now, waits_on='owner', reason='Approve pull request 7'),
                 'a-2': dict(at=now, waits_on='owner', reason='Connect display'),
                 'a-3': dict(at=now, waits_on='rescope', reason='Pull request 9 awaits Approve')}
        result, out = self.run_script(
            [ticket('a-1', 'in_progress'), ticket('a-2', 'in_progress'), ticket('a-3', 'in_progress')],
            holds=holds, stalled=[{'id': 'a-1', 'accounted': {'kind': 'in_review', 'pull': 7}},
                                  {'id': 'a-3', 'accounted': {'kind': 'in_review', 'pull': 9}}])
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['stale_holds'], [{'id': 'a-1', 'reason': 'Approve pull request 7',
                                              'age_minutes': 0, 'pull_request_is_the_ask': True}])

    def test_only_open_questions_and_steps_suppress_reports_without_holds(self):
        keys = ['a-1', 'a-2', 'a-3', 'a-4']
        result, out = self.run_script(
            [ticket(key, 'in_progress') for key in keys],
            builds=[(key, 'done', True) for key in keys],
            questions=[dict(ticket='a-1', status='open'), dict(ticket='a-2', status='answered')],
            steps=[dict(ticket='a-3', state='open'), dict(ticket='a-4', state='done')])
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual([r['id'] for r in out['unreported']], ['a-2', 'a-4'])

    def test_failed_ask_lists_are_unknown(self):
        for name in ('questions', 'steps'):
            with self.subTest(name=name):
                result, out = self.run_script([], **{name: None})
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIsNone(out)

    def test_unreadable_holds_are_unknown(self):
        for holds in ('fail', [], {'a-1': {'at': 'invalid', 'waits_on': 'rescope', 'reason': 'x'}}):
            with self.subTest(holds=holds):
                result, out = self.run_script([], holds=holds)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIsNone(out)

    def test_issue_chat_is_not_a_build_even_at_a_recorded_address(self):
        result, out = self.run_script([ticket('a-1', 'in_progress', GO)], queued=['a-1'],
                                      builds=[('a-1', 'idle', True)], chats=['t0'])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['board'], 'work')
        self.assertEqual(out['unreported'], [])

    def test_only_unpublished_current_report_from_stopped_build_is_recovered(self):
        result, out = self.run_script(
            [ticket(f'a-{n}', 'in_progress') for n in range(1, 6)],
            builds=[('a-1', 'done', True), ('a-2', 'idle', True),
                    ('a-3', 'working', True), ('a-4', 'done', False)],
            published=['fix/a-2'])  # a-5 has no loop
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual([r['id'] for r in out['unreported']], ['a-1'])
        self.assertTrue(out['unreported'][0]['report'].endswith('/a-1/report-r2.md'))

    def test_pending_fix_round_is_not_unreported(self):
        keys = ('a-1', 'a-2', 'a-3')
        waits = [dict(ticket='a-1', project='a', job='fix_round', place=1, ahead=[]),
                 dict(ticket='a-2', project='a', job='resume', place=2, ahead=[])]
        for board in (None, lambda root: board_with_reports(root, keys)):
            with self.subTest(modern_board=board is not None):
                result, out = self.run_script(
                    [ticket(key, 'in_progress') for key in keys],
                    builds=[(key, 'done', True) for key in keys], read_grants=True,
                    board=board, capacity={'waiting': waits})
                self.assertEqual(result.returncode, 4, result.stderr)
                self.assertEqual([row['id'] for row in out['unreported']], ['a-3'])

    def test_newer_review_covers_round_three_even_without_a_round_three_review(self):
        keys = ('a-1', 'a-2')
        report_name = 'report-r3.md'
        result, out = self.run_script(
            [ticket(key, 'in_progress') for key in keys],
            builds=[(key, 'done', True) for key in keys],
            board=lambda root: board_with_reports(root, keys, report_name),
            report_name=report_name, report_time=100,
            review_files=[('a-1', 'review.md', 101, '## Findings\n'),
                          ('a-2', 'review.md', 99, '## Findings\n')])
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual([row['id'] for row in out['unreported']], ['a-2'])

    def test_only_newer_review_files_cover_the_current_report(self):
        keys = ('a-1', 'a-2', 'a-3', 'a-4', 'a-5')
        findings = '## Findings\nSend a fix round.\n'
        for report_name, review_name, other_review in (
                ('report.md', 'review.md', 'review-r2.md'),
                ('report-r2.md', 'review-r2.md', 'review.md')):
            for board in (None, lambda root: board_with_reports(root, keys, report_name)):
                with self.subTest(report=report_name, modern_board=board is not None):
                    result, out = self.run_script(
                        [ticket(key, 'in_progress') for key in keys],
                        builds=[(key, 'done', True) for key in keys], board=board, capacity='fail',
                        report_name=report_name, report_time=100,
                        review_files=[('a-1', review_name, 101, findings), ('a-2', review_name, 99, findings),
                                      ('a-3', other_review, 101, findings), ('a-4', review_name, 100, findings)],
                        stalled=[dict(id='a-5', accounted=dict(kind='waiting_for_slot', why='in_line'))],
                        queued=['a-5'], pickup={'a-5': 'waiting_for_slot'})
                    self.assertEqual(result.returncode, 4, result.stderr)
                    self.assertEqual([row['id'] for row in out['unreported']], ['a-2', 'a-4', 'a-5'])
                    self.assertEqual(out['waiting_for_slot'], [dict(id='a-5', prepared=False)])

    def test_passing_review_without_a_fix_round_is_not_unreported_while_publish_waits(self):
        result, out = self.run_script(
            [ticket(key, 'in_progress') for key in ('a-1', 'a-2')],
            builds=[('a-1', 'done', True), ('a-2', 'done', True)],
            published=['fix/a-2'], capacity='fail', report_time=100,
            review_files=[('a-1', 'review-r2.md', 101, '## Verdict\nPASS\n')])
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['unreported'], [])

    def test_unreported_follows_resumed_terminal_not_previous(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        subprocess.run(['git', 'init', '-q', temp.name], check=True)
        subprocess.run(['git', '-C', temp.name, 'remote', 'add', 'origin', 'git@github.com:demo/alpha.git'], check=True)
        root = Path(temp.name).resolve()
        for key, prev, curr in (('a-1', 't0', 't1'), ('a-2', 't2', 't3')):
            folder = root / 'builds' / key
            folder.mkdir(parents=True)
            (folder / 'loop.md').write_text(
                f'- Branch: fix/{key}\n- Previous terminal: {prev}\n- Terminal: {curr}\n'
                f'- Report: {folder}/report-r2.md\n')
            (folder / 'report-r2.md').touch()
        terminals = [
            {'address': 't0', 'state': 'finished', 'status': 'done'},
            {'address': 't1', 'state': 'live', 'status': 'working'},
            {'address': 't2', 'state': 'finished', 'status': 'done'},
            {'address': 't3', 'state': 'live', 'status': 'idle'},
        ]
        hc = root / 'hc'
        hc.write_text(
            f'#!{sys.executable}\nimport json,sys\n'
            'if sys.argv[1:] == ["ls", "--all", "--label", "role=issue-chat", "--json"]:\n'
            '    print(json.dumps({"terminals": []})); sys.exit()\n'
            f'print(json.dumps({{"terminals": {terminals!r}}}))\n')
        hc.chmod(0o755)
        gh = root / 'gh'
        gh.write_text(f'#!{sys.executable}\nprint("[]")\n')
        gh.chmod(0o755)
        tickets = [ticket('a-1', 'in_progress'), ticket('a-2', 'in_progress')]
        docket = root / 'docket'
        docket.write_text(
            f'#!{sys.executable}\nimport json,sys\n'
            f'tickets={tickets!r}\n'
            'if sys.argv[1:]==["ls","--json"]: print(json.dumps([dict({"body":""}, **t) for t in tickets]))\n'
            'elif sys.argv[1:]==["stalled","--json"]: print(json.dumps({"tickets":[],"skipped":[]}))\n'
            'elif sys.argv[1:]==["instruction","list","--json"]: print("[]")\n'
            'elif sys.argv[1:] in (["question","ls","--json"],["step","list","--all","--json"],["ready","--go","--json"],["ready","--json"]):\n'
            '    print("[]")\n'
            'elif sys.argv[1:]==["hold","--list","--json"]: print("{}")\n'
            'elif sys.argv[1:4]==["doc","show","loop"]: print("error: unknown command show", file=sys.stderr); sys.exit(2)\n'
            'elif sys.argv[1:4]==["doc","path","loop"]:\n'
            f'    print(json.dumps({{"path": "{root}/builds/" + sys.argv[4] + "/loop.md"}}))\n'
            'else: sys.exit(2)\n')
        docket.chmod(0o755)
        env = dict(os.environ, PATH=f'{root}:{os.environ["PATH"]}')
        env.pop('HC_TERMINAL_ID', None)
        result = subprocess.run([sys.executable, SCRIPT], cwd=root, env=env,
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 4, result.stderr)
        out = json.loads(result.stdout)
        self.assertEqual([r['id'] for r in out['unreported']], ['a-2'])

    def test_legacy_wake_names_the_research_review_to_act_on(self):
        stop = dict(kind='turn_ended', terminal='t0')
        research = ticket('a-1', 'in_progress', GO, labels=['wayfinder:research'])
        result, out = self.run_script(
            [research], queued=['a-1'], pickup={'a-1': 'turn_ended'},
            stalled=[dict(id='a-1', title='a-1', accounted=stop)],
            builds=[('a-1', 'done', True)], questions=[SEND_BACK],
            report_time=datetime(2026, 12, 20, tzinfo=timezone.utc).timestamp())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['unreported'], [])
        self.assertEqual(out['send_back'], [dict(id='a-1', question=SEND_BACK['id'])])
        self.assertEqual(out['needs_attention'], [dict(id='a-1', **stop)])

    def test_stalled_board_wake_names_the_research_review_to_act_on(self):
        stop = dict(kind='turn_ended', terminal='t0')
        research = ticket('a-1', 'in_progress', GO, labels=['wayfinder:research'])

        def board(root):
            return dict(board='work', stale_holds=[], finished_epics=[], go_outside_queue=[],
                        needs_design=[], needs_attention=[dict(id='a-1', **stop)], skipped_builds=[],
                        unreported=[dict(id='a-1', report=str(root/'builds/a-1/report-r2.md'))],
                        unreported_reason=None)

        result, out = self.run_script(
            [research], queued=None, board=board,
            stalled=[dict(id='a-1', title='a-1', accounted=stop)],
            builds=[('a-1', 'done', True)], questions=[SEND_BACK],
            report_time=datetime(2026, 12, 20, tzinfo=timezone.utc).timestamp())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['unreported'], [])
        self.assertEqual(out['send_back'], [dict(id='a-1', question=SEND_BACK['id'])])
        self.assertEqual(out['needs_attention'], [dict(id='a-1', **stop)])

    def test_local_review_does_not_hide_an_owners_research_send_back(self):
        research = ticket('a-1', 'in_progress', GO, labels=['wayfinder:research'])
        result, out = self.run_script(
            [research], board=lambda root: board_with_reports(root, ['a-1']),
            builds=[('a-1', 'done', True)], questions=[SEND_BACK], report_time=100,
            review_files=[('a-1', 'review-r2.md', 101, '## Verdict\nPASS\n')])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['unreported'], [])
        self.assertEqual(out['send_back'], [dict(id='a-1', question=SEND_BACK['id'])])

    def test_revised_report_is_unreported_until_submitted_for_review(self):
        research = ticket('a-1', 'in_progress', GO, labels=['wayfinder:research'])
        result, out = self.run_script(
            [research], builds=[('a-1', 'done', True)], questions=[SEND_BACK],
            report_time=datetime(2026, 12, 20, 2, tzinfo=timezone.utc).timestamp())
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual([row['id'] for row in out['unreported']], ['a-1'])
        self.assertNotIn('send_back', out)

    def test_earlier_send_back_does_not_override_latest_review(self):
        research = ticket('a-1', 'in_progress', GO, labels=['wayfinder:research'])
        withdrawn = dict(SEND_BACK, id='a-q-18a5193e18c43196', created='2026-12-20T02:00:00Z',
                         status='withdrawn', answered=None, answer=None)
        result, out = self.run_script(
            [research], builds=[('a-1', 'done', True)], questions=[withdrawn, SEND_BACK],
            report_time=datetime(2026, 12, 20, tzinfo=timezone.utc).timestamp())
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual([row['id'] for row in out['unreported']], ['a-1'])
        self.assertNotIn('send_back', out)

    def test_legacy_board_skips_only_exact_current_review(self):
        for home_paths in (False, True):
            with self.subTest(home_paths=home_paths):
                result, out = self.run_script(
                    [ticket(key, 'in_progress') for key in ('a-1', 'a-2')],
                    builds=[('a-1', 'done', True), ('a-2', 'idle', True)],
                    reviewed=[('a-1', 'report.md'), ('a-1', 'report-r2.md'), ('a-2', 'report-r2.md.old')],
                    home_paths=home_paths)
                self.assertEqual(result.returncode, 4, result.stderr)
                self.assertEqual([row['id'] for row in out['unreported']], ['a-2'])
                self.assertEqual(out['unreported'][0]['report'], str(self.root/'builds/a-2/report-r2.md'))

    def test_closed_children_do_not_hide_open_descendants(self):
        result, out = self.run_script([
            dict(ticket('leaf', 'open'), parent='middle'),
            dict(ticket('middle', 'closed', kind='epic'), parent='root'),
            ticket('root', 'open', kind='epic'),
            ticket('done', 'open', kind='epic'),
            dict(ticket('child', 'closed', kind='epic'), parent='done'),
            dict(ticket('grandchild', 'closed'), parent='child')])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['finished_epics'], [{'id': 'done', 'title': 'done', 'children': 1}])

    def test_only_unclosed_epics_with_children_all_closed_are_work(self):
        result, out = self.run_script([
            dict(ticket('a', 'open', kind='epic'), title='Search'),
            ticket('b', 'deferred', kind='epic'), ticket('c', 'closed', kind='epic'),
            ticket('d', 'open', kind='epic'), ticket('e', 'open', kind='epic'),
            ticket('f', 'open'), dict(ticket('sibling', 'open'), parent='d'),
            dict(ticket('a-2', 'closed'), parent='a'),
            *[dict(ticket(f'{parent}-1', 'closed'), parent=parent)
              for parent in ('a', 'b', 'c', 'd', 'f')]])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['board'], 'work')
        self.assertEqual(out['finished_epics'], [
            {'id': 'a', 'title': 'Search', 'children': 2},
            {'id': 'b', 'title': 'b', 'children': 1}])

    def test_only_hidden_marks_need_attention_without_herdr(self):
        result, out = self.run_script(
            [ticket('a-1', 'in_progress', go=GO), ticket('a-2', 'open', go=GO),
             ticket('a-3', 'open'), ticket('a-4', 'closed', go=GO),
             ticket('a-5', 'open', go=GO, kind='epic')], queued=['a-2'])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out, {'pending_instructions': [], 'go_outside_queue': [], 'board': 'work', 'unreported': [],
                               'stale_holds': [], 'needs_attention': [], 'finished_epics': []})

    def test_in_review_pickup_is_accounted_not_work(self):
        result, out = self.run_script(
            [ticket('a-1', 'open', go=GO)], queued=['a-1'], pickup={'a-1': 'in_review'},
            stalled=[{'id': 'a-1', 'accounted': {'kind': 'in_review', 'pull': 7}}])
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['board'], 'empty')
        self.assertEqual(out['needs_attention'], [])
        self.assertEqual(out['unreported'], [])

    def test_granted_pickup_is_work_not_unknown(self):
        result, out = self.run_script([ticket('a-1', 'open', go=GO)], queued=['a-1'],
                                      pickup={'a-1': 'granted'})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['board'], 'work')
        self.assertNotIn('unknown pickup', result.stderr)

    def test_waiting_for_undo_is_empty(self):
        board = dict(board='empty', stale_holds=[], finished_epics=[], go_outside_queue=[],
                     needs_design=[], needs_attention=[], skipped_builds=[], unreported=[])
        for source, queued, summary in (('board', ['a-1'], board), ('legacy', ['a-1'], None),
                                        ('stalled only', [], None)):
            with self.subTest(source=source):
                result, out = self.run_script(
                    [ticket('a-1', 'open', go=GO)], queued=queued, board=summary,
                    pickup={'a-1': 'waiting_for_undo'},
                    stalled=[{'id': 'a-1', 'accounted': {'kind': 'waiting_for_undo'}}])
                self.assertEqual(result.returncode, 4, result.stderr)
                self.assertEqual(out['board'], 'empty')
                self.assertNotIn('a-1', result.stdout)

    def test_waiting_for_slot_is_accounted_not_work(self):
        for why in ('limit_unset', 'limit_reached'):
            with self.subTest(why=why):
                state = {'kind': 'waiting_for_slot', 'why': why}
                result, out = self.run_script(
                    [ticket('a-1', 'open', go=GO)], queued=['a-1'],
                    pickup={'a-1': 'waiting_for_slot'}, stalled=[{'id': 'a-1', 'accounted': state}])
                self.assertEqual(result.returncode, 4, result.stderr)
                self.assertEqual(out['board'], 'empty')
                self.assertEqual(out['needs_attention'], [])

    def test_slot_wait_reports_whether_the_build_is_prepared(self):
        board = dict(board='empty', stale_holds=[], finished_epics=[], go_outside_queue=[],
                     needs_design=[], needs_attention=[], skipped_builds=[], unreported=[])
        preparations = [('a-1', 'filled'), ('a-2', 'unfilled'), ('a-3', 'missing worktree'),
                        ('a-4', 'missing brief'), ('a-5', 'launched')]
        ids = [key for key, _ in preparations] + ['a-6']  # No loop for a-6.
        stalled = [{'id': key, 'accounted': {'kind': 'waiting_for_slot', 'why': 'limit_reached'}}
                   for key in ids]
        for summary, home_paths in ((None, False), (None, True), (board, False), (board, True)):
            with self.subTest(modern_board=summary is not None, home_paths=home_paths):
                result, out = self.run_script(
                    [ticket(key, 'open', go=GO) for key in ids], queued=ids if summary is None else None,
                    pickup=dict.fromkeys(ids, 'waiting_for_slot'), stalled=stalled, board=summary,
                    preparations=preparations, home_paths=home_paths)
                self.assertEqual(result.returncode, 4, result.stderr)
                self.assertEqual(out['board'], 'empty')
                self.assertEqual(out.get('waiting_for_slot'), [
                    {'id': 'a-1', 'prepared': True}, {'id': 'a-2', 'prepared': False},
                    {'id': 'a-3', 'prepared': False}, {'id': 'a-4', 'prepared': False},
                    {'id': 'a-5', 'prepared': False}, {'id': 'a-6', 'prepared': False},
                ])

    def test_map_pickup_is_listed_under_map_not_work(self):
        result, out = self.run_script(
            [ticket('a-1', 'open', go=GO, kind='decision', labels=['wayfinder:research'])],
            queued=['a-1'], pickup={'a-1': 'map'},
            stalled=[{'id': 'a-1', 'accounted': {'kind': 'held'}}])
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['board'], 'empty')
        self.assertEqual(out['map'], [{'id': 'a-1', 'title': 'a-1'}])
        self.assertEqual(out['needs_attention'], [])
        self.assertEqual(out['go_outside_queue'], [])
        self.assertEqual(out['unreported'], [])

    def test_wayfinder_label_reclassifies_unclaimed_or_waiting_for_slot_as_map(self):
        for pickup in ('unclaimed', 'waiting_for_slot'):
            with self.subTest(pickup=pickup):
                result, out = self.run_script(
                    [ticket('a-1', 'open', go=GO, kind='decision', labels=['wayfinder:research']),
                     ticket('a-2', 'open', go=GO)],
                    queued=['a-1', 'a-2'], pickup={'a-1': pickup, 'a-2': 'unclaimed'})
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(out['board'], 'work')
                self.assertEqual(out['map'], [{'id': 'a-1', 'title': 'a-1'}])
                self.assertEqual(out['needs_attention'], [])
                self.assertEqual(out['go_outside_queue'], [])

    def test_wayfinder_map_epic_is_map_not_unclaimed_or_stalled(self):
        result, out = self.run_script(
            [ticket('m-1', 'open', go=GO, kind='epic', labels=['wayfinder:map']),
             ticket('m-1.1', 'open', go=GO, kind='decision', labels=['wayfinder:grilling'])],
            queued=['m-1', 'm-1.1'], pickup={'m-1': 'unclaimed', 'm-1.1': 'unclaimed'},
            stalled=[{'id': 'm-1', 'accounted': {'kind': 'stalled', 'root': 'x', 'why': 'why'}},
                     {'id': 'm-1.1', 'accounted': {'kind': 'stalled', 'root': 'm-1', 'why': 'why'}}])
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['board'], 'empty')
        self.assertEqual(out['map'], [{'id': 'm-1', 'title': 'm-1'}, {'id': 'm-1.1', 'title': 'm-1.1'}])
        self.assertEqual(out['go_outside_queue'], [])
        self.assertEqual(out['needs_attention'], [])

    def test_wayfinder_go_mark_outside_queue_is_not_reported(self):
        result, out = self.run_script(
            [ticket('a-1', 'open', go=GO, kind='decision', labels=['wayfinder:research'], blocked_by=['a-9'])],
            stalled=[{'id': 'a-1', 'accounted': {'kind': 'stalled', 'root': 'a-7', 'why': 'blocked'}}])
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['go_outside_queue'], [])
        self.assertEqual(out['board'], 'empty')

    def test_pending_design_is_accounted_not_work(self):
        result, out = self.run_script(
            [ticket('a-1', 'open', go=GO)], queued=['a-1'],
            pickup={'a-1': 'needs_design'}, why={'a-1': 'pending'},
            stalled=[{'id': 'a-1', 'accounted': {'kind': 'asked'}}])
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['board'], 'empty')
        self.assertNotIn('a-1', result.stdout)

    def test_design_work_lists_only_actionable_reasons(self):
        why = {'a-1': 'missing', 'a-2': 'incomplete', 'a-3': 'not_approved', 'a-4': 'pending'}
        result, out = self.run_script(
            [ticket(key, 'open', go=GO) for key in why], queued=list(why),
            pickup=dict.fromkeys(why, 'needs_design'), why=why,
            stalled=[{'id': 'a-1', 'accounted': {'kind': 'stalled'}}])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['board'], 'work')
        self.assertEqual(out['needs_design'], [{'id': key, 'why': reason}
                                              for key, reason in why.items() if reason != 'pending'])
        self.assertEqual(out['needs_attention'], [])

    def test_design_does_not_hide_a_stopped_terminal(self):
        evidence = {'kind': 'build_error', 'terminal': 't7'}
        result, out = self.run_script(
            [ticket('a-1', 'open', go=GO)], queued=['a-1'],
            pickup={'a-1': 'needs_design'}, why={'a-1': 'missing'},
            stalled=[{'id': 'a-1', 'accounted': evidence}])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['needs_design'], [{'id': 'a-1', 'why': 'missing'}])
        self.assertEqual(out['needs_attention'], [{'id': 'a-1', **evidence}])

    def test_unknown_or_absent_design_reason_fails(self):
        for why in ({'a-1': 'future'}, {}):
            with self.subTest(why=why):
                result, _ = self.run_script([ticket('a-1', 'open', go=GO)], queued=['a-1'],
                                            pickup={'a-1': 'needs_design'}, why=why)
                self.assertEqual(result.returncode, 1)
                self.assertIn('unknown needs_design why for a-1', result.stderr)

    def test_no_available_pickup_is_empty(self):
        pickup = {'a-1': 'held', 'a-2': 'waiting_on_you', 'a-3': 'building'}
        result, out = self.run_script(
            [ticket(key, 'open', go=GO) for key in pickup] +
            [ticket('a-4', 'open', blocked_by=['a-1']), ticket('a-5', 'deferred'),
             ticket('a-6', 'open', kind='epic')], queued=list(pickup), pickup=pickup)
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out, {'pending_instructions': [], 'go_outside_queue': [], 'board': 'empty', 'unreported': [],
                               'stale_holds': [], 'needs_attention': [], 'finished_epics': []})

    def test_stopped_live_build_without_go_wakes_the_coordinator(self):
        for board in (None, lambda root: board_with_reports(root, [])):
            with self.subTest(modern=board is not None):
                result, out = self.run_script([ticket('x-2', 'in_progress')], board=board,
                                              live_builds=[('x-2', 'done', {})])
                self.assertEqual(out['needs_attention'], [dict(id='x-2', kind='turn_ended', terminal='t0')])
                self.assertEqual(out['board'], 'work')
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_only_reports_newer_than_current_brief_suppress_attention(self):
        ids = ['x-1', 'x-2', 'x-3']
        for board in (None, lambda root: board_with_reports(root, ['x-3'])):
            with self.subTest(modern=board is not None):
                result, out = self.run_script(
                    [ticket(key, 'in_progress') for key in ids], board=board,
                    live_builds=[(key, 'idle', {}) for key in ids],
                    live_report_times={'x-1': 99, 'x-2': 100, 'x-3': 101})
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(out['needs_attention'], [dict(id='x-1', kind='turn_ended', terminal='t0'),
                                                          dict(id='x-2', kind='turn_ended', terminal='t1')])
                self.assertEqual([row['id'] for row in out['unreported']], ['x-3'])

    def test_only_a_live_matching_build_can_need_attention(self):
        builds = [('x-1', 'done', {'role': 'issue-chat'}), ('x-2', 'idle', {'scratch': '1'}),
                  ('x-3', 'done', {'ticket': 'elsewhere-3'}), ('x-4', 'working', {}),
                  ('x-5', 'done', {}), ('elsewhere-1', 'done', {})]
        result, out = self.run_script(
            [ticket(key, 'in_progress') for key, _, _ in builds[:-1]],
            board=lambda root: board_with_reports(root, []), live_builds=builds,
            loop_addresses={'x-5': 't99'})
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['needs_attention'], [])

    def test_native_status_and_stalled_rows_account_for_each_build_once(self):
        builds = [('x-1', 'done', {}), ('x-2', 'blocked', {}), ('x-3', 'error', {}), ('x-4', 'idle', {})]
        first = dict(id='x-1', kind='turn_ended', terminal='t0')
        stalled = [dict(id='x-1', accounted=dict(kind='turn_ended', terminal='t0')),
                   dict(id='x-4', accounted=dict(kind='held'))]
        for board in (None, lambda root: dict(board_with_reports(root, []), needs_attention=[first])):
            with self.subTest(modern=board is not None):
                result, out = self.run_script(
                    [ticket(key, 'in_progress', GO if key in ('x-1', 'x-4') else None)
                     for key, _, _ in builds], live_builds=builds, stalled=stalled, board=board)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(out['needs_attention'], [first, dict(id='x-2', kind='build_blocked', terminal='t1'),
                                                          dict(id='x-3', kind='build_error', terminal='t2')])

    def test_stopped_builds_are_scoped_to_the_coordinator(self):
        rows = [dict(ticket('x-1', 'open', kind='epic'), parent=None),
                dict(ticket('x-1.1', 'in_progress'), parent='x-1'),
                dict(ticket('x-2', 'in_progress'), parent=None)]
        result, out = self.run_script(rows, board=lambda root: board_with_reports(root, []),
                                      labels={'role': 'coordinator', 'scope': 'x-1'}, scope='x-1',
                                      live_builds=[('x-1.1', 'done', {}), ('x-2', 'done', {})])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['needs_attention'], [dict(id='x-1.1', kind='turn_ended', terminal='t0')])

    def test_unreadable_or_incomplete_herdr_is_unknown(self):
        for failure in ('ls', 'missing state', 'get', 'missing labels', 'missing status'):
            with self.subTest(failure=failure):
                result, out = self.run_script(
                    [ticket('x-2', 'in_progress')], board=lambda root: board_with_reports(root, []),
                    live_builds=[('x-2', 'done', {})], hc_failure=failure)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIsNone(out)
                self.assertIn('go-state:', result.stderr)

    def test_unknown_native_status_only_matters_for_a_recorded_terminal(self):
        for status, unrelated, expected in (('done', 'waiting', 0), ('waiting', 'done', 1)):
            with self.subTest(candidate=status):
                result, out = self.run_script(
                    [ticket('x-2', 'in_progress')], board=lambda root: board_with_reports(root, []),
                    live_builds=[('x-2', status, {}), ('elsewhere-1', unrelated, {})])
                self.assertEqual(result.returncode, expected, result.stderr)
                if expected == 1:
                    self.assertIsNone(out)
                    self.assertIn('incomplete hc terminal list', result.stderr)
                else:
                    self.assertEqual(out['needs_attention'], [dict(id='x-2', kind='turn_ended', terminal='t0')])

    def test_only_duplicate_candidate_addresses_are_unknown(self):
        for duplicate, expected in (('duplicate unrelated', 0), ('duplicate candidate', 1)):
            with self.subTest(duplicate=duplicate):
                result, out = self.run_script(
                    [ticket('x-2', 'in_progress')], board=lambda root: board_with_reports(root, []),
                    live_builds=[('x-2', 'done', {}), ('elsewhere-1', 'done', {})], hc_failure=duplicate)
                self.assertEqual(result.returncode, expected, result.stderr)
                if expected == 1:
                    self.assertIsNone(out)
                else:
                    self.assertEqual(out['needs_attention'], [dict(id='x-2', kind='turn_ended', terminal='t0')])

    def test_unrelated_row_without_state_still_makes_listing_unknown(self):
        result, out = self.run_script(
            [ticket('x-2', 'in_progress')], board=lambda root: board_with_reports(root, []),
            live_builds=[('x-2', 'done', {}), ('elsewhere-1', 'done', {})],
            hc_failure='unrelated missing state')
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIsNone(out)

    def test_disconnected_machine_cannot_rule_out_its_recorded_build(self):
        result, out = self.run_script(
            [ticket('x-2', 'in_progress')], board=lambda root: board_with_reports(root, []),
            live_builds=[('x-2', 'done', {})], loop_addresses={'x-2': 'remote/t0'})
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIsNone(out)
        self.assertIn('incomplete hc terminal list for remote', result.stderr)

    def test_build_that_resumes_during_the_read_does_not_wake_coordinator(self):
        result, out = self.run_script(
            [ticket('x-2', 'in_progress')], board=lambda root: board_with_reports(root, []),
            live_builds=[('x-2', 'done', {})], hc_failure='resumed')
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['needs_attention'], [])

    def test_stopped_build_needs_attention_even_outside_ready(self):
        for kind in ('turn_ended', 'build_blocked', 'build_error'):
            for queued in ([], ['a-1']):
                with self.subTest(kind=kind, queued=queued):
                    evidence = {'kind': kind, 'terminal': 't7'}
                    result, out = self.run_script(
                        [ticket('a-1', 'in_progress', go=GO)], queued=queued, pickup={'a-1': kind},
                        stalled=[{'id': 'a-1', 'accounted': evidence}])
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(out['board'], 'work')
                    self.assertEqual(out['needs_attention'], [{'id': 'a-1', **evidence}])

    def test_stalled_wait_or_review_overrides_offline_pickup(self):
        for kind in ('in_review', 'waiting_on_you', 'asked', 'held', 'building'):
            with self.subTest(kind=kind):
                result, out = self.run_script(
                    [ticket('a-1', 'open', go=GO)], queued=['a-1'], pickup={'a-1': 'turn_ended'},
                    stalled=[{'id': 'a-1', 'accounted': {'kind': kind}}])
                self.assertEqual(result.returncode, 4, result.stderr)
                self.assertEqual(out['needs_attention'], [])

    def test_skipped_pull_read_requires_manual_check(self):
        reason = 'Pull request read skipped.'
        evidence = {'kind': 'turn_ended', 'terminal': 't7'}
        result, out = self.run_script(
            [ticket('a-1', 'open', go=GO)], queued=['a-1'], pickup={'a-1': 'turn_ended'},
            stalled=[{'id': 'a-1', 'accounted': evidence}], skipped=['Terminals were not read.', reason])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['board'], 'work')
        self.assertEqual(out['needs_attention'], [])
        self.assertEqual(out['skipped'], [{'id': 'a-1', **evidence, 'reason': reason}])

    def test_failed_pr_read_cannot_hide_skipped_build_with_report(self):
        result, out = self.run_script(
            [ticket('a-1', 'in_progress', go=GO)], builds=[('a-1', 'done', True)], published=None,
            stalled=[{'id': 'a-1', 'accounted': {'kind': 'turn_ended', 'terminal': 't0'}}],
            skipped=['Pull request read skipped.'])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['skipped'][0]['id'], 'a-1')
        self.assertEqual(out['unreported'], [])

    def test_unapproved_ready_ticket_is_work(self):
        result, out = self.run_script([ticket('a-1', 'open')], ready=['a-1'])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['board'], 'work')

    def test_unreadable_ready_or_unknown_pickup_is_not_empty(self):
        for args in ({'ready': None}, {'ready': {}}, {'queued': ['a-1'], 'pickup': {'a-1': 'unknown'}}):
            with self.subTest(args=args):
                result, out = self.run_script([ticket('a-1', 'open')], **args)
                self.assertEqual(result.returncode, 1)
                self.assertIsNone(out)
                self.assertIn('go-state:', result.stderr)

    def test_approved_blocker_accounts_only_for_its_own_row(self):
        blocked = ticket('a-1', 'open', go=GO, blocked_by=['a-9'])
        row = {'id': 'a-1', 'accounted': {'kind': 'blocked_by', 'ticket': 'a-9',
                                         'reason': 'blocked by a-9'}}
        with self.subTest('accounted'):
            result, out = self.run_script([blocked], stalled=[row])
            self.assertEqual(result.returncode, 4, result.stderr)
            self.assertEqual(out['go_outside_queue'], [])
        with self.subTest('same blocker, no row for a-2'):
            other = ticket('a-2', 'open', go=GO, blocked_by=['a-9'])
            result, out = self.run_script([blocked, other], stalled=[row])
            self.assertEqual(result.returncode, 3, result.stderr)
            self.assertEqual(out['go_outside_queue'], [
                {'id': 'a-2', 'title': 'a-2', 'go': True, 'status': 'open', 'blocked_by': ['a-9']}])

    def test_stalled_go_mark_reports_dockets_root_and_why(self):
        result, out = self.run_script(
            [ticket('a-1', 'open', go=GO, blocked_by=['a-9'])],
            stalled=[{'id': 'a-1', 'accounted': {'kind': 'stalled', 'root': 'a-7',
                                                 'why': 'blocked by a-9'}}])
        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertEqual(out['go_outside_queue'], [
            {'id': 'a-1', 'title': 'a-1', 'go': True, 'status': 'open', 'blocked_by': ['a-9'],
             'root': 'a-7', 'why': 'blocked by a-9'}])

    def test_go_mark_on_blocked_or_deferred_ticket_is_reported(self):
        result, out = self.run_script(
            [ticket('a-1', 'open', go=GO, blocked_by=['a-9']), ticket('a-2', 'deferred', go=GO)])
        self.assertEqual(result.returncode, 3)
        self.assertEqual(out['board'], 'empty')
        self.assertEqual([(r['id'], r['status'], r['blocked_by']) for r in out['go_outside_queue']],
                         [('a-1', 'open', ['a-9']), ('a-2', 'deferred', [])])

    def test_live_primary_and_held_secondary_are_not_hidden_marks(self):
        result, out = self.run_script(
            [ticket('a-1', 'open', go=GO), ticket('a-2', 'open', go=GO),
             ticket('a-3', 'open', go=GO, blocked_by=['a-1'])],
            queued=['a-2'], running=['a-1'], pickup={'a-2': 'held'})
        self.assertEqual(result.returncode, 3, result.stderr)
        self.assertEqual([r['id'] for r in out['go_outside_queue']], ['a-3'])

    def test_unknown_running_count_cannot_establish_hidden_marks(self):
        result, out = self.run_script([ticket('a-1', 'open', go=GO)], running=None)
        self.assertEqual(result.returncode, 1)
        self.assertIsNone(out)
        self.assertIn('cannot verify live ticket labels', result.stderr)

    def test_unreadable_queue_is_unknown_not_empty(self):
        result, out = self.run_script([ticket('a-1', 'open', go=GO)], queued=None)
        self.assertEqual(result.returncode, 1)
        self.assertIsNone(out)
        self.assertIn('go-state:', result.stderr)

    def test_limit_hold_waits_while_marked_and_resumes_when_cleared_legacy(self):
        now = datetime.now(timezone.utc)
        old = (now - timedelta(hours=2)).isoformat()
        recent = (now - timedelta(minutes=5)).isoformat()
        future = (now + timedelta(hours=2)).isoformat()
        past = (now - timedelta(minutes=1)).isoformat()
        holds = {
            'a-1': dict(at=old, waits_on='rescope', reason='limit:google-ai-ultra/gemini-4-neon Waiting for Pi'),
            'a-2': dict(at=old, waits_on='rescope', reason='limit:agy:gemini-4-neon-medium Waiting for agy'),
            'a-3': dict(at=recent, waits_on='rescope', reason='limit:openai-codex/gpt-6.3-astra Expired mark'),
            'a-4': dict(at=recent, waits_on='rescope', reason='limit:anthropic/claude-opus-5-5 Unmarked'),
        }
        limits = {
            'google-ai-ultra/gemini-4-neon': {'reason': '429', 'until': None},
            'agy:gemini-4-neon-medium': {'reason': '429', 'until': future},
            'openai-codex/gpt-6.3-astra': {'reason': '429', 'until': past},
        }
        result, out = self.run_script(
            [ticket(k, 'in_progress') for k in holds],
            builds=[(k, 'done', True) for k in holds],
            holds=holds, limits=limits)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['board'], 'work')
        self.assertEqual(out['limit_holds'], [
            {'id': 'a-1', 'model': 'google-ai-ultra/gemini-4-neon',
             'reason': holds['a-1']['reason'], 'until': None},
            {'id': 'a-2', 'model': 'agy:gemini-4-neon-medium',
             'reason': holds['a-2']['reason'], 'until': future},
        ])
        self.assertEqual(out['ready_to_resume'], [
            {'id': 'a-3', 'model': 'openai-codex/gpt-6.3-astra', 'reason': holds['a-3']['reason']},
            {'id': 'a-4', 'model': 'anthropic/claude-opus-5-5', 'reason': holds['a-4']['reason']},
        ])
        self.assertEqual(out['stale_holds'], [
            {'id': 'a-3', 'reason': holds['a-3']['reason'], 'age_minutes': 5,
             'limit_cleared': True, 'model': 'openai-codex/gpt-6.3-astra'},
            {'id': 'a-4', 'reason': holds['a-4']['reason'], 'age_minutes': 5,
             'limit_cleared': True, 'model': 'anthropic/claude-opus-5-5'},
        ])
        self.assertEqual([r['id'] for r in out['unreported']], ['a-3', 'a-4'])

    def test_limit_hold_on_docket_board_waits_while_marked_and_resumes_when_cleared(self):
        now = datetime.now(timezone.utc)
        recent = (now - timedelta(minutes=7)).isoformat()
        future = (now + timedelta(hours=1)).isoformat()
        r1 = 'limit:google-ai-ultra/gemini-4-neon Waiting for Pi'
        r2 = 'limit:openai-codex/gpt-6.3-astra Cleared recently'
        r3 = 'limit:agy:gemini-4-neon-medium Cleared old'
        stalled = [
            {'id': 'a-1', 'accounted': {'kind': 'held', 'reason': r1}},
            {'id': 'a-2', 'accounted': {'kind': 'held', 'reason': r2}},
            {'id': 'a-3', 'accounted': {'kind': 'held', 'reason': r3}},
        ]
        # While a-1 is the only limit hold and is marked limited, board stays empty
        # even if docket flagged it in stale_holds and unreported.
        waiting_board = dict(
            board='empty',
            stale_holds=[{'id': 'a-1', 'reason': r1, 'age_minutes': 90}],
            finished_epics=[], go_outside_queue=[], needs_design=[],
            needs_attention=[], skipped_builds=[],
            unreported=[{'id': 'a-1', 'report': '/tmp/builds/a-1/report.md'}],
        )
        result, out = self.run_script(
            [], board=waiting_board, stalled=[stalled[0]],
            limits={'google-ai-ultra/gemini-4-neon': {'reason': '429', 'until': future}},
            holds={})
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['board'], 'empty')
        self.assertEqual(out['stale_holds'], [])
        self.assertEqual(out['unreported'], [])
        self.assertEqual(out['limit_holds'], [
            {'id': 'a-1', 'model': 'google-ai-ultra/gemini-4-neon', 'reason': r1, 'until': future},
        ])
        self.assertNotIn('ready_to_resume', out)

        # When a-2 (recent, not in docket stale_holds) and a-3 (already in docket stale_holds)
        # have no active limit mark, both show in ready_to_resume and stale_holds with board='work'.
        mixed_board = dict(
            board='empty',
            stale_holds=[
                {'id': 'a-1', 'reason': r1, 'age_minutes': 90},
                {'id': 'a-3', 'reason': r3, 'age_minutes': 90},
            ],
            finished_epics=[], go_outside_queue=[], needs_design=[],
            needs_attention=[], skipped_builds=[],
            unreported=[{'id': 'a-1', 'report': '/tmp/builds/a-1/report.md'}],
        )
        result, out = self.run_script(
            [], board=mixed_board, stalled=stalled,
            limits={'google-ai-ultra/gemini-4-neon': {'reason': '429', 'until': future}},
            holds={'a-2': {'at': recent, 'waits_on': 'rescope', 'reason': r2}})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['board'], 'work')
        self.assertEqual(out['unreported'], [])
        self.assertEqual(out['limit_holds'], [
            {'id': 'a-1', 'model': 'google-ai-ultra/gemini-4-neon', 'reason': r1, 'until': future},
        ])
        self.assertEqual(out['ready_to_resume'], [
            {'id': 'a-2', 'model': 'openai-codex/gpt-6.3-astra', 'reason': r2},
            {'id': 'a-3', 'model': 'agy:gemini-4-neon-medium', 'reason': r3},
        ])
        self.assertEqual(out['stale_holds'], [
            {'id': 'a-3', 'reason': r3, 'age_minutes': 90,
             'limit_cleared': True, 'model': 'agy:gemini-4-neon-medium'},
            {'id': 'a-2', 'reason': r2, 'age_minutes': 7,
             'limit_cleared': True, 'model': 'openai-codex/gpt-6.3-astra'},
        ])

    def test_corrupt_limited_json_fails_closed_when_limit_hold_present(self):
        board = dict(
            board='empty', stale_holds=[], finished_epics=[], go_outside_queue=[],
            needs_design=[], needs_attention=[], skipped_builds=[], unreported=[],
        )
        stalled = [{'id': 'a-1', 'accounted': {'kind': 'held', 'reason': 'limit:google-ai-ultra/gemini-4-neon'}}]
        result, out = self.run_script([], board=board, stalled=stalled, limits='{not json')
        self.assertEqual(result.returncode, 1)
        self.assertIsNone(out)
        self.assertIn('go-state:', result.stderr)

    def test_gate_stalled_board_passes_holder_fields_through_as_work(self):
        attention = [
            {
                'id': 'a-1',
                'kind': 'gate_stalled',
                'terminal': 't8',
                'stall': 'blocked_on_lock',
                'elapsed_minutes': 47,
                'holder': {
                    'pid': 77777,
                    'command': 'cargo test -p docket-window',
                    'worktree': '/tmp/holder-wt',
                },
            },
            {
                'id': 'a-2',
                'kind': 'gate_stalled',
                'terminal': 't9',
                'stall': 'running_gate',
                'elapsed_minutes': 62,
                'holder': {
                    'pid': 88888,
                    'command': 'bash scripts/gate.sh',
                    'worktree': None,
                },
            },
        ]
        board = dict(
            board='work', stale_holds=[], finished_epics=[], go_outside_queue=[],
            needs_design=[], needs_attention=attention, skipped_builds=[], unreported=[],
        )
        stalled = [
            {'id': row['id'], 'accounted': {'kind': 'gate_stalled', 'terminal': row['terminal'],
                                            'stall': row['stall'], 'elapsed_minutes': row['elapsed_minutes'],
                                            'holder': row['holder']}}
            for row in attention
        ]
        result, out = self.run_script([], queued=None, board=board, stalled=stalled, holds={})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['board'], 'work')
        self.assertEqual(out['needs_attention'], attention)
        self.assertEqual(out['unreported'], [])
        self.assertEqual(out['stale_holds'], [])

    def test_slot_waiting_or_granted_finishing_jobs_are_not_unreported(self):
        keys = ['a-fix', 'a-resume', 'a-step', 'a-granted', 'a-pick', 'a-plain']
        waiting = [
            {'ticket': 'a-fix', 'job': 'fix_round'},
            {'ticket': 'a-resume', 'job': 'resume'},
            {'ticket': 'a-step', 'job': 'step_up'},
            {'ticket': 'a-pick', 'job': 'after_pick'},
        ]
        granted = [{'ticket': 'a-granted', 'job': 'fix_round'}]
        with self.subTest('legacy'):
            result, out = self.run_script(
                [ticket(k, 'in_progress') for k in keys],
                builds=[(k, 'idle', True) for k in keys],
                capacity_waiting=waiting, capacity_granted=granted, read_grants=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual([r['id'] for r in out['unreported']], ['a-pick', 'a-plain'])
        with self.subTest('board'):
            board = dict(board='empty', stale_holds=[], finished_epics=[], go_outside_queue=[],
                         needs_design=[], needs_attention=[], skipped_builds=[],
                         unreported=[{'id': k, 'report': f'/tmp/{k}/report-r2.md'} for k in keys])
            result, out = self.run_script(
                [ticket(k, 'in_progress') for k in keys],
                board=board, capacity_waiting=waiting, capacity_granted=granted, read_grants=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual([r['id'] for r in out['unreported']], ['a-pick', 'a-plain'])

    def test_approved_pull_request_hold_is_ready_for_coordinator(self):
        url = 'https://github.com/example/demo/pull/7'
        head = 'a' * 40
        hold = dict(at=datetime.now(timezone.utc).isoformat(), waits_on=url, reason='Merge pull request 7')
        record = dict(version=1, pull=url, head=head, approved=True, reason='owner_approved',
                      approved_at='2026-12-18T18:00:00Z')
        result, out = self.run_script([ticket('a-1', 'in_progress')], holds={'a-1': hold},
                                      pulls={url: dict(headRefOid=head, state='OPEN')},
                                      pull_records={url: record})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['board'], 'work')
        self.assertEqual(out['stale_holds'], [{'id': 'a-1', 'reason': 'Merge pull request 7',
                                              'age_minutes': 0, 'pull_request_approved': True}])

    def test_unapproved_or_moved_pull_request_hold_keeps_waiting(self):
        url = 'https://github.com/example/demo/pull/7'
        head = 'a' * 40
        hold = dict(at=datetime.now(timezone.utc).isoformat(), waits_on=url, reason='Merge pull request 7')
        approved = dict(version=1, pull=url, head=head, approved=True, reason='owner_approved')
        cases = {
            'unapproved': (dict(version=1, pull=url, head=head, approved=False, reason='missing'),
                           dict(headRefOid=head, state='OPEN')),
            'moved head': (dict(approved, head='b' * 40), dict(headRefOid=head, state='OPEN')),
            'merged': (approved, dict(headRefOid=head, state='MERGED')),
        }
        for name, (record, view) in cases.items():
            with self.subTest(name):
                result, out = self.run_script([ticket('a-1', 'in_progress')], holds={'a-1': hold},
                                              pulls={url: view}, pull_records={url: record})
                self.assertEqual(result.returncode, 4, result.stderr)
                self.assertEqual(out['stale_holds'], [])

    def test_answered_question_and_done_step_holds_are_ready_for_coordinator(self):
        question = 'a-q-0123456789abcdef'
        step = 'a-s-0123456789abcdef'
        now = datetime.now(timezone.utc).isoformat()
        holds = {'a-1': dict(at=now, waits_on=question, reason='Connect display'),
                 'a-2': dict(at=now, waits_on=step, reason='Run seed')}
        result, out = self.run_script([ticket('a-1', 'in_progress'), ticket('a-2', 'in_progress')],
                                      holds=holds, questions=[dict(id=question, status='answered')],
                                      steps=[dict(id=step, state='done')])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['stale_holds'], [
            {'id': 'a-1', 'reason': 'Connect display', 'age_minutes': 0, 'question_answered': True},
            {'id': 'a-2', 'reason': 'Run seed', 'age_minutes': 0, 'step_done': True},
        ])

    def test_docket_board_still_reports_approved_pull_request_hold(self):
        url = 'https://github.com/example/demo/pull/7'
        head = 'a' * 40
        hold = dict(at=datetime.now(timezone.utc).isoformat(), waits_on=url, reason='Merge pull request 7')
        record = dict(version=1, pull=url, head=head, approved=True, reason='owner_approved')
        board = dict(board='empty', stale_holds=[], finished_epics=[], go_outside_queue=[],
                     needs_design=[], needs_attention=[], skipped_builds=[], unreported=[])
        result, out = self.run_script([ticket('a-1', 'in_progress')], holds={'a-1': hold}, board=board,
                                      pulls={url: dict(headRefOid=head, state='OPEN')},
                                      pull_records={url: record})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['board'], 'work')
        self.assertEqual(out['stale_holds'], [{'id': 'a-1', 'reason': 'Merge pull request 7',
                                              'age_minutes': 0, 'pull_request_approved': True}])

    def test_granted_pickup_on_legacy_path_is_work(self):
        result, out = self.run_script(
            [ticket('a-1', 'open', go=GO)], queued=['a-1'], pickup={'a-1': 'granted'})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['board'], 'work')
        self.assertEqual(out['go_outside_queue'], [])

    def test_map_pickup_on_legacy_path_is_empty_and_not_actionable(self):
        result, out = self.run_script(
            [ticket('a-1', 'open', go=GO)], queued=['a-1'], ready=['a-1'], pickup={'a-1': 'map'})
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['board'], 'empty')
        for key in ('go_outside_queue', 'needs_design', 'needs_attention', 'skipped',
                    'unreported', 'stale_holds', 'finished_epics', 'ready_to_resume'):
            self.assertEqual(out.get(key, []), [], key)

    def test_consumer_contract_v1_pickups_accepted(self):
        contract = json.loads(Path(__file__).resolve().with_name('consumer_contract.json').read_text())
        self.assertEqual(contract['version'], 1)
        self.assertEqual(len(contract['pickup_values']), 13)
        for pickup in contract['pickup_values']:
            with self.subTest(pickup=pickup):
                why = {'a-1': 'pending'} if pickup == 'needs_design' else None
                result, out = self.run_script(
                    [ticket('a-1', 'open', go=GO)], queued=['a-1'], pickup={'a-1': pickup}, why=why)
                expected_code = 0 if pickup in ('unclaimed', 'granted') else 4
                expected_board = 'work' if expected_code == 0 else 'empty'
                self.assertEqual(result.returncode, expected_code, f'{pickup}: {result.stderr}')
                self.assertEqual(out['board'], expected_board, pickup)

    def test_legacy_limit_holds_active_and_cleared(self):
        at = (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat()
        holds = {'a-1': {'reason': 'limit:agy:gemini-4-neon-medium Quota reached', 'waits_on': 'rescope', 'at': at}}
        future = '2099-01-01T00:00:00+00:00'
        result, out = self.run_script(
            [ticket('a-1', 'open', go=GO)], queued=['a-1'], pickup={'a-1': 'held'}, holds=holds,
            limited={'agy:gemini-4-neon-medium': {'reason': '429', 'until': future}})
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['board'], 'empty')
        self.assertEqual(out['stale_holds'], [])
        self.assertNotIn('ready_to_resume', out)
        self.assertEqual(out['limit_holds'], [{
            'id': 'a-1', 'model': 'agy:gemini-4-neon-medium',
            'reason': holds['a-1']['reason'], 'until': future}])

        # Expired/absent mark moves the hold to ready_to_resume and stale_holds with limit_cleared.
        result, out = self.run_script(
            [ticket('a-1', 'open', go=GO)], queued=['a-1'], pickup={'a-1': 'held'}, holds=holds,
            limited={'agy:gemini-4-neon-medium': {'reason': '429', 'until': '2020-01-01T00:00:00+00:00'}})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['board'], 'work')
        self.assertNotIn('limit_holds', out)
        self.assertEqual(out['ready_to_resume'], [{
            'id': 'a-1', 'model': 'agy:gemini-4-neon-medium', 'reason': holds['a-1']['reason']}])
        self.assertEqual(len(out['stale_holds']), 1)
        self.assertTrue(out['stale_holds'][0]['limit_cleared'])
        self.assertEqual(out['stale_holds'][0]['model'], 'agy:gemini-4-neon-medium')

    def test_board_limit_holds_alongside_settled_hold(self):
        at = (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat()
        holds = {
            'a-lim': {'reason': 'limit:agy:gemini-4-neon-medium Waiting', 'waits_on': 'rescope', 'at': at},
            'a-act': {'reason': 'limit:anthropic/claude-haiku-5-5 Waiting', 'waits_on': 'rescope', 'at': at},
            'a-q': {'reason': 'waiting', 'waits_on': 'a-q-1', 'at': at},
        }
        future = '2099-01-01T00:00:00+00:00'
        board = dict(
            board='empty', stale_holds=[{'id': 'a-act', 'reason': holds['a-act']['reason'], 'age_minutes': 120}],
            finished_epics=[], go_outside_queue=[], needs_design=[], needs_attention=[],
            skipped_builds=[], unreported=[],
        )
        stalled = [
            {'id': 'a-lim', 'accounted': {'kind': 'held', 'reason': holds['a-lim']['reason']}},
            {'id': 'a-act', 'accounted': {'kind': 'held', 'reason': holds['a-act']['reason']}},
        ]
        questions = [{'id': 'a-q-1', 'ticket': 'a-q', 'status': 'answered'}]
        result, out = self.run_script(
            [], holds=holds, board=board, stalled=stalled, questions=questions,
            limited={'anthropic/claude-haiku-5-5': {'reason': '429', 'until': future}})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['board'], 'work')
        self.assertEqual([r['id'] for r in out['limit_holds']], ['a-act'])
        self.assertEqual([r['id'] for r in out['ready_to_resume']], ['a-lim'])
        by_id = {r['id']: r for r in out['stale_holds']}
        self.assertNotIn('a-act', by_id)
        self.assertTrue(by_id['a-lim']['limit_cleared'])
        self.assertTrue(by_id['a-q']['question_answered'])

    def test_documented_limit_hold_format_and_board_skips_settled_limit_hold(self):
        at = (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat()
        reason = 'limit:agy/gemini-4-neon Individual quota reached. Resets in 1h53m'
        holds = {'a-doc': {'reason': reason, 'waits_on': 'rescope', 'at': at}}
        future = '2099-01-01T00:00:00+00:00'
        # Before reset: appears in limit_holds.
        result, out = self.run_script(
            [ticket('a-doc', 'open', go=GO)], queued=['a-doc'], pickup={'a-doc': 'held'}, holds=holds,
            limited={'agy/gemini-4-neon': {'reason': 'Individual quota reached. Resets in 1h53m', 'until': future}})
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out['limit_holds'], [{
            'id': 'a-doc', 'model': 'agy/gemini-4-neon', 'reason': reason, 'until': future}])
        self.assertNotIn('ready_to_resume', out)

        # After reset: appears in ready_to_resume.
        result, out = self.run_script(
            [ticket('a-doc', 'open', go=GO)], queued=['a-doc'], pickup={'a-doc': 'held'}, holds=holds,
            limited={'agy/gemini-4-neon': {'reason': 'Individual quota reached. Resets in 1h53m',
                                           'until': '2020-01-01T00:00:00+00:00'}})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('limit_holds', out)
        self.assertEqual(out['ready_to_resume'], [{
            'id': 'a-doc', 'model': 'agy/gemini-4-neon', 'reason': reason}])

        # Board path: a limit: hold already settled by sk-m2h is skipped by board_limit_holds.
        settled_holds = {'a-both': {'reason': reason, 'waits_on': 'a-both-q', 'at': at}}
        board = dict(
            board='empty', stale_holds=[{'id': 'a-both', 'reason': reason, 'age_minutes': 120}],
            finished_epics=[], go_outside_queue=[], needs_design=[], needs_attention=[],
            skipped_builds=[], unreported=[],
        )
        stalled = [{'id': 'a-both', 'accounted': {'kind': 'held', 'reason': reason}}]
        questions = [{'id': 'a-both-q', 'ticket': 'a-both', 'status': 'answered'}]
        result, out = self.run_script(
            [], holds=settled_holds, board=board, stalled=stalled, questions=questions,
            limited={'agy/gemini-4-neon': {'reason': '429', 'until': future}})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('limit_holds', out)
        self.assertNotIn('ready_to_resume', out)
        self.assertEqual([r['id'] for r in out['stale_holds']], ['a-both'])
        self.assertTrue(out['stale_holds'][0]['question_answered'])
        self.assertNotIn('limit_cleared', out['stale_holds'][0])


if __name__ == '__main__':
    unittest.main()
