#!/usr/bin/env python3
"""Antigravity PreToolUse hook adapter for the shared ~/.claude/hooks/ guards (Python 3.9+).

Reads an agy PreToolUse JSON payload on stdin, runs the same checks as
pi/house-guard/index.ts (check-file.py + docket-owner.py, block-dangerous-shell.sh,
block-sensitive-commit.sh) under a single overall deadline well below the agy
hook timeout, allows only known read-only tools and checked command/file tools,
denies every other tool by default, and always exits 0 with valid JSON on stdout
so agy never fails open on a hook error or timeout.
"""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.parse import unquote, urlparse


DEFAULT_TIMEOUT = 10.0
SHELL_HOOKS = ('block-dangerous-shell.sh', 'block-sensitive-commit.sh')
UNICODE_SPACE = re.compile(r'[\u00A0\u2000-\u200A\u202F\u205F\u3000]')
READ_ONLY_TOOLS = frozenset({'read_file', 'search_web', 'update_steps', 'ask_question'})
WRITE_TOOLS = frozenset({'write_file', 'edit_file'})
COMMAND_TOOLS = frozenset({'run_command'})
SAFE_TASK_ACTIONS = frozenset({'list', 'status', 'kill'})


def hooks_dir():
    override = os.environ.get('HOUSE_GUARD_HOOKS_DIR')
    return Path(override) if override else Path.home() / '.claude' / 'hooks'


def check_file_script():
    return Path(__file__).resolve().with_name('check-file.py')


def total_timeout():
    raw = os.environ.get('HOUSE_GUARD_TIMEOUT')
    if not raw:
        return DEFAULT_TIMEOUT
    value = float(raw)
    if value <= 0:
        raise ValueError('HOUSE_GUARD_TIMEOUT must be positive')
    return value


def remaining(deadline, label):
    left = deadline - time.monotonic()
    if left <= 0:
        return None, f'BLOCKED: house-guard timed out before running {label}.'
    return left, None


def normalize_target(raw):
    path = UNICODE_SPACE.sub(' ', raw)
    if path.startswith('@'):
        path = path[1:]
    if path == '~' or path.startswith('~/'):
        return str(Path.home()) + path[1:]
    if path.startswith('file://'):
        parsed = urlparse(path)
        return unquote(parsed.path)
    return path


def check_destination(request, hdir, deadline):
    left, err = remaining(deadline, 'docket-owner.py')
    if err:
        return err
    hook = hdir / 'docket-owner.py'
    try:
        result = subprocess.run(
            [sys.executable, '-I', str(check_file_script()), str(hook)],
            input=json.dumps(request),
            text=True,
            capture_output=True,
            timeout=left,
        )
    except subprocess.TimeoutExpired:
        return 'BLOCKED: house-guard timed out running docket-owner.py.'
    except (OSError, subprocess.SubprocessError) as exc:
        return f'BLOCKED: docket-owner.py: {exc}'
    if result.returncode == 0 and result.stdout.strip() == 'allow':
        return None
    detail = result.stderr.strip() or f'exit {result.returncode}'
    return f'BLOCKED: docket-owner.py: {detail}'


def check_command(command, cwd, hdir, deadline):
    refusal = check_destination({'command': command, 'cwd': cwd}, hdir, deadline)
    if refusal:
        return refusal
    payload = json.dumps({'tool_name': 'Bash', 'tool_input': {'command': command}, 'cwd': cwd})
    for name in SHELL_HOOKS:
        left, err = remaining(deadline, name)
        if err:
            return err
        hook = hdir / name
        try:
            result = subprocess.run(
                [str(hook)],
                input=payload,
                text=True,
                capture_output=True,
                timeout=left,
            )
        except subprocess.TimeoutExpired:
            return f'BLOCKED: house-guard timed out running {name}.\nCommand: {command}'
        except (OSError, subprocess.SubprocessError) as exc:
            return f'BLOCKED: house-guard could not run {hook} ({exc}).\nCommand: {command}'
        if result.returncode == 0:
            continue
        if result.returncode == 2:
            return result.stderr.strip() or f'BLOCKED: {hook} refused the command.'
        detail = result.stderr.strip() or f'exit {result.returncode}'
        return f'BLOCKED: house-guard could not run {hook} ({detail}).\nCommand: {command}'
    return None


def evaluate(event, hdir=None, deadline=None):
    if not isinstance(event, dict):
        return 'BLOCKED: house-guard received invalid PreToolUse payload.'
    tool_call = event.get('toolCall')
    if not isinstance(tool_call, dict):
        return 'BLOCKED: house-guard missing toolCall in PreToolUse payload.'
    name = tool_call.get('name')
    if not isinstance(name, str) or not name:
        return 'BLOCKED: house-guard missing tool name in PreToolUse payload.'
    if name in READ_ONLY_TOOLS:
        return None
    args = tool_call.get('args')
    if name == 'manage_task':
        action = args.get('Action') if isinstance(args, dict) else None
        if action in SAFE_TASK_ACTIONS:
            return None
        return f'BLOCKED: house-guard refuses manage_task action {action!r}; only list/status/kill are allowed.'
    if name not in COMMAND_TOOLS and name not in WRITE_TOOLS:
        return (f'BLOCKED: house-guard refuses unguarded tool {name!r}; '
                'only checked command/file tools and known read-only tools are allowed.')
    cwd = event.get('cwd')
    if not isinstance(cwd, str) or not cwd:
        return 'BLOCKED: house-guard missing cwd in PreToolUse payload.'
    if not isinstance(args, dict):
        return f'BLOCKED: house-guard missing args for {name}.'
    hdir = hooks_dir() if hdir is None else Path(hdir)
    if deadline is None:
        deadline = time.monotonic() + total_timeout()
    if name in COMMAND_TOOLS:
        command = args.get('CommandLine')
        if not isinstance(command, str):
            return f'BLOCKED: house-guard missing CommandLine for {name}.'
        return check_command(command, cwd, hdir, deadline)
    raw_path = args.get('Path')
    if not isinstance(raw_path, str) or not raw_path:
        return f'BLOCKED: house-guard missing Path for {name}.'
    return check_destination({'path': normalize_target(raw_path), 'cwd': cwd}, hdir, deadline)


def main():
    try:
        deadline = time.monotonic() + total_timeout()
        event = json.load(sys.stdin)
        reason = evaluate(event, deadline=deadline)
    except Exception as exc:
        reason = f'BLOCKED: house-guard internal error: {type(exc).__name__}: {exc}'
    if reason:
        print(json.dumps({'decision': 'deny', 'reason': reason}))
    else:
        print(json.dumps({'decision': 'allow'}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
