---
id: sk-4x9
title: "Merge queue: order by docket approved_at, not the receipt file"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-17
close_reason: "PR 147 merged the verdict-shape fix (approved accepts optional approved_at, refuses other keys); PR 148 merged the queue switch: order and recheck by docket approved_at, receipt reader removed. 440 tests pass."
---

## For you
The merge queue orders approved pull requests by docket's own approval time instead of reading docket's private approval receipt.

docket-qd0 (docket pull request 293, merged 2026-12-17) adds `approved_at` (RFC 3339 UTC with Z, or null) to `docket pull show --json`. sk-3bm's `merge_queue.approval_time` reads `.git/docket/approvals/<owner>/<repo>/<number>/<head>.json` because the field did not exist. Switch it to `approved_at` from the same live verdict the queue already reads, refuse a null or malformed value, and delete the receipt reader. Requires the docket with docket-qd0 installed on the machine (on 2026-12-17 this machine's `docket pull show` did not print the field yet).

## How to check
With the fake docket printing `approved_at`: two approvals one nanosecond apart order correctly; null refuses the queue; no file under `.git/docket/approvals` is read (the receipt fixture removed and the tests still pass).

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
- 2026-12-17 user: docket-qd0 is installed on this machine (2026-12-17): docket pull show --json prints approved_at; null for merged or unapproved. Ready to build once it has the owner's Go.
