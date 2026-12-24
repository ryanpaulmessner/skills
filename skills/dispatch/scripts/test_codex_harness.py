"""Codex builds: the command a build starts with, the session a resume finds, the house hook Codex runs, and sends."""
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import launch  # noqa: E402
import model_fallback as fallback  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
HOOK = ROOT / 'pi' / 'house-guard' / 'codex-hook.py'
HOOKS_DIR = Path.home() / '.claude' / 'hooks'
SESSION = '01a28f51-ea52-7342-a5db-5bc600bbb7cc'


class CodexCommandTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.main = self.root / 'repo'
        self.tree = self.root / 'repo-worktrees' / 'demo-1-build'
        (self.main / '.git').mkdir(parents=True)
        (self.main / 'builds').mkdir()
        self.tree.mkdir(parents=True)
        self.guard = ['-c', 'hooks.PreToolUse=[]']
        self.patch = mock.patch.object(launch, 'main_checkout', lambda tree: self.main)
        self.patch.start()
        self.addCleanup(self.patch.stop)

    def test_start_command_is_workspace_write_with_no_approval_prompts(self):
        command = launch.codex_command('gpt-6-luna', self.tree, self.guard, 'Read brief', effort='medium')
        self.assertEqual(command, ['codex', *self.guard, '--model', 'gpt-6-luna', '--sandbox', 'workspace-write',
                                   '--ask-for-approval', 'never', '--cd', str(self.tree),
                                   '--add-dir', str(self.main / '.git'), '--add-dir', str(self.main / 'builds'),
                                   '-c', 'model_reasoning_effort="medium"',
                                   'Read brief'])
        self.assertNotIn('--dangerously-bypass-approvals-and-sandbox', command)
        self.assertNotIn('--dangerously-bypass-hook-trust', command)

    def test_resume_command_names_the_session_and_takes_a_continuation(self):
        command = launch.codex_command('gpt-6-luna', self.tree, self.guard, 'resume', SESSION, 'Fix round 2')
        self.assertEqual(command[-3:], ['resume', SESSION, 'Fix round 2'])
        self.assertNotIn('-c', command[command.index('--add-dir') + 2:])

    def test_writable_dirs_stop_at_git_metadata_and_builds(self):
        (self.main / 'factory').mkdir()
        command = launch.codex_command('gpt-6-luna', self.tree, self.guard, 'Read brief')
        self.assertNotIn(str(self.main), command)
        self.assertNotIn(str(self.main / 'factory'), command)

    def test_build_worktree_gets_a_projects_trust_override_and_main_checkout_does_not(self):
        command = 'house-hook'
        build = launch.codex_overrides(self.tree, command, 'sha256:x')
        self.assertIn(f'projects={{"{self.tree}"={{trust_level="trusted"}}}}', build)
        worker = launch.codex_overrides(self.main, command, 'sha256:x')
        self.assertFalse(any(arg.startswith('projects=') for arg in worker))
        self.assertIn('hooks.PreToolUse=[{matcher="^(Bash|apply_patch)$",hooks=[{type="command",command="house-hook",timeout=30}]}]', worker)
        self.assertIn('hooks.state={"/<session-flags>/config.toml:pre_tool_use:0:0"={trusted_hash="sha256:x"}}', worker)

    def test_effort_is_optional(self):
        command = launch.codex_command('gpt-6-luna', self.tree, self.guard, 'Read brief')
        self.assertNotIn('model_reasoning_effort="medium"', command)


class CodexSessionTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.tree = self.root / 'tree'
        self.tree.mkdir()
        self.other = self.root / 'other'
        self.other.mkdir()
        patcher = mock.patch.dict(os.environ, {'CODEX_HOME': str(self.root / 'codex')})
        patcher.start()
        self.addCleanup(patcher.stop)

    def rollout(self, name, cwd, sid=SESSION, *, kind='session_meta'):
        day = self.root / 'codex' / 'sessions' / '2026' / '12' / '23'
        day.mkdir(parents=True, exist_ok=True)
        path = day / f'rollout-{name}-{sid}.jsonl'
        path.write_text(json.dumps(dict(type=kind, payload=dict(id=sid, cwd=str(cwd)))) + '\n')
        return path

    def test_finds_the_session_recorded_for_this_worktree(self):
        self.rollout('2026-12-23T12-00-00', self.tree)
        self.assertEqual(launch.codex_session_id(self.tree), SESSION)

    def test_newest_session_in_the_worktree_wins_and_others_are_ignored(self):
        self.rollout('2026-12-23T12-00-00', self.tree, '11111111-2222-3333-4444-555555555555')
        self.rollout('2026-12-23T13-00-00', self.other, '66666666-2222-3333-4444-555555555555')
        newest = self.rollout('2026-12-23T14-00-00', self.tree, SESSION)
        os.utime(newest, (newest.stat().st_atime, newest.stat().st_mtime + 10))
        self.assertEqual(launch.codex_session_id(self.tree), SESSION)

    def test_missing_or_malformed_records_are_unknown(self):
        self.assertIsNone(launch.codex_session_id(self.tree))
        self.rollout('2026-12-23T12-00-00', self.tree, 'not-a-uuid')
        self.assertIsNone(launch.codex_session_id(self.tree))
        self.rollout('2026-12-23T12-00-01', self.tree, SESSION, kind='event_msg')
        self.assertIsNone(launch.codex_session_id(self.tree))


class CodexFixRoundTest(unittest.TestCase):
    def test_fix_round_resumes_the_recorded_session_with_its_continuation(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        tree = Path(temp.name).resolve() / 'demo-1-build'
        tree.mkdir()
        main = Path(temp.name).resolve() / 'repo'
        (main / '.git').mkdir(parents=True)
        (main / 'builds').mkdir()
        fields = {'Worktree': str(tree), 'Harness': 'codex', 'Model': 'gpt-6-luna', 'Terminal': 't9',
                  'Build name': 'demo-1-build', 'Tickets': 'demo-1'}
        started = {}

        def run_admitted(permit, ticket, name, cwd, scope, run_cmd):
            started['run'] = run_cmd
            return 't10'
        registration = mock.Mock()
        with mock.patch.object(launch, 'install_codex_guard', return_value=['-c', 'hooks.state={}']), \
                mock.patch.object(launch, 'main_checkout', lambda _: main), \
                mock.patch.object(launch, 'run_admitted', run_admitted), \
                mock.patch.object(launch.instruct, 'check_stops'), \
                mock.patch.object(launch.loop_record, 'record_terminal'), \
                mock.patch.object(launch, 'note'), \
                mock.patch.object(launch, 'confirm'):
            code, address = launch.resume_session(mock.Mock(), fields, '', 'demo-1', 'gpt-6-luna', registration,
                                                  mock.Mock(), session_id=SESSION,
                                                  continuation='Fix the review findings.')
        self.assertIsNone(code)
        self.assertEqual(address, 't10')
        run = started['run']
        self.assertEqual(run[run.index('--model'):], [
            '--model', 'gpt-6-luna', '--sandbox', 'workspace-write', '--ask-for-approval', 'never',
            '--cd', str(tree), '--add-dir', str(main / '.git'), '--add-dir', str(main / 'builds'),
            'resume', SESSION, 'Fix the review findings.'])


class CodexGuardTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tree = Path(temp.name).resolve()

    def test_hook_refuses_bare_rm_and_passes_plain_commands(self):
        if not (HOOKS_DIR / 'block-dangerous-shell.sh').is_file():
            self.skipTest('house shell hooks are not installed')
        self.assertEqual(self.run_hook({'tool_name': 'Bash', 'tool_input': {'command': 'rm -rf build'}}).returncode, 2)
        passed = self.run_hook({'tool_name': 'Bash', 'tool_input': {'command': 'git status'}})
        self.assertEqual(passed.returncode, 0, passed.stderr)

    def test_hook_refuses_tools_it_does_not_know_and_malformed_input(self):
        refused = self.run_hook({'tool_name': 'mcp__linear__save_issue', 'tool_input': {}})
        self.assertEqual(refused.returncode, 2)
        self.assertIn('unguarded tool', refused.stderr)
        self.assertEqual(self.run_hook({'tool_name': 'apply_patch', 'tool_input': {'command': 'no paths here'}}).returncode, 2)
        broken = subprocess.run([sys.executable, str(HOOK)], input='not json', capture_output=True, text=True,
                                timeout=30)
        self.assertEqual(broken.returncode, 2)
        self.assertIn('internal error', broken.stderr)

    def run_hook(self, event):
        event = dict(event, cwd=str(self.tree))
        return subprocess.run([sys.executable, str(HOOK)], input=json.dumps(event), capture_output=True,
                              text=True, timeout=60)


PATCH = '*** Begin Patch\n*** Add File: notes.md\n+hi\n*** Update File: sub/a.txt\n@@\n-x\n+y\n*** End Patch'


class CodexApplyPatchTest(unittest.TestCase):
    """The docket check itself is docket-owner.py's own test; here only which paths reach it is checked."""

    def evaluate(self, check):
        spec = importlib.util.spec_from_file_location('codex_hook', HOOK)
        hook = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(hook)
        seen = []

        def record(request, hdir, deadline):
            seen.append(request['path'])
            return check(request['path'])
        event = {'tool_name': 'apply_patch', 'tool_input': {'command': PATCH}, 'cwd': '/work'}
        with mock.patch.object(hook.agy, 'check_destination', side_effect=record):
            reason = hook.evaluate(event, hdir='/unused', deadline=time.monotonic() + 5)
        return reason, seen

    def test_every_path_the_patch_names_is_checked(self):
        reason, seen = self.evaluate(lambda path: None)
        self.assertIsNone(reason)
        self.assertEqual(seen, ['notes.md', 'sub/a.txt'])

    def test_one_refused_path_refuses_the_patch(self):
        reason, _ = self.evaluate(lambda path: 'BLOCKED: docket-owner.py: no' if path == 'sub/a.txt' else None)
        self.assertEqual(reason, 'BLOCKED: docket-owner.py: no')


class CodexFallbackSpecTest(unittest.TestCase):
    def test_codex_specs_parse_format_and_validate_as_their_own_harness(self):
        self.assertEqual(fallback.parse('codex:gpt-6-luna'), ('codex', 'gpt-6-luna'))
        self.assertEqual(fallback.format_spec('codex', 'gpt-6-luna'), 'codex:gpt-6-luna')
        self.assertTrue(fallback.valid('codex:gpt-6.2-sol'))
        self.assertFalse(fallback.valid('codex:'))

    def test_codex_catalog_reads_only_listed_models(self):
        listing = json.dumps({'models': [dict(slug='gpt-6-luna', visibility='list'),
                                         dict(slug='gpt-reserve', visibility='hide')]})
        with mock.patch.object(fallback.subprocess, 'run',
                               return_value=subprocess.CompletedProcess([], 0, listing, '')):
            self.assertEqual(fallback.codex_catalog(), {'codex:gpt-6-luna'})


class CodexSendTest(unittest.TestCase):
    def test_slash_text_is_a_message_to_a_codex_terminal(self):
        calls = []

        def output(*args, **_):
            calls.append(args)
            if args[:2] == ('hc', 'get'):
                return json.dumps({'status': {'app': 'codex', 'state': 'idle'}})
            return ''
        with mock.patch.object(launch, 'output', output):
            launch.send_to_build('t9', '/compact', harness=None)
        self.assertEqual(calls[-1], ('hc', 'send', 't9', '/compact'))
        self.assertFalse(any(c[:2] == ('hc', 'keys') for c in calls))


if __name__ == '__main__':
    unittest.main()
