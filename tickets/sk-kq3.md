---
id: sk-kq3
title: "launch.py can move a --self build to a new harness or model"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 192: launch.py brief turns a --self build into a briefed build on a chosen harness or model in place; then start. Not yet used on a real build."
kind: break_fix
---

## For you
A build prepared with `launch.py go --self` (the loop says `Author: coordinator`) can be moved to another harness or model through `launch.py`. It keeps its worktree, branch, Herdr space and worktree guard, so it isn't left stalled when the model it runs on hits a quota.

## Why now
On 2026-12-18 docket-chat (t2hd) reported six coordinator-authored docket builds stalled on the Antigravity quota until about 20:33Z: xg4.12, xg4.11, xg4.10, xg4.8, 6wr and 2ht.7. Ryan had asked for every build to move to Pi with `anthropic/claude-haiku-5-5`. `launch.py restart --model` and `launch.py start` refuse them, because `prepared()` raises `coordinator change: no build brief` for any loop with `Author: coordinator` (`launch.py` around line 896). The owner rule is that every stall gets fixed.

## Touches
- `launch.py`: a way to turn a `--self` loop into a briefed build. For example, `launch.py go <ticket> --from <fills>` on a ticket with an existing `--self` loop writes the brief, sets Harness, Model and Brief, drops `Author: coordinator`, and starts the build in the existing worktree and branch. Or `restart` or `resume` accept `--self` loops once a brief exists. Pick the smaller one and say why.
- Its tests.
- One line in `recovery.md`.

## Leaves alone
`--self` for changes the coordinator really does write itself. Pi and agy harness rules otherwise.

## How to check
Tests: a `--self` loop with a dirty worktree and commits becomes a briefed build on `anthropic/claude-haiku-5-5` (check the `hc run` argv), in the same worktree and branch, and in its own Herdr space. Its work-in-progress commits and uncommitted changes are untouched. A plain `--self` loop without that step still refuses `start` as today.

## Risk or cost
Low to medium: it touches launch's preparation checks, which every build goes through.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
