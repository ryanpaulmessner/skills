---
id: sk-ujc
title: "closeout publish: retry on a moved base instead of failing after its gates"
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
close_reason: "Merged in PR 227: publish merges a base that moved during its gates and reruns them once; conflicts, a second move and design builds still stop. Follow-ups: sk-nrl (mutant drift), sk-fbr (index lock)."
stage: "end"
---

## For you
A publish whose gates pass while main moves posts its PR anyway, instead of failing and making the coordinator rerun every gate.

## Why now
Research note sk-myi (notes/2026-12-19-research-build-wait-split.md, cuts 3 and 5): publish failed with 'base moved; sync and recapture' after its gates passed five times on 12-17 and 12-19 (sk-hsb x2, sk-xt9, sk-i4k.2, sk-sij). Each rerun repeated the full gates, 8 to 18 minutes each.

## Touches
skills/dispatch/scripts/closeout.py publish:
- When the base moved during gates, merge the new base. If the merge is clean and changes no file the branch touched, rerun only what the merge invalidates; if in doubt, rerun the gates once automatically. Then push, rather than exiting.
- A conflicted merge still stops with today's message.
- The gate record stays pinned to the head actually pushed, so the merge-approval guard is unaffected.
Run verify-merge-approval and verify-factory-stage-log before commit.

## Leaves alone
Gate commands, and the Approve rule.

## How to check
A test where main moves during gates: publish posts the PR with gates recorded at the pushed head, and doesn't exit with 'base moved'. A conflicting move still stops. Both verify skills pass, and the suites pass on both Pythons.

## Risk or cost
Medium: publish is shared by every repo, and the gate record feeds the merge guard.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
