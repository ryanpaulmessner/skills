---
id: sk-m9z
title: "Lesson: stalled-go flags a prepared ticket that is only waiting for a slot"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-19
closed: 2026-12-19
close_reason: "Routed to dotfiles as dot-y1m: the hook source is dotfiles agents/claude-hooks/stalled-go.py; its build will first find whether the flag comes from the hook, docket or go-state.py."
---

## For you
The stop hook stops flagging a ticket that's prepared and waiting in docket's slot queue, so the coordinator doesn't record a hold just to quiet it.

## Why now
On 2026-12-19, docket capacity read available with next [] for a while. Each '[docket] ready: <id>' notice (sk-3du, then sk-2vn) made stalled-go.py flag that ticket at turn end, though it was prepared and waiting_for_slot like the others. The coordinator held each one with condition:harness to satisfy the hook. That adds a hold to release later, and the queue order no longer matches docket's.

## Touches
~/.claude/hooks/stalled-go.py (dotfiles), or go-state.py's notion of stalled: a ticket whose pickup is waiting_for_slot and that has a prepared build (builds/<id>/brief.md with a launch record) is not stalled.

## Leaves alone
Docket's capacity and grant logic.

## How to check
A test where the ready notice names a waiting_for_slot prepared ticket and no grant exists: the hook passes.

## Risk or cost
Low.

## Visual change
No

## Notes
The hook lives in dotfiles; route there if the fix belongs in the hook.
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: Third case: sk-a8h, 2026-12-19, while a dotfiles grant held the free slot.
- 2026-12-19 user: Routed to dotfiles: the hook source is dotfiles agents/claude-hooks/stalled-go.py. Sent to dotfiles' coordinator 2026-12-19.
