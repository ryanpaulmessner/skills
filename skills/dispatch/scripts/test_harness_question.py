from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from factory_fixture import use_test_models

SCRIPTS = Path(__file__).resolve().parent
GO_STATE = SCRIPTS / 'go-state.py'
LAUNCH = SCRIPTS / 'launch.py'
GO = {'by': 'owner', 'at': '2026-12-18T12:00:00Z'}
QUESTION_ID = 'demo-q-1111222233334444'


def fills_text():
    return (
        '## Goal\nShip ticket B.\n\n'
        '## Read first\n- AGENTS.md\n\n'
        '## TDD seams and other skills\n- tdd\n\n'
        '## Decisions already made\nNone.\n\n'
        '## Scope and boundaries\nAllowed: demo.\n\n'
        '## Browser checks\nNone.\n\n'
        '## Design\nNone: nothing a user sees changes.\n\n'
        '## Done when\n- Tests pass.\n'
    )


class HarnessQuestionIsolationTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.repo = self.root / 'repo'
        self.state = self.root / 'state' / 'dispatch'
        self.state.mkdir(parents=True)
        self.log = self.root / 'calls.jsonl'
        self.log.touch()
        subprocess.run(['git', 'init', '-q', '-b', 'main', str(self.repo)], check=True)
        subprocess.run(
            ['git', '-C', str(self.repo), '-c', 'user.name=Test', '-c', 'user.email=test@example.org',
             'commit', '-qm', 'base', '--allow-empty'],
            check=True,
        )
        self.env = dict(
            os.environ,
            PATH=f'{self.root}:{os.environ["PATH"]}',
            HOME=str(self.root),
            XDG_CONFIG_HOME=str(self.root / 'config'),
            XDG_DATA_HOME=str(self.root / 'data'),
            XDG_STATE_HOME=str(self.root / 'state'),
            HC_TERMINAL_ID='t75',
            CALL_LOG=str(self.log),
            DISPATCH_FACTORY_DIR=str(self.root / 'factory'),
        )
        shutil.copytree(LAUNCH.parents[3] / 'factory', self.root / 'factory')
        use_test_models(self.root / 'factory')
        self._install_fakes()

    def _install_fakes(self):
        docket = self.root / 'docket'
        docket.write_text(f'#!{sys.executable}\n' + '''
import json, os, sys
from pathlib import Path

args = sys.argv[1:]
with open(os.environ['CALL_LOG'], 'a') as log:
    print(json.dumps(['docket', *args]), file=log)

status = os.environ.get('Q_STATUS', 'open')
held_at = os.environ['HELD_AT']
tickets = [
    {'id': 'demo-1', 'title': 'Ticket A', 'status': 'open', 'type': 'task',
     'go': {'by': 'owner', 'at': '2026-12-18T12:00:00Z'}, 'blocked_by': [], 'parent': None,
     'labels': [], 'body': ''},
    {'id': 'demo-2', 'title': 'Ticket B', 'status': 'open', 'type': 'task',
     'go': {'by': 'owner', 'at': '2026-12-18T12:00:00Z'}, 'blocked_by': [], 'parent': None,
     'labels': [], 'body': ''},
]
holds = {
    'demo-1': {
        'reason': 'Waiting on harness choice',
        'waits_on': 'demo-q-1111222233334444',
        'at': held_at,
        'ask_text': 'Harness choice for demo-1',
    }
}
if args == ['ls', '--json']:
    print(json.dumps(tickets))
elif args == ['stalled', '--json']:
    print(json.dumps({'tickets': [], 'skipped': []}))
elif args == ['question', 'ls', '--json']:
    print(json.dumps([{'id': 'demo-q-1111222233334444', 'ticket': 'demo-1', 'status': status}]))
elif args in (['step', 'list', '--json'], ['step', 'list', '--all', '--json']):
    print(json.dumps([]))
elif args == ['hold', '--list', '--json']:
    print(json.dumps(holds))
elif args == ['ready', '--go', '--json']:
    print(json.dumps([
        dict(tickets[0], pickup='waiting_on_you' if status == 'open' else 'held'),
        dict(tickets[1], pickup='unclaimed'),
    ]))
elif args == ['ready', '--json']:
    print(json.dumps(tickets))
elif args == ['capacity', '--json']:
    print(json.dumps({'status': 'available', 'running': 0, 'remaining': 3, 'ids': [], 'next': ['demo-2']}))
elif args == ['branch', '--json']:
    print(json.dumps({'default_branch': 'main', 'work_branch': 'main'}))
elif args[:2] == ['doc', 'path']:
    kind, ticket = args[2:4]
    print(Path.cwd() / 'builds' / ticket / f'{kind}.md')
elif args[0] == 'show' and args[2:] == ['--json']:
    print(json.dumps({'id': args[1], 'labels': [], 'body': '', 'status': 'open', 'visual': 'no'}))
elif args[:2] == ['update', 'demo-2'] and args[2:] == ['--status', 'in_progress']:
    print('ok')
elif args[:3] == ['doc', 'show', 'loop']:
    print('error: unknown command show', file=sys.stderr)
    sys.exit(2)
elif args == ['instruction', 'list', '--json']:
    print('[]')
elif args[0] == 'guard':
    print('error: unknown command guard', file=sys.stderr)
    sys.exit(2)
else:
    print(f'unexpected docket call: {args}', file=sys.stderr)
    sys.exit(2)
''')
        docket.chmod(0o755)

        hc = self.root / 'hc'
        hc.write_text(f'#!{sys.executable}\n' + '''
import json, os, sys

args = sys.argv[1:]
with open(os.environ['CALL_LOG'], 'a') as log:
    print(json.dumps(['hc', *args]), file=log)

if args == ['get', os.environ['HC_TERMINAL_ID'], '--json']:
    print(json.dumps({'labels': {'role': 'coordinator'}}))
elif args[:2] == ['ls', '--label'] and args[-1] == '--json':
    print(json.dumps({'terminals': []}))
elif args == ['ls', '--json']:
    print(json.dumps({'terminals': [{'address': 't99', 'state': 'live', 'status': 'working'}]}))
elif args == ['ls', '--all', '--json']:
    print(json.dumps({'terminals': []}))
elif args[:2] == ['ls', '--all'] and '--label' in args:
    print(json.dumps({'terminals': []}))
elif args[0] == 'run':
    print(json.dumps({'address': 't99'}))
elif args == ['read', '--lines', '0', 't99']:
    print('(openai-codex) gpt-6.2-sol • medium\\n● Bifrost · pinned')
elif args[:2] == ['send', 't99']:
    pass
elif args == ['get', 't99', '--json']:
    print(json.dumps({'state': 'live', 'status': {'state': 'working'}, 'turn': 1}))
else:
    print(f'unexpected hc call: {args}', file=sys.stderr)
    sys.exit(2)
''')
        hc.chmod(0o755)

        pi = self.root / 'pi'
        pi.write_text(f'#!{sys.executable}\n' + '''
import sys
print('provider model context')
print('google-ai-ultra gemini-4-neon 1.0M')
print('openai-codex gpt-6.2-sol 272K')
''')
        pi.chmod(0o755)

    def test_open_harness_question_on_a_allows_b_launch_and_releases_a_when_answered(self):
        now = datetime.now(timezone.utc).isoformat()
        env = dict(self.env, HELD_AT=now, Q_STATUS='open')

        # The factory's builder model is limited; the factory's next listed fallback is available for ticket B.
        builder = re.search(r'(?m)^  model: (\S+)$', (self.root / 'factory/workers/builder/worker.md').read_text())[1]
        (self.state / 'limited.json').write_text(json.dumps({
            builder: {'reason': '429 rate limit', 'until': None},
        }))

        # 1. While demo-1's harness question is open, go-state keeps demo-1 waiting
        #    and leaves demo-2 as actionable work on the board.
        res_open = subprocess.run([sys.executable, str(GO_STATE)], cwd=self.repo, env=env,
                                  capture_output=True, text=True)
        self.assertEqual(res_open.returncode, 0, res_open.stderr)
        state_open = json.loads(res_open.stdout)
        self.assertEqual(state_open['board'], 'work')
        self.assertEqual(state_open['stale_holds'], [])

        # 2. Launching unrelated ticket B (demo-2) is not refused or held, and
        #    uses the next available unlimited model via launch_model().
        fills = self.root / 'fills.md'
        fills.write_text(fills_text())
        res_launch = subprocess.run(
            [sys.executable, str(LAUNCH), 'go', 'demo-2', '--name', 'demo-2-ticket-b',
             '--branch', 'fix/demo-2', '--from', str(fills)],
            cwd=self.repo, env=env, capture_output=True, text=True,
        )
        self.assertEqual(res_launch.returncode, 0, res_launch.stderr)
        calls = [json.loads(line) for line in self.log.read_text().splitlines() if line]
        self.assertIn(['docket', 'update', 'demo-2', '--status', 'in_progress'], calls)
        self.assertFalse(any(c[:2] == ['docket', 'hold'] and '--list' not in c for c in calls))
        loop_text = (self.repo / 'builds' / 'demo-2' / 'loop.md').read_text()
        self.assertIn('- Model: openai-codex/gpt-6.2-sol', loop_text)

        # 3. Once demo-1's question is answered, demo-1's linked hold immediately
        #    becomes stale so it releases back into the queue.
        res_answered = subprocess.run(
            [sys.executable, str(GO_STATE)], cwd=self.repo,
            env=dict(env, Q_STATUS='answered'), capture_output=True, text=True,
        )
        self.assertEqual(res_answered.returncode, 0, res_answered.stderr)
        state_answered = json.loads(res_answered.stdout)
        self.assertEqual(state_answered['needs_attention'], [])
        self.assertEqual(len(state_answered['stale_holds']), 1)
        self.assertEqual(state_answered['stale_holds'][0]['id'], 'demo-1')
        self.assertEqual(state_answered['stale_holds'][0]['reason'], 'Waiting on harness choice')


if __name__ == '__main__':
    unittest.main()
