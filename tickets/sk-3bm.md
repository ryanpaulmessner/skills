---
id: sk-3bm
title: "Merge queue and shared checkout lock"
type: feature
status: closed
priority: 2
parent: null
blocked_by: ["sk-e21"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-17
close_reason: "PR 146 merged: closeout.py hand-over, queue and queue --gate (approval order, cumulative trials, send-back with log; never merges); scoped sessions refused at approved; one bounded Git lock per checkout across publish, retire, records, sync-main and launch; global merges only without a repo coordinator. 438 tests pass. Approval time read from the local receipt until sk-4x9 switches to approved_at."
---

## For you
With several coordinators in one repo, only the repo coordinator merges, in the order you approved, and no two coordinators ever change the main checkout's Git state at the same time.

## Why now
Part (6) of the one-coordinator-per-initiative breakdown (same spec as part 5). Blocked by docket-8i6.2 (routing), by skills part (5), and by the dotfiles ticket for the merge guard (decision 17).

## Touches
- Handover: an initiative coordinator hands an approved pull request to the repo coordinator with a docket note or message naming it (decision 13).
- Merge queue in close-out: first approved, first merged; when approved pull requests pass alone but fail together, recheck them in approval order against the current base, merge each that passes, send the first that breaks back to its coordinator; a reviewed head is never changed (decision 20).
- Takeover: the repo coordinator retires builds whose initiative coordinator is gone and does that epic's README pass if it closes meanwhile (decision 19).
- One repo-wide lock around close-out and launch Git work in the main checkout (decision 14).
- `global.md`: the global coordinator merges only for repos with no coordinator of their own (decision 23).

## Leaves alone
The dotfiles merge guard that refuses `gh pr merge` from a scoped session (decision 17, dotfiles); docket's routing (docket-8i6.2).

## How to check
In a scratch repo: two approved pull requests from two initiative coordinators merge in approval order through the repo coordinator; a pair that fails together merges the first and sends the second back; two coordinators running close-out at once serialise on the lock; a retire for an ended initiative coordinator's build is done by the repo coordinator.

## Risk or cost
Medium to large. Close-out and launch are on every coordinator's path; the lock must not make a stop request wait behind a gate.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
- 2026-12-16 user: Dotfiles side of decision 17 is dot-98a (scoped coordinators cannot merge; scope becomes part of coordinator identity so a scoped coordinator does not lock out the repo coordinator). sk-3bm is blocked by dot-98a, docket-8i6.2 and sk-e21. Dotfiles also filed dot-zng (turn-end checks per scope), blocked by dot-98a, docket-8i6.1 and sk-e21.
- 2026-12-16 user: dot-98a is merged and live (dotfiles pull request 100); that blocker is gone. Still blocked by sk-e21 and docket-8i6.2.
- 2026-12-16 user: docket-8i6.2 (notice routing by initiative) is merged and installed (docket pull request 281, 2026-12-17). Remaining blocker: sk-e21 (building). dot-98a is live.
- 2026-12-16 user: Approval time: docket pull show v1 has none; the build reads 'at' from the local owner receipt, read only, behind one function. Docket filed docket-qd0 (pull show gains approved_at; Backlog, needs the owner's Go). When it lands, switch the function to approved_at; file that as a skills chore at sk-3bm close.
