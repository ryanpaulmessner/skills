import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().with_name('agy-hook.py')


def resolve_shfmt_dir():
    hooks = Path.home() / '.claude' / 'hooks'
    shfmt = subprocess.run(['sh', '-c', 'command -v shfmt'], text=True, capture_output=True).stdout.strip()
    if '/mise/shims/' in shfmt and hooks.is_dir():
        real = subprocess.run(['mise', 'which', 'shfmt'], cwd=hooks, text=True, capture_output=True)
        if real.returncode == 0 and real.stdout.strip():
            return str(Path(real.stdout.strip()).parent)
    return str(Path(shfmt).parent) if shfmt else None


class AgyHookTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.hooks = self.root / 'hooks'
        self.hooks.mkdir()
        self.work = self.root / 'work'
        self.work.mkdir()
        (self.hooks / 'docket-owner.py').write_text('def file_write(path, cwd):\n    pass\n')
        for name in ('block-dangerous-shell.sh', 'block-sensitive-commit.sh'):
            hook = self.hooks / name
            hook.write_text('#!/bin/sh\nexit 0\n')
            hook.chmod(0o755)
        env = dict(os.environ, HOUSE_GUARD_HOOKS_DIR=str(self.hooks))
        shfmt_dir = resolve_shfmt_dir()
        if shfmt_dir:
            env['PATH'] = f'{shfmt_dir}:{env.get("PATH", "")}'
        self.env = env

    def run_hook(self, payload, *, env=None):
        result = subprocess.run(
            [sys.executable, str(SCRIPT)],
            input=payload if isinstance(payload, str) else json.dumps(payload),
            text=True,
            capture_output=True,
            env=self.env if env is None else env,
            timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_allows_safe_command_and_read_only_tool(self):
        self.assertEqual(
            self.run_hook({'cwd': str(self.work), 'toolCall': {'name': 'run_command', 'args': {'CommandLine': 'git status'}}}),
            {'decision': 'allow'},
        )
        self.assertEqual(
            self.run_hook({'cwd': str(self.work), 'toolCall': {'name': 'read_file', 'args': {'Path': '/etc/hosts'}}}),
            {'decision': 'allow'},
        )

    def test_denies_when_shell_hook_refuses(self):
        hook = self.hooks / 'block-dangerous-shell.sh'
        hook.write_text('#!/bin/sh\necho "BLOCKED: bare rm" >&2\nexit 2\n')
        hook.chmod(0o755)
        decision = self.run_hook({
            'cwd': str(self.work),
            'toolCall': {'name': 'run_command', 'args': {'CommandLine': 'rm foo'}},
        })
        self.assertEqual(decision['decision'], 'deny')
        self.assertIn('BLOCKED: bare rm', decision['reason'])

    def test_fails_closed_when_hook_missing_or_crashes(self):
        (self.hooks / 'block-dangerous-shell.sh').unlink()
        decision = self.run_hook({
            'cwd': str(self.work),
            'toolCall': {'name': 'run_command', 'args': {'CommandLine': 'echo ok'}},
        })
        self.assertEqual(decision['decision'], 'deny')
        self.assertIn('could not run', decision['reason'])

        hook = self.hooks / 'block-dangerous-shell.sh'
        hook.write_text('#!/bin/sh\necho "boom" >&2\nexit 1\n')
        hook.chmod(0o755)
        decision = self.run_hook({
            'cwd': str(self.work),
            'toolCall': {'name': 'run_command', 'args': {'CommandLine': 'echo ok'}},
        })
        self.assertEqual(decision['decision'], 'deny')
        self.assertIn('boom', decision['reason'])

    def test_fails_closed_on_malformed_json(self):
        decision = self.run_hook('{not-json')
        self.assertEqual(decision['decision'], 'deny')
        self.assertIn('internal error', decision['reason'])

    def test_blocks_protected_docket_approval_write_and_edit(self):
        approval = self.root / 'data' / 'docket' / 'approvals' / 'sk-1.json'
        env = dict(self.env, XDG_DATA_HOME=str(self.root / 'data'))
        for tool in ('write_file', 'edit_file'):
            with self.subTest(tool=tool):
                decision = self.run_hook({
                    'cwd': str(self.work),
                    'toolCall': {'name': tool, 'args': {'Path': str(approval)}},
                }, env=env)
                self.assertEqual(decision['decision'], 'deny')
                self.assertIn('docket', decision['reason'].lower())

    def test_allows_normal_file_write(self):
        decision = self.run_hook({
            'cwd': str(self.work),
            'toolCall': {'name': 'write_file', 'args': {'Path': str(self.work / 'ok.txt')}},
        })
        self.assertEqual(decision, {'decision': 'allow'})

    def test_blocks_docket_owner_refusal(self):
        (self.hooks / 'docket-owner.py').write_text('def file_write(path, cwd):\n    raise ValueError("owner only")\n')
        decision = self.run_hook({
            'cwd': str(self.work),
            'toolCall': {'name': 'edit_file', 'args': {'Path': str(self.work / 'ticket.md')}},
        })
        self.assertEqual(decision['decision'], 'deny')
        self.assertIn('docket question', decision['reason'])

    def test_denies_unknown_and_unguarded_tools_by_default(self):
        for name in ('run_workflow', 'invoke_subagent', 'swarm', 'mcp_custom_delete', 'unknown_tool'):
            with self.subTest(tool=name):
                decision = self.run_hook({
                    'cwd': str(self.work),
                    'toolCall': {'name': name, 'args': {}},
                })
                self.assertEqual(decision['decision'], 'deny')
                self.assertIn('unguarded tool', decision['reason'])

    def test_manage_task_allows_safe_actions_and_denies_send_input(self):
        for action in ('list', 'status', 'kill'):
            with self.subTest(action=action):
                decision = self.run_hook({
                    'cwd': str(self.work),
                    'toolCall': {'name': 'manage_task', 'args': {'Action': action}},
                })
                self.assertEqual(decision, {'decision': 'allow'})
        decision = self.run_hook({
            'cwd': str(self.work),
            'toolCall': {'name': 'manage_task', 'args': {'Action': 'send_input', 'Input': 'rm -rf /'}},
        })
        self.assertEqual(decision['decision'], 'deny')
        self.assertIn('send_input', decision['reason'])

    def test_allows_known_read_only_tools(self):
        for name in ('read_file', 'search_web', 'update_steps', 'ask_question'):
            with self.subTest(tool=name):
                decision = self.run_hook({
                    'cwd': str(self.work),
                    'toolCall': {'name': name, 'args': {}},
                })
                self.assertEqual(decision, {'decision': 'allow'})

    def test_slow_hook_times_out_and_denies(self):
        hook = self.hooks / 'block-dangerous-shell.sh'
        hook.write_text('#!/bin/sh\nsleep 5\nexit 0\n')
        hook.chmod(0o755)
        env = dict(self.env, HOUSE_GUARD_TIMEOUT='0.3')
        decision = self.run_hook({
            'cwd': str(self.work),
            'toolCall': {'name': 'run_command', 'args': {'CommandLine': 'echo slow'}},
        }, env=env)
        self.assertEqual(decision['decision'], 'deny')
        self.assertIn('timed out', decision['reason'])


if __name__ == '__main__':
    unittest.main()
