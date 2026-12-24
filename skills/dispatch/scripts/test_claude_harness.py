"""Claude Code builds: model names, folder trust and the command a build runs."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import launch  # noqa: E402


class ClaudeModelTest(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.dict(launch.os.environ)
        patcher.start()
        self.addCleanup(patcher.stop)
        os.environ.pop('COORDINATOR_HARNESS', None)

    def test_names_only_claude_specs(self):
        self.assertEqual(launch.claude_model('claude:claude-sonnet-5-6'), 'claude-sonnet-5-6')
        for other in ('anthropic/claude-sonnet-5-6', 'agy/gemini-helium', 'claude-sonnet-5-6'):
            self.assertIsNone(launch.claude_model(other))

    def test_refuses_bad_names_and_flags(self):
        for bad in ('claude:', 'claude:has space', 'claude:a/b', 'claude:--dangerously-skip-permissions', 'claude:x\n'):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, 'invalid Claude Code model'):
                launch.claude_model(bad)

    def test_missing_program_is_refused(self):
        with mock.patch.object(launch.shutil, 'which', return_value=None), \
                self.assertRaisesRegex(ValueError, 'not on PATH'):
            launch.check_provider('claude:claude-sonnet-5-6')

    def test_codex_coordinator_is_refused(self):
        os.environ['COORDINATOR_HARNESS'] = 'codex'
        with self.assertRaisesRegex(ValueError, 'unset COORDINATOR_HARNESS'):
            launch.check_provider('claude:claude-sonnet-5-6')

    def test_no_launch_can_skip_permission_checks(self):
        source = Path(launch.__file__).read_text()
        for text in ('dangerously-skip-permissions', 'bypassPermissions', 'dontAsk'):
            self.assertNotIn(text, source)


class ClaudeTrustTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.main = self.root / 'repo'
        subprocess.run(['git', 'init', '-q', '-b', 'main', str(self.main)], check=True)
        subprocess.run(['git', '-C', str(self.main), '-c', 'user.name=T', '-c', 'user.email=t@example.org',
                        'commit', '-qm', 'base', '--allow-empty'], check=True)
        self.tree = self.root / 'repo-worktrees' / 'demo-1-build'
        subprocess.run(['git', '-C', str(self.main), 'worktree', 'add', '-q', '-b', 'b', str(self.tree)], check=True)
        self.config = self.root / 'config' / '.claude.json'
        self.config.parent.mkdir()
        patcher = mock.patch.dict(launch.os.environ, {'CLAUDE_CONFIG_DIR': str(self.config.parent)})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_records_only_this_worktree_and_keeps_other_settings(self):
        other = {'numStartups': 7, 'projects': {'/elsewhere': {'hasTrustDialogAccepted': False, 'x': 1}}}
        self.config.write_text(json.dumps(other))
        self.config.chmod(0o600)
        launch.trust_claude_worktree(self.tree)
        data = json.loads(self.config.read_text())
        self.assertEqual(data['numStartups'], 7)
        self.assertEqual(data['projects']['/elsewhere'], {'hasTrustDialogAccepted': False, 'x': 1})
        self.assertEqual(data['projects'][str(self.tree)], {'hasTrustDialogAccepted': True})
        self.assertEqual(self.config.stat().st_mode & 0o777, 0o600)

    def test_creates_config_when_missing_and_is_idempotent(self):
        launch.trust_claude_worktree(self.tree)
        before = self.config.read_text()
        launch.trust_claude_worktree(self.tree)
        self.assertEqual(self.config.read_text(), before)
        self.assertEqual(json.loads(before), {'projects': {str(self.tree): {'hasTrustDialogAccepted': True}}})

    def test_linked_config_keeps_its_link(self):
        target = self.root / 'real.json'
        target.write_text('{}')
        self.config.symlink_to(target)
        launch.trust_claude_worktree(self.tree)
        self.assertTrue(self.config.is_symlink())
        self.assertIn(str(self.tree), json.loads(target.read_text())['projects'])

    def test_refuses_main_checkout_and_odd_config(self):
        with self.assertRaisesRegex(ValueError, 'main checkout'):
            launch.trust_claude_worktree(self.main)
        self.assertFalse(self.config.exists())
        self.config.write_text('[]')
        with self.assertRaisesRegex(ValueError, 'unexpected shape'):
            launch.trust_claude_worktree(self.tree)
        self.assertEqual(self.config.read_text(), '[]')


if __name__ == '__main__':
    unittest.main()
