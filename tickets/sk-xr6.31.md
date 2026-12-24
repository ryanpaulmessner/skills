---
id: sk-xr6.31
title: "Recovery: restart a dead build whose worktree moved past its base"
type: bug
status: closed
priority: 1
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-20
close_reason: "Merged in PR #274: restart resumes a dead build whose HEAD descends from its base, keeping dirty work in place; wrong-job grants name the slot ask."
stage: "end"
---

## For you
A build whose terminal died mid-work can be restarted with one documented command, keeping its work. Today every route refuses it.

## Why now
2026-12-20, docket coordinator, docket-p9m.14: build t39m died on a content filter. It left uncommitted work, a HEAD past the recorded Base SHA (it had merged a newer tip), and no terminal. The refusals, in order:
- go: loop.md exists.
- restart: the worktree is dirty, then HEAD differs from the recorded base.
- resume and round: docket had granted the slot as 'new'.
What worked was stashing the work, running 'docket slot ask <t> fix_round', then 'launch.py round'. That path isn't written down anywhere.

## Touches
launch.py restart: accept a HEAD that descends from the recorded Base SHA (git merge-base --is-ancestor), and record the new head in loop.md. Decide whether a dirty tree is refused with the exact stash-and-restart commands, or kept as-is and named in the restart brief. launch.py's grant check: when the grant's job doesn't match, name the docket slot ask command for the right job. recovery.md: one row for 'terminal gone, work in worktree', naming the path.

## Leaves alone
Docket's grant jobs; a HEAD that doesn't descend from the base is still refused.

## How to check
CLI tests with real git:
- A HEAD that descends from the base restarts.
- A HEAD that diverges is refused.
- A dirty tree gets the documented outcome.
- A grant for the wrong job is refused, naming the slot ask command.
Fresh sessions given recovery.md find the path.

## Risk or cost
Small to medium: restart behaviour in every repo.

## Visual change
No
