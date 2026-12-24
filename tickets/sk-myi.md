---
id: sk-myi
title: "Measure and cut the time builds wait on the coordinator and the owner"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 217: build wait time split recorded"
stage: "end"
---

## For you
Less of a build's life is spent waiting for a coordinator to read a report or for an owner answer.

## Why now
The Pi build baseline (notes/2026-12-19-research-pi-build-baseline.md) found that waiting on the coordinator or owner is 44% of wall time in older builds. Map sk-52z, owner answer sk-q-4792c6ab98413bd1 point 1: fix elsewhere.

## Touches
- Split that wait into coordinator time (report to review, review to publish, publish queue behind gates and locks, base-moved republishes) and owner time (questions, Approve), using stage logs from factory builds.
- Propose cuts, for example:
  - publish not stopping when main moves mid-gate (it did three times on 2026-12-19)
  - reviews started on the report message
  - batching approvals

## Leaves alone
Owner decisions themselves.

## How to check
A research note with the split and medians, and the proposed changes as tickets.

## Risk or cost
Reading only.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
