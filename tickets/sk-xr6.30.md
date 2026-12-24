---
id: sk-xr6.30
title: "Move worktrees that loop records name into <repo>-worktrees"
type: task
status: closed
priority: 3
parent: sk-xr6
blocked_by: ["sk-6us"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-22
close_reason: "Merged in PR 328: sweep --move migrates recorded worktrees and rewrites their paths"
stage: "end"
---

## For you
The 95 old sibling worktrees that loop records name move under <repo>-worktrees too, with their records and Pi sessions still pointing at them.

## Why now
2026-12-20, sk-6us: the one-time move skips worktrees named in a loop record (skills 21, docket 74), because their absolute paths live in loop.md and in Pi session discovery. Most of them will be removed once merged. This ticket covers the ones that stay.

## Touches
worktree_sweep.py --move for recorded worktrees: rewrite the Worktree line in loop.md (under the loop lock) and anything else that stores the path, such as Pi session lookup or Herdr cwd. Read-only check across docket's builds/ records.

## Leaves alone
Live builds.

## How to check
A fixture build that's been moved can still be resumed, restarted and retired. The sweep's dry run lists what it would rewrite.

## Risk or cost
Medium. Run only with every coordinator idle.

## Visual change
No
