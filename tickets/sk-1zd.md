---
id: sk-1zd
title: "Board check treats a Go ticket that docket accounts as blocked_by as accounted, not a hidden mark"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-15
close_reason: "Merged in pull request 103; 258 dispatch tests pass on the combined tree and check.py is clean."
---

## For you
A Go ticket that waits on another approved ticket stops being reported to you as a hidden mark on every wake-up; the coordinator mentions it only when its blocker is parked, missing or has no Go.

## Why now
Docket coordinator t1fx, 2026-12-15: docket-tsq (building) extends 'docket stalled --json' so tickets[].accounted = {kind: 'blocked_by', ticket: '<direct blocker>', reason: '<text>'} also covers a Go ticket blocked by an open Go blocker. A parked, missing or Go-less blocker stays 'stalled' with the root and why. Found from both sides: sk-h7n blocked by docket-9fj showed as stalled and could not be held. Nothing breaks when docket-tsq installs (go-state ignores accounted kinds it does not use), but go_outside_queue keeps listing such tickets and exits 3.

## Touches
- skills/dispatch/scripts/go-state.py: leave out of go_outside_queue a ticket whose stalled row is accounted blocked_by; keep it when the row is stalled (then include docket's root and why in the entry)
- skills/dispatch/scripts/test_go_state.py
- skills/dispatch/go-queue.md hidden-marks bullet: blocked by approved work needs no line to Ryan and no hold; a stalled root does

## Leaves alone
~/.claude/hooks/stalled-go.py (dotfiles'; it already reports only kind stalled). Deferred tickets with a Go mark: still listed.

## How to check
Tests, failing first: a blocked Go ticket accounted blocked_by is not in go_outside_queue and the exit is not 3 because of it; the same ticket accounted stalled is listed with the root and why; today's docket output (no row, or stalled) behaves as today.

## Risk or cost
If docket accounts a ticket as blocked_by wrongly, the coordinator no longer mentions it; docket's own stalled check is then the only place it shows.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
