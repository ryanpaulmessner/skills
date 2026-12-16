---
id: sk-n5c
title: "go-state.py runs under python -I so the Stop hook's stale-hold check works again"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-15
close_reason: "Merged in pull request 107; after sync, python -I on the linked go-state.py no longer fails on the import; 263 tests passed on the branch under current Python and 3.9."
---

## For you
The check that stops a coordinator from ending a turn with a stalled Go ticket or a stale hold works again. Since pull request 97 it has been failing silently.

## Why now
2026-12-15, found by docket coordinator t1fx and reproduced here: 'python3 -I skills/dispatch/scripts/go-state.py' fails with "ModuleNotFoundError: No module named 'house_toml'". ~/.claude/hooks/stalled-go.py runs the script exactly that way (sys.executable -I) and on failure only adds the warning 'go-state.py check unavailable.'. Cause: sk-e4y (pull request 97) added 'import house_toml', a sibling module; isolated mode leaves the script's folder off the import path. The tests run the script without -I, so nothing caught it.

## Touches
- skills/dispatch/scripts/go-state.py and every other script that imports house_toml (list them; devserve's scripts and scripts/ carry the symlink): load the sibling by the script's resolved path so it works under -I and through the ~/.claude/skills symlink
- tests: run each real script with 'python -I' from another directory, through a symlinked path as the hook does

## Leaves alone
~/.claude/hooks/stalled-go.py (dotfiles' file; its coordinator has been told). house_toml's behaviour.

## How to check
Tests, failing first: 'python -I <symlinked path>/go-state.py' in a scratch docket repo prints the JSON and does not raise; the same for each other importer. Also under Python 3.9.

## Risk or cost
None beyond the import line; until it merges the Stop hook check is off.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
