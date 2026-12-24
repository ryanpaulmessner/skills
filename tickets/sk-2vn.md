---
id: sk-2vn
title: "closeout queue: one records_only PR aborts the whole merge queue"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: sk-98x
labels: []
created: 2026-12-19
closed: 2026-12-20
close_reason: "Merged in PR #276: queue and hand-over skip a records-only PR with its approved --pull path instead of aborting the queue."
stage: "end"
---

## For you
A records-only pull request in the merge queue no longer stops every other queued merge.

## Why now
Found by sk-98x: `closeout.py queue` (with or without --gate) aborts the whole run when any candidate gets a `records_only` verdict, because require_approval refuses it and queue tolerates only missing and stale. `hand-over` refuses it too. test_hand_over_and_queue_refuse_records_only pins today's behaviour.

## Touches
skills/dispatch/scripts/closeout.py queue (and hand-over): skip a records_only candidate with a line saying to merge it with `approved --pull`, or merge it in the queue. Decide which in the build, with a test, and update that test.

## Leaves alone
The owner_approved path and the merge guard's acceptance rule.

## How to check
A queue with one records_only PR and one owner-approved PR merges the approved one and reports the records PR. verify-merge-approval passes. The suites pass on both Pythons.

## Risk or cost
Medium: queue merges PRs; run verify-merge-approval.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
