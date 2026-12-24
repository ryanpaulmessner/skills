---
id: sk-4wr.7
title: "Run close-out without blocking: gates, merge check and install in scripts"
type: feature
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
close_reason: "PR 122 merged: publish writes gates.json bound to base and tip; approved checks it, GitHub checks and the approved head and prints the --repo pinned command; regate re-proves a moved base on a trial merge without changing the head; install runs a declared command after merge. 324 tests pass on 3.9 and current Python."
---

## For you
Gates and installs run in the background and their results are saved against the base and tip they ran on; review stays with the coordinator.

## Why now
You chose the split on 2026-12-15 (sk-q-e3cbe037e7ad771e): a chat session plus a coordinator loop, one pair per repo, tried in skills first. The design is builds/sk-rep/plan.md.

## Touches
closeout.py: the full repo and ticket gate list on the combined tree, results bound to base and tip, a scripted fresh check of repo, base, checks, head and approval before the pinned merge, a declared install and smoke check after the merge. The coordinator still runs the pinned merge itself through the guard.

## Leaves alone
The approval rule: one Approve covers one commit; never --auto.

## How to check
Tests: a moved base or tip invalidates saved gate results; a failed gate stops publication; an install failure leaves the ticket open with its evidence and never re-merges.

## Risk or cost
Medium. Builds on sk-cj7 (failed gate logs).

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
- 2026-12-15 user: From the sk-4wr.1 model (skills/dispatch/scripts/handoff_model.py, PR 116): build to its table, not the coarser one in builds/sk-rep/plan.md. Attempt, submission and verification are separate points; stop and the approved head are rechecked at submission; a crash goes to Paused and only a lookup can requeue or finish it; the safety scan runs the same checks as a wake; both roles check-and-file an ask under one lock.
