---
id: sk-8be
title: "go-state and dispatch understand docket's new pickup 'in_review' (before docket-m2k is installed)"
type: task
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-15
close_reason: "Merged in pull request 95 at head 31c89f2: go-state accepts pickup in_review as accounted; dispatch checklist and go-queue name it. 229 tests. A real in_review row is not yet seen (needs docket-m2k installed)."
---

## For you
When a Go ticket's pull request is open and no build terminal is running, docket's Go queue will say in_review instead of unclaimed. The board check must accept that state instead of failing, and the board stops reading 'work' for a ticket that only awaits your Approve.

## Why now
Docket coordinator t1fx, 2026-12-14: docket-m2k is built and about to be published; it will not be installed until the owner approves. It adds pickup 'in_review' to 'docket ready --go --json'. go-state.py rejects unknown pickups (exit 1, state unknown), so every wake-up in a repo with an open own-change pull request would fail once it is installed. This is the fix for the inconsistency skills reported (sk-jmo and sk-euh read unclaimed with pull request 92 open).

## Touches
- skills/dispatch/scripts/go-state.py: add in_review to PICKUPS; accounted, not work, never attention; 'pulls_checked' false on a row or list means the pull read was skipped: treat as today's skipped handling, do not assume in review
- skills/dispatch/scripts/test_go_state.py
- skills/dispatch/go-queue.md: pickup list and Final check name in_review (the pull request is the ask; launch nothing, add no hold)
- skills/dispatch/SKILL.md wake checklist step 3: add in_review to the pickup names
- capacity --json excluded gains integer in_review: check launch.py and go-state for any strict reading of 'excluded'

## Leaves alone
launch.py start still requires unclaimed. docket stalled handling (shape unchanged). ~/.claude/hooks/stalled-go.py (dotfiles'; it reads stalled, not pickups).

## How to check
- Tests, failing first: a queue row with pickup in_review gives no error, no attention, board not work because of it; pulls_checked false is not treated as in review; existing tests unchanged.
- Against the docket-m2k build binary in a scratch store if t1fx provides one; otherwise its help text, stated as such.
- unittest discover and scripts/check.py pass.

## Risk or cost
Must merge before docket-m2k is installed. Merged early it is harmless: today's docket never emits the value.

## Visual change
No

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
