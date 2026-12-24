---
id: sk-h4m
title: "Concurrent publish fails while another carries closed tickets"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-17
closed: 2026-12-17
close_reason: "PR 149 merged: a publish that finds the closed-tickets reservation held carries none that time and continues; the carrier removes only the ids it carried after push, keeping ids queued meanwhile. 440 tests pass."
---

## For you
Two coordinators can publish at the same time. Today the second publish fails whenever the first one is carrying closed tickets.

On 2026-12-17 sk-4x9's publish carried sk-3bm (from `.git/dispatch-closed`) and, as sk-3bm designed, reserved the closed list through its gates and push (several minutes). sk-s2a's publish, started meanwhile, failed at its documents step: "closed tickets lock busy after 5s; retry", and had to be rerun after sk-4x9's finished. With several initiative coordinators this will happen often.

Fix in `closeout.py` (`pending_tickets` / `lock_closed`): when the closed list is reserved by another publish, carry no closed tickets this time and continue (print one line saying they ride with a later publish), instead of failing. Only the reserving publish removes ids from the list, so nothing is lost or carried twice. Keep the Git lock behaviour sk-3bm added.

## How to check
In a scratch repo with two branches and one queued closed ticket: start two publishes together; both open pull requests; exactly one carries the closed ticket; the other prints the "later publish" line; the queue file ends empty only after the carrying publish pushed.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
