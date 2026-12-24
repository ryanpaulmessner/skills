---
id: sk-4ue
title: "sync-main: keep the main checkout on the work branch when it differs from the default"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 224: sync-main keeps the main checkout on a separate work branch (refuses otherwise, never switches); retire always syncs. Docket moved its checkout to its work branch first (docket #412)."
stage: "end"
---

## For you
Projects whose work branch isn't GitHub's default branch (for example staging, with production as the default) keep working tickets in their main checkout after sync-main.

## Why now
Raised by docket's coordinator, from docket-a03 and again docket-40o. skills/dispatch/scripts/sync-main.py checkout_base already resolves a separate work branch (docket's work_branch), but it refuses unless the main checkout is on origin's default branch ('expected default branch'). For a production/staging project, that puts the main checkout on production, which has no docket.toml or tickets/ until tickets reach production. Ticket commands there fail, and docket's build-branch recognition (it needs tickets/ on disk in the main checkout) can't match builds. 'docket branch' still works.

## Touches
- sync-main.py checkout_base: require the main checkout to be on the work branch when work != default, and fast-forward that branch. Keep today's behaviour when they're equal.
- Check closeout.py (publish base, integrate, retire) and launch.py prepare (worktree base) for the same default-branch assumption, and make them agree.
- Tests for both cases.
- The dispatch and onboarding docs line on where the main checkout sits.

## Leaves alone
docket itself, and repos whose work branch is the default.

## How to check
A test project whose work branch is staging and default is production: sync-main leaves the main checkout on staging, fast-forwarded, and docket ready runs there. The suites pass on both Pythons.

## Risk or cost
Medium. sync-main runs after every merge in every repo; the equal-branch path must not change.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: Do not merge yet, even after Approve: docket's work branch (feat/docket-dnc.37.3-split-desk) is intended, but its main checkout is on main with about 715 uncommitted records paths and 1483 commits of difference. Merging would make docket's sync-main, retire and records refuse. Docket's coordinator is filing a planned migration and will say when the checkout is on the work branch.
