---
id: sk-4wr.4
title: "Prevent duplicate asks across the two roles"
type: task
status: closed
priority: 2
parent: sk-4wr
blocked_by: ["sk-4wr.1"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-16
close_reason: "PR 119 merged: ask.py files an owner question or step under one lock, or reuses the open ask; closeout retire uses the same check. 322 tests pass on 3.9 and current Python."
---

## For you
When chat and coordinator both need the same decision, you are asked once.

## Why now
You chose the split on 2026-12-15 (sk-q-e3cbe037e7ad771e): a chat session plus a coordinator loop, one pair per repo, tried in skills first. The design is builds/sk-rep/plan.md.

## Touches
One checkout lock around "check open questions, steps and pulls for the ticket, then file", used by both roles; a reservation for a pull request before it is posted.

## Leaves alone
What counts as an ask (one question, one step or one open pull request).

## How to check
A test files the same decision from both roles at once and one record results; an uncertain write is looked up before any retry.

## Risk or cost
Small. The lock is never held through review, network waits or gates.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
- 2026-12-15 user: From the sk-4wr.1 model (skills/dispatch/scripts/handoff_model.py, PR 116): build to its table, not the coarser one in builds/sk-rep/plan.md. Attempt, submission and verification are separate points; stop and the approved head are rechecked at submission; a crash goes to Paused and only a lookup can requeue or finish it; the safety scan runs the same checks as a wake; both roles check-and-file an ask under one lock.
