import errno
import fcntl
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import loop_record

SCRIPT = str(Path(__file__).resolve().with_name('loop_record.py'))
BASE_LOOP = """# Loop: demo-1

- Build name: demo-build
- Tickets: demo-1
- Worktree: /tmp/demo-build
- Branch: feat/demo-1
- Base SHA: abcdef1
- Coordinator: t1
- Model: openai-codex/gpt-6.3-astra
- Brief: /tmp/brief.md
- Report: /tmp/report.md
- Fix rounds: 0
- Design: None: nothing a user sees changes.
- Launch: attempted
- Terminal: t2
"""
BASE_DATA = dict(
    ticket='demo-1',
    tickets=['demo-1'],
    build_name='demo-build',
    worktree='/tmp/demo-build',
    branch='feat/demo-1',
    base_sha='abcdef1',
    coordinator='t1',
    model='openai-codex/gpt-6.3-astra',
    brief='/tmp/brief.md',
    report='/tmp/report.md',
    fix_rounds=0,
    design=['None: nothing a user sees changes.'],
    state='launched',
    terminal='t2',
)


class LoopRecordTest(unittest.TestCase):
    def test_only_word_characters_and_spaces_in_field_names(self):
        for separator in ('-', '.', '/', '\t', '\u00a0', '🚀'):
            with self.subTest(separator=separator):
                text = f'- Base SHA: abc\n- Base{separator}SHA: ignored\n'
                self.assertEqual(loop_record.fields(text), {'Base SHA': 'abc'})

    def test_restart_overlays_docket_and_legacy_fields_until_next_round(self):
        text = ('- Model: first/model\n- Launch: attempted\n- Terminal: t9\n'
                '- Restart: first retry\n- Restart model: second/model\n- Restart terminal: t10\n'
                '- Restart: second retry\n')
        data = dict(ticket='demo-1', tickets=['demo-1'], design=[], state='launched',
                    terminal='t9', model='first/model')
        with patch.object(loop_record, 'query', return_value=data):
            for read in (loop_record.fields, lambda text: loop_record.read('demo-1', text)):
                self.assertNotIn('Terminal', read(text))
                retry = text + '- Restart terminal: t11\n'
                self.assertEqual(read(retry)['Terminal'], 't11')
                self.assertEqual(read(retry)['Model'], 'second/model')
            data.update(terminal='t12', state='round launched')
            later = '- Model: first/model\n' + retry[retry.index('- Restart:'):] + '- Round HEAD: abc\n- Terminal: t12\n'
            for fields in (loop_record.fields(later), loop_record.read('demo-1', later)):
                self.assertEqual(fields['Terminal'], 't12')
                self.assertEqual(fields['Model'], 'second/model')

    def test_fallback_model_overlays_recorded_model(self):
        text = ('- Model: first/model\n- Launch: attempted\n- Terminal: t9\n'
                '- Fallback model: second/model\n')
        data = dict(ticket='demo-1', tickets=['demo-1'], design=[], state='launched',
                    terminal='t9', model='first/model')
        with patch.object(loop_record, 'query', return_value=data):
            for read in (loop_record.fields, lambda t: loop_record.read('demo-1', t)):
                self.assertEqual(read(text)['Model'], 'second/model')
                later = text + '- Restart model: third/model\n'
                self.assertEqual(read(later)['Model'], 'third/model')

    def test_switch_and_fallback_models_and_coordinator_overlay(self):
        text = (
            '- Model: first/model\n- Coordinator: t1\n- Launch: attempted\n- Terminal: t9\n'
            '- Fallback model: second/model\n'
            '- Switch model: third/model\n'
            '- Switch coordinator: t20\n'
        )
        data = dict(ticket='demo-1', tickets=['demo-1'], design=[], state='launched',
                    terminal='t9', model='first/model', coordinator='t1')
        with patch.object(loop_record, 'query', return_value=data):
            for read in (loop_record.fields, lambda t: loop_record.read('demo-1', t)):
                parsed = read(text)
                self.assertEqual(parsed['Model'], 'third/model')
                self.assertEqual(parsed['Coordinator'], 't20')
                after_fallback = text + '- Fallback model: fourth/model\n'
                self.assertEqual(read(after_fallback)['Model'], 'fourth/model')
                after_restart = after_fallback + '- Restart model: fifth/model\n'
                self.assertEqual(read(after_restart)['Model'], 'fifth/model')

    def test_last_nonempty_value_wins(self):
        text = '- Report: old\n- Report: new: path-a\n- Report: \n- Rév_2: ok\n'
        self.assertEqual(loop_record.fields(text), {'Report': 'new: path-a', 'Rév_2': 'ok'})

    def test_terminal_after_restart_wins_over_restart_terminal(self):
        text = (
            '- Model: first/model\n- Launch: attempted\n'
            '- Restart: first retry\n- Restart terminal: t10\n'
            '- Previous terminal: t10\n- Terminal: t11\n'
        )
        data = dict(ticket='demo-1', tickets=['demo-1'], design=[], state='launched',
                    previous_terminal='t10', terminal='t11', model='first/model')
        with patch.object(loop_record, 'query', return_value=data):
            for read in (loop_record.fields, lambda t: loop_record.read('demo-1', t)):
                parsed = read(text)
                self.assertEqual(parsed['Previous terminal'], 't10')
                self.assertEqual(parsed['Terminal'], 't11')

    def test_round_model_supersedes_earlier_restart_model(self):
        text = ('- Model: third/model\n- Restart: first retry\n- Restart model: second/model\n'
                '- Restart terminal: t10\n- Round HEAD: abc\n- Round model: third/model\n- Terminal: t11\n')
        data = dict(ticket='demo-1', tickets=['demo-1'], design=[], state='round launched',
                    terminal='t11', model='third/model')
        with patch.object(loop_record, 'query', return_value=data):
            self.assertEqual(loop_record.fields(text)['Model'], 'third/model')
            self.assertEqual(loop_record.read('demo-1', text)['Model'], 'third/model')


FULL_FLOW = [('start', 'select'), ('select', 'prepare'), ('prepare', 'build'), ('build', 'review'),
             ('review', 'publish'), ('publish', 'merge-approval'), ('merge-approval', 'integrate'),
             ('integrate', 'close-out')]
OFF_SKIP = [('start', 'select'), ('select', 'build'), ('build', 'review'), ('review', 'publish'),
            ('publish', 'merge-approval'), ('merge-approval', 'integrate'), ('integrate', 'close-out')]


def _steps(pairs, off=()):
    return [(frm, to, 'off-graph' if (frm, to) in off else 'allowed') for frm, to in pairs]


def _stage_line(minute, index, frm, to, graph='allowed'):
    entry = dict(at=f'2026-12-18T10:{minute:02d}:{index:02d}Z', kind='stage', to=to, graph=graph,
                 reason='r', evidence='e', foreman='t88')
    entry['from'] = frm
    return loop_record.STAGE_LOG_PREFIX + json.dumps(entry) + '\n'


def _write_build(root, name, minute, steps, extra=''):
    lines = [f'# Loop: {name}\n', f'\n- Tickets: {name}\n']
    lines += [_stage_line(minute, i, *step) for i, step in enumerate(steps)]
    path = Path(root) / 'builds' / name / 'loop.md'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(''.join(lines) + extra)
    return path


class StageGraphTest(unittest.TestCase):
    def test_transitions_come_from_factory_file(self):
        graph = loop_record.stage_graph()
        allowed = [('start', 'select'), ('select', 'prepare'), ('prepare', 'design'), ('review', 'correct'),
                   ('correct', 'review'), ('try-it', 'publish'), ('close-out', 'end'), ('design', 'design')]
        for frm, to in allowed:
            with self.subTest(frm=frm, to=to):
                self.assertEqual(loop_record.classify(graph, frm, to), 'allowed')
        for frm, to in [('select', 'build'), ('correct', 'publish'), ('close-out', 'select')]:
            with self.subTest(frm=frm, to=to):
                self.assertEqual(loop_record.classify(graph, frm, to), 'off-graph')

    def test_abandon_reaches_end_from_any_stage(self):
        graph = loop_record.stage_graph()
        for frm in ('select', 'review', 'integrate'):
            self.assertEqual(loop_record.classify(graph, frm, 'end'), 'allowed')
        self.assertEqual(loop_record.classify(graph, 'start', 'end'), 'off-graph')

    def test_events_come_from_factory_file(self):
        self.assertEqual(loop_record.stage_graph().events,
                         ('fallback', 'recovery', 'hold', 'needs-coordinator', 'hold-recovery'))

    def test_refuses_an_invalid_factory(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        copy = Path(temp.name) / 'factory'
        shutil.copytree(loop_record.FACTORY_DIR, copy)
        (copy / 'factory.yaml').write_text((copy / 'factory.yaml').read_text() + 'bogus: 1\n')
        with self.assertRaises(ValueError):
            loop_record.stage_graph(copy)


class StageLogTallyTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def tally(self):
        return loop_record.tally(sorted((self.root / 'builds').glob('*/loop.md')))

    def test_counts_whole_flow_off_graph_steps_and_last_five(self):
        _write_build(self.root, 'b1', 1, _steps(FULL_FLOW))
        _write_build(self.root, 'b2', 2, _steps(OFF_SKIP, off={('select', 'build')}))
        _write_build(self.root, 'b3', 3, _steps(FULL_FLOW[:4]))
        _write_build(self.root, 'b4', 4, _steps(FULL_FLOW))
        _write_build(self.root, 'b5', 5, _steps(FULL_FLOW), extra=(
            loop_record.STAGE_LOG_PREFIX + json.dumps(dict(at='2026-12-18T10:05:20Z', kind='event', event='hold',
                                                           stage='close-out', reason='r', evidence='e',
                                                           foreman='t88')) + '\n'))
        _write_build(self.root, 'b6', 6, [
            ('start', 'select', 'allowed'), ('select', 'build', 'off-graph'), ('build', 'publish', 'off-graph'),
            ('publish', 'merge-approval', 'allowed'), ('merge-approval', 'integrate', 'allowed'),
            ('integrate', 'close-out', 'allowed')])
        _write_build(self.root, 'b7', 7, _steps(FULL_FLOW))
        _write_build(self.root, 'b8', 8, _steps(FULL_FLOW))
        _write_build(self.root, 'b9', 9, _steps(FULL_FLOW))
        (self.root / 'builds' / 'no-stages').mkdir()
        (self.root / 'builds' / 'no-stages' / 'loop.md').write_text('# Loop: no-stages\n')
        self.assertEqual(self.tally(), {
            'builds': 9, 'whole_flow': 8, 'off_graph_steps': 3, 'off_graph_builds': 2,
            'last5': {'builds': 5, 'clean': False},
        })

    def test_tally_and_stage_readers_ignore_checks(self):
        steps = _steps(FULL_FLOW)
        check = dict(at='2026-12-18T10:01:20Z', kind='check', check='gate', head='a' * 40,
                     result='pass', stage='close-out', evidence='gates.json', foreman='t88')
        legacy = _write_build(self.root, 'legacy', 0, steps)
        modern = _write_build(self.root, 'modern', 1, steps,
                              extra=loop_record.STAGE_LOG_PREFIX + json.dumps(check) + '\n')
        self.assertEqual(loop_record.tally([legacy]), loop_record.tally([modern]))
        old = loop_record.parse_stage_log(legacy.read_text())
        new = loop_record.parse_stage_log(modern.read_text())
        self.assertEqual(new[-1], check)
        self.assertEqual(loop_record.current_stage(old), loop_record.current_stage(new))

    def test_legacy_publish_row_without_a_pin_parses_and_tallies(self):
        loop = _write_build(self.root, 'legacy', 0, _steps(FULL_FLOW))
        text = loop.read_text()
        rows = loop_record.parse_stage_log(text)
        self.assertEqual((rows[5]['from'], rows[5]['to']), ('publish', 'merge-approval'))
        self.assertNotIn('pull_pin', rows[5])
        self.assertEqual(loop_record.tally([loop]), {
            'builds': 1, 'whole_flow': 1, 'off_graph_steps': 0, 'off_graph_builds': 0,
            'last5': {'builds': 1, 'clean': False},
        })

    def test_last_five_clean_ignores_older_off_graph_builds(self):
        _write_build(self.root, 'a0', 0, _steps(OFF_SKIP, off={('select', 'build')}))
        for minute in range(1, 6):
            _write_build(self.root, f'a{minute}', minute, _steps(FULL_FLOW))
        self.assertEqual(self.tally(), {
            'builds': 6, 'whole_flow': 6, 'off_graph_steps': 1, 'off_graph_builds': 1,
            'last5': {'builds': 5, 'clean': True},
        })

    def test_partial_builds_are_not_whole_flow(self):
        _write_build(self.root, 'p1', 1, _steps(FULL_FLOW[:4]))
        self.assertEqual(self.tally(), {
            'builds': 1, 'whole_flow': 0, 'off_graph_steps': 0, 'off_graph_builds': 0,
            'last5': {'builds': 1, 'clean': False},
        })


class LoopRecordCliTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.repo = self.root / 'repo'
        self.docs = self.repo / 'builds' / 'demo-1'
        self.loop = self.docs / 'loop.md'
        self.log = self.root / 'calls'
        self.log.touch()
        self.env = dict(
            os.environ,
            PATH=f'{self.root}:{os.environ["PATH"]}',
            LOG=str(self.log),
            STAGE_FILE=str(self.root / 'docket-stage'),
        )
        self.stage_file = self.root / 'docket-stage'
        subprocess.run(['git', 'init', '-q', '-b', 'main', str(self.repo)], check=True)
        subprocess.run(
            ['git', '-C', str(self.repo), '-c', 'user.name=Test', '-c', 'user.email=test@example.org',
             'commit', '-qm', 'base', '--allow-empty'],
            check=True,
        )
        self.docs.mkdir(parents=True)
        self.loop.write_text(BASE_LOOP)
        for name in ('docket', 'pi', 'hc', 'agy'):
            stub = self.root / name
            stub.write_text(f'#!{sys.executable}\n' + '''
import json, os, sys
from pathlib import Path
name = Path(sys.argv[0]).name
args = sys.argv[1:]
with open(os.environ['LOG'], 'a') as log:
    print(json.dumps([name, *args]), file=log)
if name == 'docket' and args[:2] == ['doc', 'path']:
    kind, ticket = args[2:4]
    print(Path.cwd() / 'builds' / ticket / f'{kind}.md')
elif name == 'docket' and args == ['doc', 'show', 'loop', 'demo-1', '--json']:
    text = (Path.cwd() / 'builds' / 'demo-1' / 'loop.md').read_text()
    for field in ('Model', 'Coordinator', 'Terminal', 'Previous terminal'):
        if sum(1 for line in text.splitlines() if line.startswith(f'- {field}: ')) > 1:
            print(f'error: duplicate or empty {field}', file=sys.stderr)
            sys.exit(2)
    data = json.loads(os.environ['LOOP_JSON'])
    for line in text.splitlines():
        if line.startswith('- Terminal: '):
            data['terminal'] = line.split(': ', 1)[1]
        elif line.startswith('- Previous terminal: '):
            data['previous_terminal'] = line.split(': ', 1)[1]
    print(json.dumps(data))
elif name == 'pi' and args[:1] == ['--list-models']:
    print(os.getenv(
        'PI_MODELS',
        'provider model context max-out thinking images\\n'
        'openai-codex gpt-6.3-astra 272K 128K yes yes\\n'
        'openai-codex gpt-6.1-sol 500K 128K yes yes\\n'
        'anthropic claude-opus-5-5 1.0M 128K yes yes\\n',
    ))
elif name == 'agy' and args == ['models']:
    print(os.getenv(
        'AGY_MODELS',
        'gemini-4-neon-medium          Gemini 4 Neon (Medium)\\n'
        'gemini-4-neon-low             Gemini 4 Neon (Low)\\n',
    ))
elif name == 'hc' and args[:1] == ['get'] and args[-1:] == ['--json']:
    addr = args[1]
    terminals = json.loads(os.getenv(
        'HC_TERMINALS',
        json.dumps({
            't88': {'address': 't88', 'state': 'live'},
            't99': {'address': 't99', 'state': 'live'},
            'dead': {'address': 'dead', 'state': 'finished'},
            'alias': {'address': 't88', 'state': 'live'},
        }),
    ))
    if addr not in terminals:
        print(f'not found: {addr}', file=sys.stderr)
        sys.exit(1)
    print(json.dumps(terminals[addr]))
elif name == 'docket' and args[:1] == ['stage']:
    if os.getenv('DOCKET_STAGE_FAIL'):
        print('docket stage refused', file=sys.stderr)
        sys.exit(2)
    Path(os.environ['STAGE_FILE']).write_text(args[2])
    print('{}')
elif name == 'docket' and args[:1] == ['show'] and args[-1:] == ['--json']:
    stage_path = Path(os.environ['STAGE_FILE'])
    data = {'id': args[1]}
    if stage_path.exists():
        data['stage'] = stage_path.read_text()
    print(json.dumps(data))
else:
    print(f'unexpected call: {name} {args}', file=sys.stderr)
    sys.exit(3)
''')
            stub.chmod(0o755)
        self.env['LOOP_JSON'] = json.dumps(BASE_DATA)

    def cli(self, *args, code=0, cwd=None, env=None):
        run_env = self.env if env is None else {**self.env, **env}
        result = subprocess.run(
            [sys.executable, SCRIPT, *args],
            env=run_env,
            cwd=cwd or self.repo,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stdout.strip() if not code else result.stderr

    def read_with_stub(self):
        with patch.object(loop_record, 'query', return_value=dict(BASE_DATA)):
            return loop_record.read('demo-1', self.loop.read_text())

    def test_model_switch_twice_keeps_one_model_line_and_reads_latest(self):
        self.cli('update', 'demo-1', '--model', 'anthropic/claude-opus-5-5')
        self.cli('update', 'demo-1', '--model', 'openai-codex/gpt-6.1-sol')
        text = self.loop.read_text()
        self.assertTrue(text.startswith(BASE_LOOP))
        self.assertEqual(sum(1 for line in text.splitlines() if line.startswith('- Model: ')), 1)
        self.assertEqual(
            text[len(BASE_LOOP):],
            '- Switch model: anthropic/claude-opus-5-5\n- Switch model: openai-codex/gpt-6.1-sol\n',
        )
        self.assertEqual(self.read_with_stub()['Model'], 'openai-codex/gpt-6.1-sol')

    def test_coordinator_change_keeps_one_coordinator_line_and_reads_latest(self):
        self.cli('update', 'demo-1', '--coordinator', 't88')
        self.cli('update', 'demo-1', '--coordinator', 't99')
        text = self.loop.read_text()
        self.assertTrue(text.startswith(BASE_LOOP))
        self.assertEqual(sum(1 for line in text.splitlines() if line.startswith('- Coordinator: ')), 1)
        self.assertEqual(
            text[len(BASE_LOOP):],
            '- Switch coordinator: t88\n- Switch coordinator: t99\n',
        )
        self.assertEqual(self.read_with_stub()['Coordinator'], 't99')

    def test_update_shortens_only_path_fields_in_a_legacy_record(self):
        home = self.repo.parent
        self.loop.write_text(BASE_LOOP.replace('/tmp/demo-build', f'{home}/demo-build')
                             .replace('/tmp/report.md', f'{home}/report.md')
                             .replace('/tmp/brief.md', f'{home}-elsewhere/brief.md'))
        self.cli('update', 'demo-1', '--recovery', f'left {home}/demo-build as-is',
                 env={'HOME': str(home)})
        self.assertIn('- Worktree: ~/demo-build\n', self.loop.read_text())
        self.assertIn('- Report: ~/report.md\n', self.loop.read_text())
        self.assertIn(f'- Brief: {home}-elsewhere/brief.md\n', self.loop.read_text())
        self.assertIn(f'- Recovery: left {home}/demo-build as-is\n', self.loop.read_text())
        self.cli('update', 'demo-1', '--recovery', 'reopened', env={'HOME': str(home)})
        self.assertIn('- Worktree: ~/demo-build\n', self.loop.read_text())

    def test_recovery_and_combined_update_preserves_existing_lines(self):
        self.loop.write_text(BASE_LOOP.rstrip('\n'))
        self.cli(
            'update', 'demo-1',
            '--model', 'anthropic/claude-opus-5-5',
            '--coordinator', 't88',
            '--recovery', 're-attached after restart',
        )
        text = self.loop.read_text()
        self.assertTrue(text.startswith(BASE_LOOP))
        self.assertEqual(
            text[len(BASE_LOOP):],
            '- Switch model: anthropic/claude-opus-5-5\n'
            '- Switch coordinator: t88\n'
            '- Recovery: re-attached after restart\n',
        )
        parsed = self.read_with_stub()
        self.assertEqual(parsed['Model'], 'anthropic/claude-opus-5-5')
        self.assertEqual(parsed['Coordinator'], 't88')

    def test_harness_and_agy_model_switch(self):
        self.cli('update', 'demo-1', '--model', 'agy:gemini-4-neon-medium')
        text = self.loop.read_text()
        self.assertIn('- Switch harness: agy\n- Switch model: gemini-4-neon-medium\n', text)
        parsed = self.read_with_stub()
        self.assertEqual(parsed['Harness'], 'agy')
        self.assertEqual(parsed['Model'], 'gemini-4-neon-medium')

        self.cli('update', 'demo-1', '--model', 'anthropic/claude-opus-5-5')
        text = self.loop.read_text()
        self.assertIn('- Switch harness: pi\n- Switch model: anthropic/claude-opus-5-5\n', text)
        parsed = self.read_with_stub()
        self.assertEqual(parsed['Harness'], 'pi')
        self.assertEqual(parsed['Model'], 'anthropic/claude-opus-5-5')

        err = self.cli('update', 'demo-1', '--model', 'agy:missing-model', code=2)
        self.assertIn('does not list', err)

    def test_combined_with_fallback_model_line(self):
        self.loop.write_text(BASE_LOOP + '- Fallback model: anthropic/claude-opus-5-5\n')
        self.assertEqual(self.read_with_stub()['Model'], 'anthropic/claude-opus-5-5')
        self.cli('update', 'demo-1', '--model', 'openai-codex/gpt-6.1-sol')
        self.assertEqual(self.read_with_stub()['Model'], 'openai-codex/gpt-6.1-sol')

    def test_validation_rejects_bad_inputs_without_editing(self):
        cases = [
            (['update', 'demo-1'], 'specify at least one'),
            (['update', 'demo-1', '--model', 'gpt-6.3-astra'], 'provider/model'),
            (['update', 'demo-1', '--model', 'provider/model'], 'does not list'),
            (['update', 'demo-1', '--model', 'openai-codex/missing-model'], 'does not list'),
            (['update', 'demo-1', '--coordinator', 'dead'], 'live'),
            (['update', 'demo-1', '--coordinator', 'missing'], 'live'),
            (['update', 'demo-1', '--coordinator', 'alias'], 'address'),
            (['update', 'demo-1', '--coordinator=-bad'], 'address'),
            (['update', 'demo-1', '--recovery', '   '], 'non-empty'),
            (['update', 'demo-1', '--recovery', 'line1\nline2'], 'single-line'),
        ]
        for args, expected in cases:
            with self.subTest(args=args):
                err = self.cli(*args, code=2)
                self.assertIn(expected, err)
                self.assertEqual(self.loop.read_text(), BASE_LOOP)

    def test_respects_loop_record_lock(self):
        with self.loop.open('r+') as locked:
            fcntl.flock(locked, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.cli('update', 'demo-1', '--recovery', 'should wait or fail', code=2)
        self.assertEqual(self.loop.read_text(), BASE_LOOP)

    def test_refuses_worktree_outside_main_checkout(self):
        worktree = self.root / 'wt'
        subprocess.run(
            ['git', '-C', str(self.repo), 'worktree', 'add', '-q', '-b', 'side', str(worktree)],
            check=True,
        )
        err = self.cli('update', 'demo-1', '--recovery', 'note', code=2, cwd=worktree)
        self.assertIn('main checkout', err)
        self.assertEqual(self.loop.read_text(), BASE_LOOP)

    def test_isolated_mode_help_through_symlink(self):
        link = self.root / 'linked-scripts'
        link.symlink_to(Path(SCRIPT).parent, target_is_directory=True)
        result = subprocess.run(
            [sys.executable, '-I', str(link / 'loop_record.py'), '--help'],
            cwd=self.root,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('ModuleNotFoundError', result.stderr)

    @unittest.skipUnless(shutil.which('docket'), 'real docket binary required')
    def test_real_docket_doc_show_accepts_updated_loop(self):
        (self.repo / 'docket.toml').write_text('prefix = "demo"\n')
        (self.repo / 'tickets').mkdir()
        real_docket = shutil.which('docket')
        (self.root / 'docket').unlink()
        (self.root / 'docket').symlink_to(real_docket)
        self.loop.write_text(BASE_LOOP + '- Fallback model: anthropic/claude-opus-5-5\n')
        self.cli('update', 'demo-1', '--model', 'openai-codex/gpt-6.1-sol', '--coordinator', 't88')
        self.cli('update', 'demo-1', '--model', 'anthropic/claude-opus-5-5', '--recovery', 'switched back')
        proc = subprocess.run(
            [real_docket, 'doc', 'show', 'loop', 'demo-1', '--json'],
            cwd=self.repo,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        old_cwd = Path.cwd()
        os.chdir(self.repo)
        try:
            parsed = loop_record.read('demo-1', self.loop.read_text())
        finally:
            os.chdir(old_cwd)
        self.assertEqual(parsed['Model'], 'anthropic/claude-opus-5-5')
        self.assertEqual(parsed['Coordinator'], 't88')

    @unittest.skipUnless(shutil.which('docket'), 'real docket binary required')
    def test_docket_can_read_a_stage_entry_with_a_gate(self):
        (self.repo / 'docket.toml').write_text('prefix = "demo"\n')
        (self.repo / 'tickets').mkdir()
        entry = {'at': '2026-12-18T10:00:00Z', 'kind': 'stage', 'from': 'design', 'to': 'build',
                 'graph': 'allowed', 'gate': 'design-question'}
        self.loop.write_text(BASE_LOOP + '- Stage log: ' + json.dumps(entry) + '\n')
        result = subprocess.run(
            [shutil.which('docket'), 'doc', 'show', 'loop', 'demo-1', '--json'],
            cwd=self.repo, capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        logged, = json.loads(result.stdout)['stage_log']
        self.assertEqual(logged['to'], 'build')
        self.assertEqual(json.loads(logged['raw'])['gate'], 'design-question')

    def test_terminal_update_records_previous_and_current_terminal(self):
        terminals = {
            't88': {'address': 't88', 'state': 'live', 'cwd': '/tmp/demo-build',
                    'labels': {'ticket': 'demo-1'}},
            't99': {'address': 't99', 'state': 'live', 'cwd': '/tmp/demo-build',
                    'labels': {'ticket': 'demo-1'}},
        }
        env = {'HC_TERMINALS': json.dumps(terminals)}
        self.cli('update', 'demo-1', '--terminal', 't88', env=env)
        text = self.loop.read_text()
        self.assertEqual(sum(1 for line in text.splitlines() if line.startswith('- Terminal: ')), 1)
        self.assertEqual(sum(1 for line in text.splitlines() if line.startswith('- Previous terminal: ')), 1)
        self.assertIn('- Previous terminal: t2\n- Terminal: t88\n', text)
        self.assertEqual(loop_record.fields(text)['Terminal'], 't88')
        self.assertEqual(loop_record.fields(text)['Previous terminal'], 't2')

        self.cli('update', 'demo-1', '--terminal', 't99', env=env)
        text = self.loop.read_text()
        self.assertEqual(sum(1 for line in text.splitlines() if line.startswith('- Terminal: ')), 1)
        self.assertEqual(sum(1 for line in text.splitlines() if line.startswith('- Previous terminal: ')), 1)
        self.assertIn('- Previous terminal: t88\n- Terminal: t99\n', text)
        self.assertEqual(loop_record.fields(text)['Terminal'], 't99')
        self.assertEqual(loop_record.fields(text)['Previous terminal'], 't88')

    def stage_cmd(self, to='prepare', ticket='demo-1', foreman='t88', code=0, env=None,
                  reason='why', evidence='proof'):
        return self.cli('stage', ticket, '--to', to, '--reason', reason, '--evidence', evidence,
                        '--foreman', foreman, code=code, env=env)

    def hold_cmd(self, state='select', code=0):
        return self.cli('event', 'demo-1', 'hold', '--cause', 'owner', '--state', state,
                        '--fact', 'waiting for an answer', '--foreman', 't88', code=code)

    def logged(self):
        return loop_record.parse_stage_log(self.loop.read_text())

    def docket_stage(self):
        return self.stage_file.read_text() if self.stage_file.exists() else None

    def test_allowed_stage_change_appends_entry_and_sets_docket_stage(self):
        self.stage_cmd('select', reason='ticket claimed', evidence='docket show demo-1')
        self.stage_cmd('prepare', reason='brief written', evidence='builds/demo-1/brief.md')
        text = self.loop.read_text()
        self.assertTrue(text.startswith(BASE_LOOP))
        entries = self.logged()
        self.assertEqual([(e['from'], e['to'], e['graph']) for e in entries],
                         [('start', 'select', 'allowed'), ('select', 'prepare', 'allowed')])
        self.assertEqual(entries[1]['reason'], 'brief written')
        self.assertEqual(entries[1]['evidence'], 'builds/demo-1/brief.md')
        self.assertEqual(entries[1]['foreman'], 't88')
        self.assertRegex(entries[1]['at'], r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$')
        self.assertEqual(self.docket_stage(), 'prepare')

    def test_head_is_recorded_on_build_to_review_and_review_to_publish_only(self):
        sha = 'a1b2c3d4e5f6a7b8c9d0a1b2c3d4e5f6a7b8c9d0'
        for to in ('select', 'prepare', 'build'):
            self.stage_cmd(to)
        self.cli('stage', 'demo-1', '--to', 'review', '--reason', 'r', '--evidence', 'e',
                 '--foreman', 't88', '--head', sha)
        self.cli('stage', 'demo-1', '--to', 'publish', '--reason', 'r', '--evidence', 'e',
                 '--foreman', 't88', '--head', sha)
        self.cli('stage', 'demo-1', '--to', 'merge-approval', '--reason', 'r', '--evidence', 'e',
                 '--foreman', 't88', '--head', sha)  # not a head move: the head is not recorded
        entries = self.logged()
        self.assertEqual([e.get('head') for e in entries], [None, None, None, sha, sha, None])

    def test_pull_pin_recovery_refuses_evidence_for_a_different_head(self):
        for to in ('select', 'prepare', 'build', 'review', 'publish'):
            self.stage_cmd(to)
        before = self.loop.read_bytes()
        pull = 'https://github.com/test/demo/pull/1'
        pin = dict(pull=pull, head='a' * 40, target='main', base='b' * 40)
        result = self.cli('stage', 'demo-1', '--to', 'merge-approval', '--reason', 'r',
                          '--evidence', f"{pull} at {'c' * 40}", '--foreman', 't88',
                          '--pull-pin', json.dumps(pin), code=2)
        self.assertIn('pull pin pull and head must match the evidence', result)
        self.assertEqual(self.loop.read_bytes(), before)
        self.assertEqual(self.docket_stage(), 'publish')

    def test_stage_recovery_can_append_the_verdict_with_a_half_written_move(self):
        for to in ('select', 'prepare', 'build', 'review'):
            self.stage_cmd(to)
        self.stage_file.write_text('try-it')  # Docket moved before the log was written.
        sha = 'a' * 40
        self.cli('stage', 'demo-1', '--to', 'try-it', '--reason', 'r', '--evidence', 'e',
                 '--foreman', 't88', '--head', sha, '--review-result', 'pass', '--review-evidence', 'review.md')
        check, move = self.logged()[-2:]
        self.assertEqual((check['kind'], check['head'], check['result'], check['stage']),
                         ('check', sha, 'pass', 'review'))
        self.assertEqual(move['to'], 'try-it')
        self.assertNotIn('head', move)
        self.assertEqual(self.docket_stage(), 'try-it')

    def test_head_must_be_a_full_sha(self):
        for to in ('select', 'prepare', 'build'):
            self.stage_cmd(to)
        out = self.cli('stage', 'demo-1', '--to', 'review', '--reason', 'r', '--evidence', 'e',
                       '--foreman', 't88', '--head', 'abc123', code=2)
        self.assertIn('40-character', out)
        self.assertEqual(self.logged()[-1]['to'], 'build')

    def test_entries_without_head_still_parse(self):
        self.stage_cmd('select')
        self.stage_cmd('prepare')
        self.assertTrue(all('head' not in e for e in self.logged()))
        self.assertEqual(loop_record.current_stage(self.logged()), 'prepare')
        self.assertEqual(loop_record.parse_runner_log(self.loop.read_text()), [])

    def test_off_graph_change_is_still_recorded_with_reason(self):
        self.stage_cmd('select')
        self.stage_cmd('build', reason='prepare skipped by hand')
        entry = self.logged()[-1]
        self.assertEqual((entry['from'], entry['to'], entry['graph']), ('select', 'build', 'off-graph'))
        self.assertEqual(entry['reason'], 'prepare skipped by hand')
        self.assertEqual(self.docket_stage(), 'build')

    def test_fallback_and_needs_coordinator_events_leave_stage_unchanged(self):
        self.stage_cmd('select')
        for name in ('fallback', 'needs-coordinator'):
            with self.subTest(event=name):
                self.cli('event', 'demo-1', name, '--reason', 'quota out', '--evidence', 'hc get t88',
                         '--foreman', 't88')
                entry = self.logged()[-1]
                self.assertEqual((entry['kind'], entry['event'], entry['stage']), ('event', name, 'select'))
                self.assertEqual((entry['reason'], entry['evidence']), ('quota out', 'hc get t88'))
                self.assertEqual(self.docket_stage(), 'select')
        self.assertEqual([e['kind'] for e in self.logged()], ['stage', 'event', 'event'])
        self.assertEqual(loop_record.current_stage(self.logged()), 'select')

    def test_legacy_needs_coordinator_records_the_same_event(self):
        flags = ('--reason', 'no report', '--evidence', 'hc get t88', '--foreman', 't88')
        self.cli('event', 'demo-1', 'needs-coordinator', *flags)
        self.cli('event', 'demo-1', '--event', 'needs-coordinator', *flags)
        positional, legacy = self.logged()
        self.assertEqual({k: v for k, v in positional.items() if k != 'at'},
                         {k: v for k, v in legacy.items() if k != 'at'})

    def test_event_refuses_legacy_recovery_without_appending(self):
        self.stage_cmd('select')
        before = self.loop.read_text()
        error = self.cli('event', 'demo-1', '--event', 'recovery', '--reason', 'credits added',
                         '--evidence', 'limit reset', '--foreman', 't88', code=2)
        self.assertIn('event demo-1 recovery', error)
        self.assertEqual(self.loop.read_text(), before)

    def test_event_refuses_legacy_hold_without_appending(self):
        self.stage_cmd('select')
        before = self.loop.read_text()
        error = self.cli('event', 'demo-1', '--event', 'hold', '--reason', 'quota out',
                         '--evidence', 'hc get t88', '--foreman', 't88', code=2)
        self.assertIn('event demo-1 hold', error)
        self.assertEqual(self.loop.read_text(), before)

    def test_structured_hold_round_trips_beside_legacy_events(self):
        self.stage_cmd('select')
        old = [
            dict(at='2026-12-23T16:55:34Z', kind='event', event='hold', stage='select',
                 foreman='t88', reason='quota out', evidence='provider limit'),
            dict(at='2026-12-23T17:13:11Z', kind='event', event='recovery', stage='select',
                 foreman='t88', reason='credits added', evidence='limit reset'),
        ]
        with self.loop.open('a') as log:
            for entry in old:
                log.write('- Stage log: ' + json.dumps(entry) + '\n')
        self.cli('event', 'demo-1', 'hold', '--cause', 'missing-rule', '--state', 'dispatch',
                 '--fact', 'gate result from worker', '--recovery', 't99', env={'HC_TERMINAL_ID': 't88'})
        self.assertEqual(self.logged()[1:3], old)
        self.assertEqual(loop_record.read_holds(self.loop.read_text())[2], old[0])
        self.assertEqual(len(self.logged()), 4)
        entry = self.logged()[-1]
        self.assertEqual({key: entry[key] for key in ('event', 'stage', 'cause', 'state', 'fact', 'recovery')},
                         dict(event='hold', stage='select', cause='missing-rule', state='dispatch',
                              fact='gate result from worker', recovery='t99'))
        self.assertEqual(self.docket_stage(), 'select')

    def test_hold_recovery_links_an_address_without_rewriting_the_hold(self):
        self.stage_cmd('select')
        for fact in ('first fault', 'second fault'):
            self.cli('event', 'demo-1', 'hold', '--cause', 'missing-rule', '--state', 'dispatch',
                     '--fact', fact, '--foreman', 't88')
        before = self.loop.read_bytes()

        self.cli('event', 'demo-1', 'hold-recovery', '--hold-index', '2', '--recovery', 't99',
                 '--foreman', 't88')

        self.assertTrue(self.loop.read_bytes().startswith(before))
        receipt = self.logged()[-1]
        self.assertEqual((receipt['event'], receipt['hold_index'], receipt['recovery']),
                         ('hold-recovery', 2, 't99'))
        holds = loop_record.read_holds(self.loop.read_text())
        self.assertEqual([(index, hold['fact'], hold.get('recovery')) for index, hold in holds.items()],
                         [(2, 'first fault', 't99'), (3, 'second fault', None)])
        self.assertEqual(self.docket_stage(), 'select')

    @unittest.skipUnless(shutil.which('docket'), 'real docket binary required')
    def test_docket_reads_the_hold_recovery_receipt(self):
        (self.repo / 'docket.toml').write_text('prefix = "demo"\n')
        (self.repo / 'tickets').mkdir()
        self.stage_cmd('select')
        self.hold_cmd()
        self.cli('event', 'demo-1', 'hold-recovery', '--hold-index', '2', '--recovery', 't99',
                 '--foreman', 't88')

        result = subprocess.run([shutil.which('docket'), 'doc', 'show', 'loop', 'demo-1', '--json'],
                                cwd=self.repo, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        raw = json.loads(result.stdout)['stage_log'][-1]['raw']
        self.assertEqual((json.loads(raw)['hold_index'], json.loads(raw)['recovery']), (2, 't99'))

    def test_hold_recovery_retry_reuses_the_receipt_and_refuses_a_different_address(self):
        self.stage_cmd('select')
        self.hold_cmd()
        args = ('event', 'demo-1', 'hold-recovery', '--foreman', 't88', '--hold-index', '2')
        self.cli(*args, '--recovery', 't99')
        before = self.loop.read_bytes()

        self.cli(*args, '--recovery', 't99')
        out = self.cli(*args, '--recovery', 't100', code=2)

        self.assertIn('already names t99', out)
        self.assertEqual(self.loop.read_bytes(), before)

    def test_hold_recovery_refuses_an_index_that_does_not_name_a_hold(self):
        self.stage_cmd('select')
        before = self.loop.read_bytes()
        for index in ('1', '2'):
            with self.subTest(index=index):
                out = self.cli('event', 'demo-1', 'hold-recovery', '--hold-index', index,
                               '--recovery', 't99', '--foreman', 't88', code=2)
                self.assertIn(f'no earlier hold at stage-log index {index}', out)
                self.assertEqual(self.loop.read_bytes(), before)

    def test_hold_refuses_unknown_cause_without_appending(self):
        self.stage_cmd('select')
        before = self.loop.read_bytes()
        error = self.cli('event', 'demo-1', 'hold', '--cause', 'coffee-break', '--state', 'dispatch',
                         '--fact', 'gate result from worker', '--foreman', 't88', code=2)
        self.assertIn('unknown hold cause', error)
        self.assertEqual(self.loop.read_bytes(), before)

    def test_typed_hold_and_resume_record_the_interrupted_state(self):
        for to in ('select', 'prepare', 'build'):
            self.stage_cmd(to)
        self.cli('event', 'demo-1', 'hold', '--cause', 'usage-limit', '--state', 'build',
                 '--fact', 'provider usage limit', '--foreman', 't88')
        self.cli('event', 'demo-1', 'recovery', '--outcome', 'resume', '--resume-at', 'build',
                 '--reason', 'credits added', '--evidence', 'limit reset', '--foreman', 't88')
        hold, recovery = self.logged()[-2:]
        self.assertEqual((hold['event'], hold['cause'], hold['state'], hold['fact']),
                         ('hold', 'usage-limit', 'build', 'provider usage limit'))
        self.assertEqual((recovery['event'], recovery['outcome'], recovery['resume_at']),
                         ('recovery', 'resume', 'build'))
        self.assertEqual((hold['stage'], recovery['stage'], self.docket_stage()), ('build', 'build', 'build'))
        self.assertEqual(loop_record.current_stage(self.logged()), 'build')

    def test_recovery_records_outcome_and_resume_state(self):
        self.stage_cmd('select')
        flags = ('--reason', 'worker result', '--evidence', 'report.md', '--foreman', 't88')
        for outcome in ('resume', 'owner', 'abandon'):
            with self.subTest(outcome=outcome):
                resume = ('--resume-at', 'dispatch') if outcome == 'resume' else ()
                self.cli('event', 'demo-1', 'recovery', '--outcome', outcome, *resume, *flags)
                entry = self.logged()[-1]
                self.assertEqual((entry['event'], entry['outcome'], entry['reason'], entry['evidence']),
                                 ('recovery', outcome, 'worker result', 'report.md'))
                self.assertEqual(entry.get('resume_at'), 'dispatch' if resume else None)
        self.assertEqual(len(self.logged()), 4)
        self.assertEqual(self.docket_stage(), 'select')

    def test_recovery_refuses_invalid_outcome_or_missing_resume_state(self):
        for outcome, message in [('retry', 'unknown recovery outcome'), ('resume', 'requires resume_at')]:
            with self.subTest(outcome=outcome):
                error = self.cli('event', 'demo-1', 'recovery', '--outcome', outcome, '--reason', 'r',
                                 '--evidence', 'e', '--foreman', 't88', code=2)
                self.assertIn(message, error)
                self.assertEqual(self.loop.read_text(), BASE_LOOP)

    def runner_cmd(self, kind, details, code=0):
        return self.cli('runner', 'demo-1', kind, json.dumps(details), code=code)

    def assert_runner_append(self, kind, details):
        before = self.loop.read_text()
        self.runner_cmd(kind, details)
        after = self.loop.read_text()
        self.assertTrue(after.startswith(before))
        added = after[len(before):].splitlines()
        self.assertEqual(len(added), 1)
        self.assertTrue(added[0].startswith('- Runner: '))
        entry = loop_record.parse_runner_log(after)[-1]
        self.assertRegex(entry['at'], r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$')
        self.assertEqual(entry, {'at': entry['at'], 'kind': kind, **details})

    def test_runner_watch_round_trips_without_moving_the_stage(self):
        self.stage_cmd('select')
        entries = self.logged()
        self.log.write_text('')
        self.assert_runner_append('watch', {
            'entry_at': entries[-1]['at'], 'from': 'start', 'coordinator_to': 'select',
            'runner_to': None, 'agree': False, 'facts': ['slot full'],
            'runner_version': '0.1.0', 'factory_digest': 'digest',
        })
        self.assertEqual(self.logged(), entries)
        self.assertEqual(loop_record.current_stage(self.logged()), 'select')
        self.assertEqual(self.docket_stage(), 'select')
        self.assertEqual([json.loads(line) for line in self.log.read_text().splitlines()],
                         [['docket', 'doc', 'path', 'loop', 'demo-1']])

    def test_runner_watch_skipped_round_trips_without_moving_the_stage(self):
        self.stage_cmd('select')
        entries = self.logged()
        self.assert_runner_append('watch_skipped', {
            'stage_index': 0, 'table_digest': 'a' * 64, 'live_digest': 'b' * 64,
            'reason': 'factory digest mismatch',
        })
        self.assertEqual(self.logged(), entries)
        self.assertEqual(self.docket_stage(), 'select')

    def test_runner_watch_skipped_requires_both_digests(self):
        details = {'stage_index': 0, 'table_digest': 'a' * 64, 'live_digest': 'b' * 64,
                   'reason': 'factory digest mismatch'}
        before = self.loop.read_bytes()
        for key in ('table_digest', 'live_digest'):
            with self.subTest(key=key):
                missing = {name: value for name, value in details.items() if name != key}
                self.assertIn(f'requires {key}', self.runner_cmd('watch_skipped', missing, code=2))
                self.assertEqual(self.loop.read_bytes(), before)

    def test_runner_watch_skipped_refuses_invalid_details_without_appending(self):
        details = {'stage_index': 0, 'table_digest': 'a' * 64, 'live_digest': 'b' * 64,
                   'reason': 'factory digest mismatch'}
        before = self.loop.read_bytes()
        for changes, message in [
            ({'live_digest': 'a' * 64}, 'digests must differ'),
            ({'table_digest': 'A' * 64}, 'table_digest must be 64 lowercase hexadecimal characters'),
            ({'live_digest': 'b' * 63}, 'live_digest must be 64 lowercase hexadecimal characters'),
            ({'live_digest': 'g' * 64}, 'live_digest must be 64 lowercase hexadecimal characters'),
            ({'live_digest': 'b' * 64 + '\n'}, 'live_digest must be 64 lowercase hexadecimal characters'),
            ({'stage_index': True}, 'stage_index must be int'),
            ({'stage_index': -1}, 'stage_index must be non-negative'),
            ({'reason': ' '}, 'reason must be non-empty'),
            ({'reason': 'first\nsecond'}, 'reason must be single-line'),
            ({'agree': False}, 'unexpected fields for watch_skipped: agree'),
        ]:
            with self.subTest(changes=changes):
                error = self.runner_cmd('watch_skipped', dict(details, **changes), code=2)
                self.assertIn(message, error)
                self.assertEqual(self.loop.read_bytes(), before)

    def test_runner_agent_round_trips(self):
        self.assert_runner_append('agent', {
            'worker': 'reviewer', 'harness': 'pi', 'model': 'openai-codex/gpt-6.2-sol',
            'terminal': 't99', 'round': 2, 'head': 'a' * 40,
            'inputs': ['~/dev/example/builds/demo-1/report.md', 'builds/demo-1/gates.json'],
        })

    def test_runner_shortens_home_paths_in_results_and_agent_inputs(self):
        home = self.repo.parent
        self.env['HOME'] = str(home)
        self.runner_cmd('result', {
            'worker': 'reviewer', 'path': f'{home}/reports/review.md', 'outcome': 'pass',
        })
        self.runner_cmd('agent', {
            'worker': 'reviewer', 'harness': 'pi', 'model': 'openai-codex/gpt-6.2-sol',
            'terminal': 't99', 'round': 2, 'head': 'a' * 40,
            'inputs': [f'{home}/reports/report.md', f'{home}-elsewhere/packet.md', 'builds/demo-1/gates.json'],
        })
        result, agent = loop_record.parse_runner_log(self.loop.read_text())[-2:]
        self.assertEqual(result['path'], '~/reports/review.md')
        self.assertEqual(agent['inputs'], ['~/reports/report.md', f'{home}-elsewhere/packet.md',
                                           'builds/demo-1/gates.json'])

    def test_runner_result_round_trips(self):
        self.assert_runner_append('result', {
            'worker': 'reviewer', 'path': '~/dev/example/builds/demo-1/review.md', 'outcome': 'pass',
        })

    def test_runner_result_round_trips_with_answerer_metadata(self):
        digest = '0123456789abcdef' * 4
        question_id = 'demo-q-0123456789abcdef'
        for fields in (
            {'outcome': 'owner', 'digest': digest, 'question_id': question_id},
            {'outcome': 'answered', 'digest': digest},
            {'outcome': 'owner', 'question_id': question_id},
        ):
            with self.subTest(fields=fields):
                self.assert_runner_append('result', {
                    'worker': 'answerer', 'path': '/builds/demo-1/evidence/answer.json', **fields,
                })

    def test_runner_result_still_accepts_legacy_packed_outcome(self):
        self.assert_runner_append('result', {
            'worker': 'answerer', 'path': '/builds/demo-1/evidence/answer.json',
            'outcome': 'owner:demo-q-0123456789abcdef:' + '0123456789abcdef' * 4,
        })

    def test_runner_result_refuses_malformed_answerer_metadata_without_appending(self):
        details = {'worker': 'answerer', 'path': '/builds/demo-1/evidence/answer.json', 'outcome': 'owner'}
        for field, value, message in (
            ('digest', 42, 'digest must be str'),
            ('digest', 'a' * 63, 'digest must be 64 lowercase hex digits'),
            ('digest', 'A' * 64, 'digest must be 64 lowercase hex digits'),
            ('digest', 'g' * 64, 'digest must be 64 lowercase hex digits'),
            ('question_id', 42, 'question_id must be str'),
            ('question_id', 'demo-s-0123456789abcdef', 'question_id must be a Docket question ID'),
        ):
            with self.subTest(field=field, value=value):
                before = self.loop.read_bytes()
                error = self.runner_cmd('result', dict(details, **{field: value}), code=2)
                self.assertIn(message, error)
                self.assertEqual(self.loop.read_bytes(), before)

    def test_runner_relay_receipts_accept_only_their_exact_fields(self):
        details = {'relay_id': 'answerer-7', 'terminal': 't2'}
        self.stage_cmd('select')
        stage_log = self.logged()
        self.log.write_text('')
        for kind in ('relay_attempt', 'relay_delivered'):
            with self.subTest(kind=kind):
                before = self.loop.read_bytes()
                error = self.runner_cmd(kind, dict(details, answer='not recorded'), code=2)
                self.assertIn(f'unexpected fields for {kind}: answer', error)
                self.assertEqual(self.loop.read_bytes(), before)
                error = self.runner_cmd(kind, {'relay_id': 'answerer-7'}, code=2)
                self.assertIn(f'{kind} runner record requires terminal', error)
                error = self.runner_cmd(kind, dict(details, relay_id=7), code=2)
                self.assertIn('relay_id must be str', error)
                self.assertEqual(self.loop.read_bytes(), before)
                self.assert_runner_append(kind, details)
        self.assertEqual(self.logged(), stage_log)
        self.assertEqual(self.docket_stage(), 'select')
        self.assertEqual([json.loads(line) for line in self.log.read_text().splitlines()],
                         [['docket', 'doc', 'path', 'loop', 'demo-1']] * 2)

    def test_runner_replay_distinguishes_unsent_ambiguous_and_delivered(self):
        answer = {'relay_id': 'answerer-7', 'terminal': 't2'}
        other = {'relay_id': 'answerer-8', 'terminal': 't2'}

        def replay(relay_id):
            return loop_record.relay_status(self.loop.read_text(), relay_id)

        self.assertEqual(replay('answerer-7'), 'unsent')
        self.runner_cmd('relay_attempt', answer)
        self.assertEqual(replay('answerer-7'), 'ambiguous')
        self.runner_cmd('relay_attempt', other)
        self.runner_cmd('relay_delivered', other)
        self.assertEqual(replay('answerer-7'), 'ambiguous')
        self.assertEqual(replay('answerer-8'), 'delivered')
        self.runner_cmd('relay_delivered', answer)
        self.assertEqual(replay('answerer-7'), 'delivered')

    def test_runner_refuses_to_repeat_an_attempt_or_confirm_the_wrong_send(self):
        answer = {'relay_id': 'answerer-7', 'terminal': 't2'}

        def refused(kind, details, why):
            before = self.loop.read_bytes()
            self.assertIn(why, self.runner_cmd(kind, details, code=2))
            self.assertEqual(self.loop.read_bytes(), before)

        refused('relay_delivered', answer, 'relay is unsent')
        self.runner_cmd('relay_attempt', answer)
        replacement = dict(answer, terminal='t3')
        refused('relay_attempt', replacement, 'relay is ambiguous')
        refused('relay_delivered', replacement, 'does not match attempt')
        self.runner_cmd('relay_delivered', answer)
        refused('relay_attempt', answer, 'relay is delivered')
        refused('relay_delivered', answer, 'relay is delivered')

    def test_runner_replay_rejects_a_delivery_without_its_attempt(self):
        self.loop.write_text(BASE_LOOP + '- Runner: ' + json.dumps({
            'kind': 'relay_delivered', 'at': '2026-12-21T10:00:00Z',
            'relay_id': 'answerer-7', 'terminal': 't2',
        }) + '\n')
        with self.assertRaisesRegex(ValueError, 'relay is unsent'):
            loop_record.relay_status(self.loop.read_text(), 'answerer-7')

    def test_runner_does_not_report_success_when_a_relay_receipt_cannot_sync(self):
        answer = {'relay_id': 'answerer-7', 'terminal': 't2'}
        for kind, status in [('relay_attempt', 'ambiguous'), ('relay_delivered', 'delivered')]:
            with self.subTest(kind=kind):
                def fail_sync(fd):
                    self.assertEqual(os.fstat(fd).st_ino, self.loop.stat().st_ino)
                    self.assertEqual(loop_record.relay_status(self.loop.read_text(), answer['relay_id']), status)
                    raise OSError('sync failed')

                cwd = Path.cwd()
                os.chdir(self.repo)
                try:
                    with patch.dict(os.environ, self.env), patch.object(os, 'fsync', side_effect=fail_sync):
                        with self.assertRaisesRegex(OSError, 'sync failed'):
                            loop_record.record_runner('demo-1', kind, answer)
                finally:
                    os.chdir(cwd)

    def test_runner_refuses_missing_fields_for_each_kind(self):
        for kind, missing in [('watch', 'runner_to'), ('agent', 'inputs'), ('result', 'path')]:
            with self.subTest(kind=kind):
                self.assertIn(missing, self.runner_cmd(kind, {}, code=2))
                self.assertEqual(self.loop.read_text(), BASE_LOOP)

    def test_runner_refuses_unknown_kind(self):
        self.assertIn('unknown runner kind', self.runner_cmd('coffee-break', {}, code=2))
        self.assertEqual(self.loop.read_text(), BASE_LOOP)

    def test_runner_refuses_string_agreement_instead_of_a_boolean(self):
        error = self.runner_cmd('watch', {
            'entry_at': '2026-12-19T10:00:00Z', 'from': 'start', 'coordinator_to': 'select',
            'runner_to': None, 'agree': 'false', 'facts': [],
            'runner_version': '0.1.0', 'factory_digest': 'digest',
        }, code=2)
        self.assertIn('agree must be bool', error)
        self.assertEqual(self.loop.read_text(), BASE_LOOP)

    def test_runner_refuses_fields_outside_its_schema(self):
        records = {
            'watch': {'entry_at': '2026-12-19T10:00:00Z', 'from': 'start', 'coordinator_to': 'select',
                      'runner_to': None, 'agree': False, 'facts': [], 'runner_version': '0.1.0',
                      'factory_digest': 'digest'},
            'agent': {'worker': 'reviewer', 'harness': 'pi', 'model': 'openai-codex/gpt-6.2-sol',
                      'terminal': 't99', 'round': 2, 'head': 'a' * 40, 'inputs': []},
            'result': {'worker': 'reviewer', 'path': 'review.md', 'outcome': 'pass'},
        }
        for kind, details in records.items():
            with self.subTest(kind=kind):
                error = self.runner_cmd(kind, dict(details, at='not-the-write-time'), code=2)
                self.assertIn(f'unexpected fields for {kind}: at', error)
                self.assertEqual(self.loop.read_text(), BASE_LOOP)

    def test_runner_cannot_append_while_the_loop_is_locked(self):
        with self.loop.open('r+') as locked:
            fcntl.flock(locked, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.assertIn(os.strerror(errno.EWOULDBLOCK), self.runner_cmd('result', {
                'worker': 'reviewer', 'path': 'review.md', 'outcome': 'pass',
            }, code=2))
            self.assertEqual(self.loop.read_text(), BASE_LOOP)

    def test_unknown_event_is_refused_without_writing(self):
        err = self.cli('event', 'demo-1', 'coffee-break', '--foreman', 't88', code=2)
        self.assertIn('unknown event', err)
        self.assertEqual(self.loop.read_text(), BASE_LOOP)

    def test_earlier_entries_are_never_rewritten(self):
        snapshots = [self.loop.read_text()]
        self.stage_cmd('select')
        snapshots.append(self.loop.read_text())
        self.stage_cmd('build', reason='off graph')
        snapshots.append(self.loop.read_text())
        self.hold_cmd('build')
        snapshots.append(self.loop.read_text())
        self.stage_cmd('end', reason='owner abandoned')
        snapshots.append(self.loop.read_text())
        for before, after in zip(snapshots, snapshots[1:]):
            self.assertTrue(after.startswith(before))
        self.assertEqual(len(self.logged()), 4)

    def test_docket_stage_matches_last_logged_stage(self):
        self.stage_cmd('select')
        self.stage_cmd('build')
        self.hold_cmd('build')
        self.assertEqual(self.docket_stage(), loop_record.current_stage(self.logged()))
        self.assertEqual(self.docket_stage(), 'build')

    def test_stage_change_refused_when_docket_stage_disagrees(self):
        self.stage_cmd('select')
        self.stage_file.write_text('review')
        err = self.stage_cmd('prepare', code=2)
        self.assertIn('does not match', err)
        self.assertEqual(self.logged()[-1]['to'], 'select')
        self.assertEqual(self.docket_stage(), 'review')

    def test_retrying_a_half_written_change_finishes_it(self):
        # docket stage succeeded, then the append failed: docket is one stage ahead of the log.
        self.stage_cmd('select')
        self.stage_file.write_text('prepare')
        err = self.hold_cmd(code=2)
        self.assertIn('stage demo-1 --to prepare', err)
        self.log.write_text('')
        self.stage_cmd('prepare', reason='retry')
        entry = self.logged()[-1]
        self.assertEqual((entry['from'], entry['to'], entry['graph']), ('select', 'prepare', 'allowed'))
        self.assertEqual(self.docket_stage(), 'prepare')
        calls = [json.loads(line) for line in self.log.read_text().splitlines()]
        self.assertNotIn(['docket', 'stage', 'demo-1', 'prepare'], calls)
        self.stage_cmd('build')
        self.assertEqual(self.docket_stage(), 'build')

    def test_docket_failure_appends_nothing(self):
        self.stage_cmd('select')
        before = self.loop.read_text()
        err = self.stage_cmd('prepare', code=2, env={'DOCKET_STAGE_FAIL': '1'})
        self.assertIn('docket', err)
        self.assertEqual(self.loop.read_text(), before)
        self.assertEqual(self.docket_stage(), 'select')

    def test_invalid_stage_inputs_are_refused_without_writing(self):
        self.stage_cmd('select')
        before = self.loop.read_text()
        cases = [
            (dict(to='coffee'), 'unknown stage'),
            (dict(to='prepare', reason='   '), 'non-empty'),
            (dict(to='prepare', evidence='a\nb'), 'single-line'),
            (dict(to='prepare', foreman='dead'), 'live'),
        ]
        for kwargs, expected in cases:
            with self.subTest(**kwargs):
                err = self.stage_cmd(code=2, **kwargs)
                self.assertIn(expected, err)
                self.assertEqual(self.loop.read_text(), before)

    def test_abandon_to_end_is_allowed(self):
        self.stage_cmd('select')
        self.stage_cmd('end', reason='owner abandoned')
        entry = self.logged()[-1]
        self.assertEqual((entry['from'], entry['to'], entry['graph']), ('select', 'end', 'allowed'))
        self.assertEqual(self.docket_stage(), 'end')

    def test_a_stage_after_end_starts_a_new_build_from_start(self):
        self.stage_cmd('select')
        self.stage_cmd('end', reason='owner abandoned')
        self.stage_cmd('select', reason='built again')
        entry = self.logged()[-1]
        self.assertEqual((entry['from'], entry['to'], entry['graph']), ('start', 'select', 'allowed'))
        self.stage_cmd('end', reason='abandoned again')
        self.stage_cmd('build', reason='skipped select by hand')
        entry = self.logged()[-1]
        self.assertEqual((entry['from'], entry['to'], entry['graph']), ('start', 'build', 'off-graph'))

    def test_tally_counts_a_ticket_file_with_two_builds_once(self):
        steps = _steps(FULL_FLOW) + [('close-out', 'end')] + _steps(FULL_FLOW)
        _write_build(self.repo, 'demo-2', 1, steps)
        summary = loop_record.tally([self.repo / 'builds/demo-2/loop.md'])
        self.assertEqual((summary['builds'], summary['whole_flow'], summary['off_graph_steps']), (1, 1, 0))

    def test_tally_command_reports_bar_progress(self):
        _write_build(self.repo, 'demo-2', 1, _steps(FULL_FLOW))
        out = self.cli('tally')
        self.assertEqual(out, 'builds with a stage log: 1\n'
                         'whole flow (select through close-out): 1 of 10\n'
                         'off-graph steps: 0 in 0 builds\n'
                         'last 5 builds clean: no (1 of 5 available)')

    def test_tally_json_preserves_legacy_fields_and_adds_phase_w_only_with_watches(self):
        _write_build(self.repo, 'legacy', 1, _steps(FULL_FLOW))
        self.assertEqual(json.loads(self.cli('tally', '--json')), {
            'builds': 1, 'whole_flow': 1, 'off_graph_steps': 0, 'off_graph_builds': 0,
            'last5': {'builds': 1, 'clean': False},
        })
        watched = self.write_watched_build('watched', 2, steps=[
            (0, 'start', 'select'), (1, 'select', 'prepare'), (2, 'prepare', 'build'),
            (3, 'build', 'review'), (3, 'review', 'end'),
        ], events=('recovery', 'fallback', 'hold', 'hold'))
        self.assertEqual(json.loads(self.cli('tally', '--json', str(watched))), {
            'builds': 1, 'whole_flow': 0, 'off_graph_steps': 0, 'off_graph_builds': 0,
            'last5': {'builds': 1, 'clean': False},
            'watch': {'agree': 5, 'disagree': 0, 'no_row': []},
            'phase_w': {
                'followed_builds': 1, 'agreed_streak': 1, 'bar_met': False,
                'last5': {
                    'reviews': {'entries': 1, 'missing_or_repeated_entries': 0, 'same_second_exits': 1,
                                'violations': 1},
                    'events': {'recovery': 1, 'fallback': 1, 'hold': 2},
                },
            },
        })

    def write_watched_build(self, ticket, minute, *, skip=(), disagree=(), steps=None, events=()):
        if steps is None:
            steps = [(second, frm, to) for second, (frm, to) in
                     enumerate(FULL_FLOW + [('close-out', 'end')])]
        path = self.repo / 'builds' / ticket / 'loop.md'
        path.parent.mkdir(parents=True, exist_ok=True)
        rows = []
        for index, (second, frm, to) in enumerate(steps):
            at = f'2026-12-20T10:{minute:02d}:{second:02d}Z' if isinstance(second, int) else second
            stage = dict(kind='stage', at=at, graph='allowed', to=to, **{'from': frm})
            rows.append('- Stage log: ' + json.dumps(stage))
            if index not in skip:
                agree = index not in disagree
                watch = dict(kind='watch', entry_at=at, coordinator_to=to, runner_to=to if agree else None,
                             agree=agree, facts=[], runner_version='0.1.0', factory_digest='fixture',
                             **{'from': frm})
                rows.append('- Runner: ' + json.dumps(watch))
        rows.extend('- Stage log: ' + json.dumps(dict(kind='event', event=event)) for event in events)
        path.write_text('\n'.join(rows) + '\n', encoding='utf-8')
        return path

    def test_tally_phase_w_counts_followed_builds_and_resets_streak(self):
        # Ten complete; one partway and one unwatched do not count or break the streak.
        for minute in range(1, 11):
            self.write_watched_build(f'watched-{minute}', minute)
        self.write_watched_build('partway', 11, skip=(0, 1))
        self.write_watched_build('unwatched', 12, skip=range(9))
        out = self.cli('tally')
        self.assertIn('followed from select to end: 10 of 10', out)
        self.assertIn('last 5 agreed: yes (5 of 5 consecutive followed builds)', out)
        self.assertIn('Phase W bar: met', out)

        # A complete disagreement counts as followed, but one agreement after it leaves a streak of one.
        self.write_watched_build('disagrees', 13, disagree=(4,))
        self.write_watched_build('after', 14)
        out = self.cli('tally')
        self.assertIn('followed from select to end: 12 of 10', out)
        self.assertIn('last 5 agreed: no (1 of 5 consecutive followed builds)', out)
        self.assertIn('Phase W bar: not met', out)

        self.write_watched_build('partway-disagrees', 15, skip=(0,), disagree=(4,))
        out = self.cli('tally')
        self.assertIn('followed from select to end: 12 of 10', out)
        self.assertIn('last 5 agreed: no (0 of 5 consecutive followed builds)', out)

    def test_tally_matches_same_second_moves_by_stage_index(self):
        path = self.write_watched_build('reused', 1)
        attempt = path.read_text(encoding='utf-8')
        prefix = '- Runner: '
        rows = attempt.splitlines()
        new = []
        for index, line in enumerate(rows[1::2], start=9):
            watch = json.loads(line[len(prefix):])
            watch['facts'] = [f'stage log index {index}']
            new.append(watch)

        def followed_with(watches):
            path.write_text(attempt + '\n'.join(rows[::2]) + '\n' + ''.join(
                prefix + json.dumps(watch) + '\n' for watch in watches), encoding='utf-8')
            return json.loads(self.cli('tally', '--json'))['phase_w']

        # The older attempt's unindexed watches are ambiguous, so only the indexed one counts.
        self.assertEqual(followed_with(new)['followed_builds'], 1)
        # A stale index cannot silently assign a watch to a different move.
        stale = dict(new[1], facts=['stage log index 9'])
        self.assertEqual(followed_with([stale, *new[1:]])['followed_builds'], 0)
        # A later agreeable replay of the same move cannot erase a recorded disagreement.
        disagree = dict(new[0], agree=False, runner_to=None)
        replay = followed_with([disagree, *new])
        self.assertEqual((replay['followed_builds'], replay['agreed_streak']), (1, 0))

    def test_tally_audits_review_timing_in_last_five_watched_builds(self):
        # Four clean reviews stay in the window; a still-running watched build adds three.
        overdue = [(0, 'start', 'select'), (1, 'select', 'prepare'), (2, 'prepare', 'build'),
                   (2, 'build', 'review'), (2, 'review', 'end')]
        self.write_watched_build('old', 1, steps=overdue)
        for minute in range(2, 6):
            self.write_watched_build(f'clean-{minute}', minute)
        self.write_watched_build('latest', 6, steps=[
            (0, 'start', 'select'), (1, 'select', 'prepare'), (2, 'prepare', 'build'),
            ('2026-12-20T10:06:03.1001Z', 'build', 'review'),
            ('2026-12-20T11:06:03.9001+01:00', 'review', 'correct'),
            ('2026-12-20T10:06:03.9999Z', 'correct', 'review'), (4, 'review', 'build'),
            ('unknown', 'build', 'review'), (7, 'review', 'correct'),
        ])
        self.write_watched_build('unwatched', 7, steps=overdue, skip=range(5))
        # One repeated entry second, one missing entry time and its unpaired exit,
        # and one same-second exit. Old/unwatched same-second exits do not count.
        self.assertIn('last 5 watched builds — reviews: 7 entries, 3 missing or repeated entry times, '
                      '1 same-second exits (4 violations)', self.cli('tally'))

    def test_tally_counts_events_across_last_five_watched_attempts(self):
        # The same ticket was built twice. Its older attempt is outside the watch window.
        reused = self.write_watched_build('reused', 1, events=('hold', 'hold', 'hold'))
        older = reused.read_text(encoding='utf-8')
        for minute in range(2, 6):
            self.write_watched_build(f'clean-{minute}', minute)
        self.write_watched_build('reused', 6, skip=(0,),
                                 events=('recovery', 'fallback', 'hold', 'hold', 'needs-coordinator'))
        reused.write_text(older + reused.read_text(encoding='utf-8'), encoding='utf-8')
        self.write_watched_build('unwatched', 7, skip=range(9), events=('fallback',))
        self.assertIn('last 5 watched builds — events: 1 recovery, 1 fallback, 2 hold', self.cli('tally'))

    def test_tally_reports_watch_agreement_and_no_matching_rows(self):
        self.stage_cmd('select')
        watch = {'entry_at': self.logged()[-1]['at'], 'from': 'start', 'coordinator_to': 'select',
                 'facts': [], 'runner_version': '0.1.0', 'factory_digest': 'digest'}
        for runner_to, agree in [('select', True), ('prepare', False), (None, False)]:
            self.runner_cmd('watch', dict(watch, runner_to=runner_to, agree=agree))
        self.runner_cmd('result', {'worker': 'reviewer', 'path': 'review.md', 'outcome': 'pass'})
        out = self.cli('tally')
        self.assertIn('builds with a stage log: 1', out)
        self.assertIn('runner watch: 1 agree, 2 disagree (1 with no matching row)', out)
        summary = loop_record.tally([self.loop])['watch']
        self.assertEqual(summary, {'agree': 1, 'disagree': 2, 'no_row': [
            {'ticket': 'demo-1', **loop_record.parse_runner_log(self.loop.read_text())[2]},
        ]})

    def test_tally_counts_watch_skipped_without_extending_or_resetting_streak(self):
        self.write_watched_build('followed', 1)
        partial = self.write_watched_build('demo-1', 2, skip=(1, 4))
        partial.write_text(BASE_LOOP + partial.read_text())
        for index in (1, 4):
            self.runner_cmd('watch_skipped', {
                'stage_index': index, 'table_digest': 'a' * 64, 'live_digest': 'b' * 64,
                'reason': 'factory digest mismatch',
            })

        summary = json.loads(self.cli('tally', '--json'))
        self.assertEqual(summary['watch'], {'agree': 16, 'disagree': 0, 'no_row': [], 'not_comparable': 2})
        self.assertEqual(summary['phase_w']['followed_builds'], 1)
        self.assertEqual(summary['phase_w']['agreed_streak'], 1)
        self.assertIn('runner watch skipped: 2 not comparable', self.cli('tally'))

    def test_tally_reports_a_watch_skip_without_comparable_watches(self):
        self.stage_cmd('select')
        self.runner_cmd('watch_skipped', {
            'stage_index': 0, 'table_digest': 'a' * 64, 'live_digest': 'b' * 64,
            'reason': 'factory digest mismatch',
        })
        summary = json.loads(self.cli('tally', '--json'))
        self.assertEqual(summary['watch'], {'agree': 0, 'disagree': 0, 'no_row': [], 'not_comparable': 1})
        self.assertNotIn('phase_w', summary)
        self.assertIn('runner watch skipped: 1 not comparable', self.cli('tally'))

    def test_terminal_update_rejects_wrong_label_cwd_or_state(self):
        terminals = {
            't80': {'address': 't80', 'state': 'finished', 'cwd': '/tmp/demo-build',
                    'labels': {'ticket': 'demo-1'}},
            't81': {'address': 't81', 'state': 'live', 'cwd': '/tmp/demo-build',
                    'labels': {'ticket': 'other-1'}},
            't82': {'address': 't82', 'state': 'live', 'cwd': '/tmp/other-build',
                    'labels': {'ticket': 'demo-1'}},
            't83': {'address': 't83', 'state': 'live', 'cwd': '/tmp/demo-build',
                    'labels': {'ticket': 'demo-1', 'role': 'issue-chat'}},
            't84': {'address': 't84', 'state': 'live', 'cwd': '/tmp/demo-build',
                    'labels': {'ticket': 'demo-1', 'scratch': '1'}},
        }
        env = {'HC_TERMINALS': json.dumps(terminals)}
        for addr, expected in [
            ('t80', 'live'),
            ('t81', 'ticket'),
            ('t82', 'worktree'),
            ('t83', 'issue-chat'),
            ('t84', 'scratch'),
            ('bad-id', 'address'),
        ]:
            with self.subTest(addr=addr):
                err = self.cli('update', 'demo-1', '--terminal', addr, code=2, env=env)
                self.assertIn(expected, err)
                self.assertEqual(self.loop.read_text(), BASE_LOOP)

    @unittest.skipUnless(shutil.which('docket'), 'real docket binary required')
    def test_real_docket_doc_show_accepts_updated_terminal(self):
        (self.repo / 'docket.toml').write_text('prefix = "demo"\n')
        (self.repo / 'tickets').mkdir()
        real_docket = shutil.which('docket')
        (self.root / 'docket').unlink()
        (self.root / 'docket').symlink_to(real_docket)
        terminals = {
            't88': {'address': 't88', 'state': 'live', 'cwd': '/tmp/demo-build',
                    'labels': {'ticket': 'demo-1'}},
            't99': {'address': 't99', 'state': 'live', 'cwd': '/tmp/demo-build',
                    'labels': {'ticket': 'demo-1'}},
        }
        env = {'HC_TERMINALS': json.dumps(terminals)}
        self.cli('update', 'demo-1', '--terminal', 't88', env=env)
        self.cli('update', 'demo-1', '--terminal', 't99', env=env)
        proc = subprocess.run(
            [real_docket, 'doc', 'show', 'loop', 'demo-1', '--json'],
            cwd=self.repo,
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data['previous_terminal'], 't88')
        self.assertEqual(data['terminal'], 't99')

    def test_harness_and_agy_model_switch(self):
        self.cli('update', 'demo-1', '--model', 'agy:gemini-4-neon-medium')
        text = self.loop.read_text()
        self.assertIn('- Switch harness: agy\n- Switch model: gemini-4-neon-medium\n', text)
        parsed = self.read_with_stub()
        self.assertEqual(parsed['Harness'], 'agy')
        self.assertEqual(parsed['Model'], 'gemini-4-neon-medium')

        self.cli('update', 'demo-1', '--model', 'anthropic/claude-opus-5-5')
        text = self.loop.read_text()
        self.assertIn('- Switch harness: pi\n- Switch model: anthropic/claude-opus-5-5\n', text)
        parsed = self.read_with_stub()
        self.assertEqual(parsed['Harness'], 'pi')
        self.assertEqual(parsed['Model'], 'anthropic/claude-opus-5-5')

        err = self.cli('update', 'demo-1', '--model', 'agy:missing-model', code=2)
        self.assertIn('does not list', err)
