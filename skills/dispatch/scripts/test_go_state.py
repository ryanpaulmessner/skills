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
                   published=(), holds=None, other=()):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        subprocess.run(['git', 'init', '-q', temp.name], check=True)
        root = Path(temp.name)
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
        if builds:
            hc = root / 'hc'
            hc.write_text(
                f'#!{sys.executable}\nimport json,sys\n'
                'assert sys.argv[1:] == ["ls", "--all", "--json"]\n'
                f'print(json.dumps({{"terminals": {terminals!r}}}))\n')
            hc.chmod(0o755)
            gh = root / 'gh'
            gh.write_text(
                f'#!{sys.executable}\nimport json,sys\n'
                'assert sys.argv[1:4] == ["pr", "list", "--head"]\n'
                'assert sys.argv[5:7] == ["--state", "open"]\n'
                f'print(json.dumps([{{}}] if sys.argv[4] in {published!r} else []))\n')
            gh.chmod(0o755)
        docket = root / 'docket'
        docket.write_text(
            f'#!{sys.executable}\nimport json,sys\n'
            f'tickets={tickets!r}\nqueued={queued!r}\nready={ready!r}\npickup={pickup or {}!r}\n'
            'from pathlib import Path\n'
            f'if Path.cwd().name == "other": tickets={other!r}\n'
            'if sys.argv[1:]==["ls","--json"]: print(json.dumps(tickets))\n'
            'elif sys.argv[1:]==["hold","--list","--json"]:\n'
            f'    holds={holds if holds is not None else {}!r}\n'
            '    if holds == "fail": sys.exit(2)\n'
            '    print(json.dumps(holds))\n'
            'elif sys.argv[1:4]==["doc","path","loop"]:\n'
            f'    print(json.dumps({{"path": "{root}/builds/" + sys.argv[4] + "/loop.md"}}))\n'
            'elif sys.argv[1:]==["ready","--go","--json"]:\n'
            '    if queued is None: sys.exit(2)\n'
            '    print(json.dumps([dict(t, pickup=pickup.get(t["id"], "unclaimed"))\n'
            '                      for t in tickets if t["id"] in queued]))\n'
            'elif sys.argv[1:]==["ready","--json"]:\n'
            '    if ready is None: sys.exit(2)\n'
            '    if ready == {}: print("{}"); sys.exit()\n'
            '    print(json.dumps([t for t in tickets if t["id"] in ready or t["id"] in queued]))\n'
            'elif sys.argv[1:]==["capacity","--json"]:\n'
            f'    print(json.dumps({{"ids": {running!r}, "running": {len(running) if running is not None else None}}}))\n'
            'else: sys.exit(2)\n')
        docket.chmod(0o755)
        result = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True,
                                cwd=temp.name, env={**os.environ, 'PATH': temp.name,
                                                    'XDG_CONFIG_HOME': str(root / 'config')})
        return result, (json.loads(result.stdout) if result.stdout else None)

    def test_only_old_holds_without_owner_or_unfinished_ticket_are_stale(self):
        now = datetime.now(timezone.utc)
        old = (now - timedelta(minutes=90, seconds=10)).isoformat().replace('+00:00', 'Z')
        holds = {f'a-{i}': {'at': old, 'waits_on': target, 'reason': target}
                 for i, target in enumerate(['rescope', 'owner', 'a-open', 'a-done', 'rescope',
                                             'a-busy', 'b-open', 'b-done'])}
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

    def test_unreadable_holds_are_unknown(self):
        for holds in ('fail', [], {'a-1': {'at': 'invalid', 'waits_on': 'rescope', 'reason': 'x'}}):
            with self.subTest(holds=holds):
                result, out = self.run_script([], holds=holds)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIsNone(out)

    def test_only_unpublished_current_report_from_stopped_build_is_recovered(self):
        result, out = self.run_script(
            [ticket(f'a-{n}', 'in_progress') for n in range(1, 6)],
            builds=[('a-1', 'done', True), ('a-2', 'idle', True),
                    ('a-3', 'working', True), ('a-4', 'done', False)],
            published=['fix/a-2'])  # a-5 has no loop
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual([r['id'] for r in out['unreported']], ['a-1'])
        self.assertTrue(out['unreported'][0]['report'].endswith('/a-1/report-r2.md'))

    def test_only_hidden_marks_need_attention_without_herdr(self):
        result, out = self.run_script(
            [ticket('a-1', 'in_progress', go=GO), ticket('a-2', 'open', go=GO),
             ticket('a-3', 'open'), ticket('a-4', 'closed', go=GO),
             ticket('a-5', 'open', go=GO, kind='epic')], queued=['a-2'])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(out, {'go_outside_queue': [], 'board': 'work', 'unreported': [], 'stale_holds': []})

    def test_no_available_pickup_is_empty(self):
        pickup = {'a-1': 'held', 'a-2': 'waiting_on_you', 'a-3': 'building'}
        result, out = self.run_script(
            [ticket(key, 'open', go=GO) for key in pickup] +
            [ticket('a-4', 'open', blocked_by=['a-1']), ticket('a-5', 'deferred'),
             ticket('a-6', 'open', kind='epic')], queued=list(pickup), pickup=pickup)
        self.assertEqual(result.returncode, 4, result.stderr)
        self.assertEqual(out, {'go_outside_queue': [], 'board': 'empty', 'unreported': [], 'stale_holds': []})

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


if __name__ == '__main__':
    unittest.main()
