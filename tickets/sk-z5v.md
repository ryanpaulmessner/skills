---
id: sk-z5v
title: "Wake the coordinator when a limit, hold or question it waits on clears"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: ["sk-h18","sk-nz8"]
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 180: recheck.py wakes a coordinator once when held or waiting Go work clears; running it as a service is dotfiles dot-n2g."
kind: break_fix
---

## For you
Approved work starts again on its own after whatever it was waiting on clears: a model's usage limit resets, a coordinator hold is released, or a question is answered. Today nothing happens until something else wakes the coordinator.

## Why now
2026-12-18, from the owner on work_mac's owner chat (relayed by docket's coordinator t2j6; full report with work_mac/t19): approved work isn't picked up after a model limit, a cleared hold, a sent-back PR or an answered harness question. The coordinator only acts when woken. docket's half is docket-e65: recheckable coordinator holds aren't shown as waiting on the owner, a send-back wakes the coordinator, and stalled reports usage-limit stops.

## Touches
- A recheck that doesn't depend on a docket notice: a timer (for example a Herdr/hc wake or a scheduled `hc send` to the coordinator) or a turn-end hook (`stalled-go.py`) that runs `go-state.py`. When `ready_to_resume` (limit holds whose mark cleared), `stale_holds` or `unclaimed` rows appear, it wakes the coordinator with one line naming them.
- `skills/dispatch/SKILL.md` **Wake-ups**: the line it sends, and the action (follow **Go queue**).
- `launch.py hold-limit` holds (sk-h18) already carry the reset time. Use it to schedule the recheck instead of polling blind.

## Leaves alone
docket's own wakes (docket-e65, docket-1i9).

## How to check
With fakes: a limit hold whose mark expires produces exactly one wake line naming the ticket, and none while the mark holds. Live: hold a ticket with `hold-limit … --until <two minutes from now>` and the coordinator is woken after it passes.

## Risk or cost
Low to medium. A timer adds wakes; keep it to one line per change in state, never repeated.

## Visual change
No

## Notes
- 2026-12-18 docket: Backlog: Created without an approved epic
