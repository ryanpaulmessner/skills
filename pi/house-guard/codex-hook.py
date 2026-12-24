#!/usr/bin/env python3
"""Codex PreToolUse hook adapter for the shared ~/.claude/hooks/ guards (Python 3.9+).

launch.py wires this for Codex build sessions only (-c hooks.PreToolUse, matcher ^(Bash|apply_patch)$).
Bash runs the same shell guards as agy-hook.py (bare rm, sensitive commit, dangerous push). apply_patch
runs docket-owner.py on every file the patch names. A refusal exits 2 with the reason on stderr, which
Codex returns to the model. Unknown tools, unreadable input and internal errors are refused as well, so
the hook never fails open.
"""
import importlib.util
import json
from pathlib import Path
import re
import sys
import time


def load_agy_hook():
    # The shell and docket checks are shared with agy-hook.py; import them rather than copy them.
    spec = importlib.util.spec_from_file_location('agy_hook', Path(__file__).resolve().with_name('agy-hook.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


agy = load_agy_hook()
PATCH_PATH = re.compile(r'^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+?)\s*$', re.M)


def patch_text(tool_input):
    for key in ('command', 'input', 'patch'):
        value = tool_input.get(key)
        if isinstance(value, str):
            return value
    return None


def evaluate(event, hdir=None, deadline=None):
    if not isinstance(event, dict):
        return 'BLOCKED: house-guard received invalid PreToolUse payload.'
    name = event.get('tool_name')
    tool_input = event.get('tool_input')
    cwd = event.get('cwd')
    if not isinstance(tool_input, dict) or not isinstance(cwd, str) or not cwd:
        return 'BLOCKED: house-guard missing tool_input or cwd in PreToolUse payload.'
    hdir = agy.hooks_dir() if hdir is None else Path(hdir)
    if deadline is None:
        deadline = time.monotonic() + agy.total_timeout()
    if name == 'Bash':
        command = tool_input.get('command')
        if not isinstance(command, str):
            return 'BLOCKED: house-guard missing command for Bash.'
        return agy.check_command(command, cwd, hdir, deadline)
    if name == 'apply_patch':
        text = patch_text(tool_input)
        paths = [raw.strip() for raw in PATCH_PATH.findall(text)] if text else []
        if not paths:
            return 'BLOCKED: house-guard could not read the file paths in this apply_patch.'
        for raw in paths:
            reason = agy.check_destination({'path': agy.normalize_target(raw), 'cwd': cwd}, hdir, deadline)
            if reason:
                return reason
        return None
    return f'BLOCKED: house-guard refuses unguarded tool {name!r}; a build may run only Bash and apply_patch.'


def main():
    try:
        deadline = time.monotonic() + agy.total_timeout()
        reason = evaluate(json.load(sys.stdin), deadline=deadline)
    except Exception as exc:
        reason = f'BLOCKED: house-guard internal error: {type(exc).__name__}: {exc}'
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
