---
id: sk-rpu
title: "Publish tolerates the pi log that test sessions leave in a subfolder of the build worktree"
type: bug
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-15
close_reason: "Merged in pull request 102; 258 dispatch tests pass on the combined tree and check.py is clean."
---

## For you
A build that ran its fresh test sessions from a subfolder no longer has its publish refused over a stray harness log.

## Why now
2026-12-15, sk-206: the build ran ten read-only test sessions with cwd skills/dispatch, which left skills/dispatch/.pi/jev-lens.log. 'closeout.py publish' refused: 'dirty worktree: ?? skills/dispatch/.pi/jev-lens.log'. The same file at the worktree root (.pi/) is already tolerated. The coordinator removed the log by hand and published.

## Touches
- skills/dispatch/scripts/closeout.py, the dirty-worktree check: treat untracked files under any '.pi/' directory like the root one (or only '*/.pi/*.log'; decide and say why)
- or skills/dispatch/brief-template.md: tell builds to remove session logs their test sessions leave; pick one, not both
- test_closeout.py

## Leaves alone
Every other untracked file still refuses publish.

## How to check
Test, failing first: an untracked nested .pi log does not refuse publish; any other untracked file still does.

## Risk or cost
A wider ignore could hide a real untracked file named under .pi; keep it to that directory name.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
