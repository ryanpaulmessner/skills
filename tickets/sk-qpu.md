---
id: sk-qpu
title: "Prepare Go tickets while they wait for a slot, so ready only needs start"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: ["sk-sj4"]
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR #262"
stage: "end"
---

## For you
Approved skills tickets start building as soon as a slot frees, instead of losing the slot to another repo while the coordinator prepares them.

## Why now
Coordinator loop friction, 2026-12-19: five times this afternoon (sk-fs1, sk-4ue, sk-ujc, sk-oc9, sk-i4k.7), docket's `ready` arrived with a free slot, the coordinator ran `launch.py go` (brief fills, worktree, about a minute), and another repo's build took the slot before `start`. Each needed a second ready notice. sk-sj4 (held on docket-nwi.13) fixes slot counting in docket; this is the skills-side half: do the slow part before the slot opens.

## Touches
- skills/dispatch/launch.md and go-queue.md: for a Go ticket that waits for a slot, write its fills and run `launch.py go` right away (it prepares and stops at "limit reached"); on `ready`, run only `launch.py start`.
- launch.py, if needed: make that flow explicit (for example `go --prepare-only`), with a test.

## Leaves alone
docket's slot counting (sk-sj4, docket-nwi.13), build limits.

## How to check
A Go ticket waiting for a slot has its brief and worktree ready; on `ready`, `launch.py start` alone starts it. The dispatch suites pass on both Pythons.

## Risk or cost
Low. A prepared worktree waits longer before use; main may move, which `publish` already merges.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
