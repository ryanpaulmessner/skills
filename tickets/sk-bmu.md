---
id: sk-bmu
title: "Gate once per change: reuse the build's passing gate, rerun only after a failure"
type: task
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
close_reason: "Merged in PR 159: build records its gate once; publish and approved reuse the pass; base move alone no regate; 470 tests pass."
---

## For you
Owner, in docket chat 2026-12-17 (relayed by the docket coordinator t1fx, docket-dd0):
> let's lighten the CI load on docket ... we should only re-run checks when they fail, not just as a matter of course

The gate runs once per change, in the build session. Publish and approve stop rerunning it.

## Why now
closeout.py publish reruns the gates at publish, and approved/regate rerun them when main moves. Each rerun is load the owner does not want.

## Touches
skills/dispatch/scripts/closeout.py (publish, approved, regate) and its tests; builds/<ticket>/gates.json as the record of a passing gate per head; dispatch SKILL.md close-out lines that say the coordinator reruns the gate.

## Leaves alone
The gate commands themselves; the owner's Approve at the pinned head; the merge guard.

## How to check
Tests with fake gates: publish and approved accept a passing gate record for the current head without running gates; a base move alone does not force a regate; a rerun happens after a failed gate, a resolved merge conflict (new head), or a failed merge. A head with no passing record still runs the gate.

## Risk or cost
A record for the wrong head would let an untested change publish: key the record on the full head SHA and refuse when it does not match.

## Visual change
No

## Notes
Docket's side is docket-dd0.
- 2026-12-17 docket: Backlog: Created without an approved epic
