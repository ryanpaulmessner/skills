---
id: sk-yrv
title: "go-queue starts exactly docket's grants"
type: task
status: closed
priority: 2
parent: null
blocked_by: ["sk-sj4"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-20
close_reason: "Merged in PR #277: coordinators start exactly docket's grants (go-state --grants), with the 10-minute lapse and pause documented and no slot holds."
stage: "end"
---

## For you
Coordinators start what docket grants them, on a grant notice or their own read. There are no slot holds, and a lapsed grant is explained.

## Why now
docket build-slot spec (epic docket-nwi), proposal S2 in the docket repo's builds/docket-nwi/evidence/tickets-draft.md. Follows sk-sj4.

## Touches
skills/dispatch/go-queue.md, launch.md and SKILL.md text; go-state.py and the stop-hook tests read `granted` instead of `next`/`remaining` arithmetic; drop the capacity-condition holds for design rounds (docket shows them as waiting for a slot).

## Leaves alone
Docket.

## How to check
- The docs name the grant, the 10-minute lapse and the pause. No text tells a coordinator to file a slot hold or use `remaining`.
- go-state and the stop-hook tests read `granted`.
- The dispatch gates pass.

## Risk or cost
Low to medium: coordinator behaviour in every repo.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
