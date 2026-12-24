---
id: sk-4wr.5
title: "Record owner instructions as notes and recover missed wakes"
type: feature
status: closed
priority: 2
parent: sk-4wr
blocked_by: ["sk-4wr.1","sk-4wr.2"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-16
close_reason: "PR 126 merged: instruct.py records owner instructions and outcomes as ticket notes following the handoff model; go-state lists pending instructions; launch and closeout refuse under a pending stop. 353 tests pass. Real interrupt and real chat use belong to the trial (sk-4wr.8)."
---

## For you
What you tell chat reaches the coordinator as a ticket or a note with an id; chat can tell you "recorded", "seen" or "done". "Stop that build" works while a gate is running.

## Why now
You chose the split on 2026-12-15 (sk-q-e3cbe037e7ad771e): a chat session plus a coordinator loop, one pair per repo, tried in skills first. The design is builds/sk-rep/plan.md.

## Touches
Instruction notes with ids and outcomes in the loop record; a local watcher that wakes the other role with repo and record id; reconciliation on restart and on a timer; the stop path (block the round, verify the target, interrupt, record a hold).

## Leaves alone
Docket notices as they are. Chat never interrupts a build itself.

## How to check
Tests: a missed wake is picked up at the next reconcile; a stop during a gate stops the matching build and no other; two matching builds produce one clarifying question and no interrupt.

## Risk or cost
Medium. Stop races a remote action already submitted: report what happened and block the next action.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
- 2026-12-15 user: From the sk-4wr.1 model (skills/dispatch/scripts/handoff_model.py, PR 116): build to its table, not the coarser one in builds/sk-rep/plan.md. Attempt, submission and verification are separate points; stop and the approved head are rechecked at submission; a crash goes to Paused and only a lookup can requeue or finish it; the safety scan runs the same checks as a wake; both roles check-and-file an ask under one lock.
- 2026-12-16 user: Blocked on sk-4wr.2 (coordinator filing mistake corrected 2026-12-16): instruction notes and wakes need the chat session and its address lookup from sk-4wr.2.
