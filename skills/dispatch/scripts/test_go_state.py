from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().with_name('go-state.py')
GO = {'by': 'owner', 'at': '2026-12-13T21:47:13Z'}


def ticket(ticket_id, status, go=None, kind='task', blocked_by=()):
    return {'id': ticket_id, 'title': ticket_id, 'status': status, 'type': kind,
            'go': go, 'blocked_by': list(blocked_by)}


class GoStateTest(unittest.TestCase):
    def run_script(self, tickets, queued=(), running=(), ready=(), pickup=None, builds=(),
                   published=(), holds=None, other=(), stalled=(), skipped=(), questions=(), steps=(),
                   why=None, board=None, labels=None, peer=None, scope=None, chats=(), pulls=None, pull_records=None,
                   capacity_waiting=(), capacity_granted=(), limited=None):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        subprocess.run(['git', 'init', '-q', temp.name], check=True)
        root = Path(temp.name).resolve()
        if other:
            (root / 'other').mkdir()
            (root / 'config/docket').mkdir(parents=True)
            (root / 'config/docket/config.toml').write_text(f'repos = ["{root}/other"]\n')
        terminals = []
        for key, status, current in builds:
            folder = root / 'builds' / key
            folder.mkdir(parents=True)
            address = f't{len(terminals)}'
            terminals.append({'address': address, 'state': 'live', 'status': status})
            (folder / 'loop.md').write_text(
                f'- Branch: fix/{key}\n- Terminal: {address}\n- Report: {folder}/report-r2.md\n')
            (folder / ('report-r2.md' if current else 'report.md')).touch()
        if labels is not None:
            hc = root / 'hc'
            hc.write_text(f'''#!{sys.executable}
import json,sys,os
from pathlib import Path
args = sys.argv[1:]
if args == ['get','t1','--json']:
    Path('own').touch(exist_ok=False)
    print(json.dumps(dict(labels={labels!r})))
elif args == ['ls','--label','role=coordinator','--json']:
    print(json.dumps(dict(terminals=[dict(address='t2',state='live',cwd=os.getcwd())] if {peer!r} else [])))
elif args == ['get','t2','--json']:
    print(json.dumps(dict(labels=dict(role='coordinator',scope={peer!r}))))
else: sys.exit(2)
''')
            hc.chmod(0o755)
        if pulls is not None:
            gh = root / 'gh'
            gh.write_text(
                f'#!{sys.executable}\nimport json,sys\n'
                'assert sys.argv[1:3] == ["pr", "view"]\n'
                f'views = {pulls!r}\n'
                'if sys.argv[3] not in views: sys.exit(2)\n'
                'print(json.dumps(views[sys.argv[3]]))\n')
            gh.chmod(0o755)
        if builds:
            subprocess.run(['git', 'remote', 'add', 'origin', 'https://github.com/example/demo.git'],
                           cwd=root, check=True)
            hc = root / 'hc'
            hc.write_text(
                f'#!{sys.executable}\nimport json,sys\n'
                'if sys.argv[1:] == ["ls", "--all", "--label", "role=issue-chat", "--json"]:\n'
                f'    print(json.dumps(dict(terminals=[dict(address=t) for t in {chats!r}]))); sys.exit()\n'
                'assert sys.argv[1:] == ["ls", "--all", "--json"]\n'
                f'print(json.dumps({{"terminals": {terminals!r}}}))\n')
            hc.chmod(0o755)
            gh = root / 'gh'
            gh.write_text(
                f'#!{sys.executable}\nimport json,sys\n'
                'assert sys.argv[1:4] == ["pr", "list", "--head"]\n'
                f'if {published is None}: sys.exit(1)\n'
                'assert sys.argv[5:7] == ["--state", "open"]\n'
                'assert sys.argv[-2:] == ["--repo", "example/demo"]\n'
                f'print(json.dumps([{{}}] if sys.argv[4] in {published!r} else []))\n')
            gh.chmod(0o755)
        docket = root / 'docket'
        docket.write_text(
            f'#!{sys.executable}\nimport json,sys\n'
            f'tickets={tickets!r}\nqueued={queued!r}\nready={ready!r}\npickup={pickup or {}!r}\n'
            'from pathlib import Path\n'
            f'if Path.cwd().name == "other": tickets={other!r}\n'
            f'if (sys.argv[1] == "stalled" or sys.argv[1:3] == ["ready", "--go"]) and {bool(scope)!r}:\n'
            f'    assert sys.argv[-3:] == ["--scope", {scope!r}, "--json"]\n'
            '    del sys.argv[-3:-1]\n'
            '    Path(sys.argv[1]).touch()\n'
            'if sys.argv[1:]==["ls","--json"]: print(json.dumps([dict({"body":""}, **t) for t in tickets]))\n'
            'elif sys.argv[1:]==["stalled","--json"]:\n'
            f'    print(json.dumps({{"tickets": {stalled!r}, "skipped": {skipped!r}, **{board or {}!r}}}))\n'
            'elif sys.argv[1:] in (["question","ls","--json"], ["step","list","--json"], ["step","list","--all","--json"]):\n'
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
            f'    print(json.dumps({{"ids": {running!r}, "running": {len(running) if running is not None else None}, '
            f'"waiting": {list(capacity_waiting)!r}, "granted": {list(capacity_granted)!r}}}))\n'
            'else: sys.exit(2)\n')
        docket.chmod(0o755)
        env = os.environ.copy()
        env.pop('HC_TERMINAL_ID', None)
        if labels is not None:
            env['HC_TERMINAL_ID'] = 't1'
        state_dir = root / 'state' / 'dispatch'
        if limited is not None:
            state_dir.mkdir(parents=True, exist_ok=True)
            (state_dir / 'limited.json').write_text(json.dumps(limited))
        self.root = root
        result = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True,
                                cwd=temp.name, env={**env, 'PATH': temp.name + os.pathsep + os.defpath, 'HOME': temp.name,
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
        result, out = self.run_script([row], queued=None, board=board, skipped=['not a build'])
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
                capacity_waiting=waiting, capacity_granted=granted)
            self.assertEqual(result.returncode, 4, result.stderr)
            self.assertEqual([r['id'] for r in out['unreported']], ['a-pick', 'a-plain'])
        with self.subTest('board'):
            board = dict(board='empty', stale_holds=[], finished_epics=[], go_outside_queue=[],
                         needs_design=[], needs_attention=[], skipped_builds=[],
                         unreported=[{'id': k, 'report': f'/tmp/{k}/report-r2.md'} for k in keys])
            result, out = self.run_script(
                [ticket(k, 'in_progress') for k in keys],
                board=board, capacity_waiting=waiting, capacity_granted=granted)
            self.assertEqual(result.returncode, 4, result.stderr)
            self.assertEqual([r['id'] for r in out['unreported']], ['a-pick', 'a-plain'])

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
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out['stale_holds'], [{'id': 'a-2', 'reason': 'check', 'age_minutes': 90,
                                              'question_answered': True}])
        self.assertEqual([r['id'] for r in out['unreported']], ['a-2'])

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
        for skip in (reason, {'id': 'a-1', 'reason': reason}):
            with self.subTest(skip=skip):
                result, out = self.run_script(
                    [ticket('a-1', 'open', go=GO)], queued=['a-1'], pickup={'a-1': 'turn_ended'},
                    stalled=[{'id': 'a-1', 'accounted': evidence}], skipped=[skip])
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
