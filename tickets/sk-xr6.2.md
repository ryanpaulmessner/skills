---
id: sk-xr6.2
title: "Stage log in the loop record, with off-graph marks and a bar tally"
type: task
status: closed
priority: 2
parent: sk-xr6
blocked_by: ["sk-xr6.1"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 191: loop_record.py stage/event/tally write an append-only stage log from the factory graph, mark off-graph steps, set the docket stage, and tally toward the 10-build bar; sk-xr6.4 wires it in."
---

## For you
The coordinator records every stage change in the build's loop record (time, from, to, reason, evidence, foreman address), sets the docket stage, marks a step the factory doesn't allow as off-graph, and logs fallback, recovery and holds as events. A tally reports builds toward the 10-build phase-1 bar.

## Why now
Phase 1 of the approved factory spec (sk-q-513162cfe0b2273f, breakdown sk-q-9336feedabb90a82). Spec: docs/specs/factory.md (pack: docs/specs/factory.design.md).

## Touches
The loop record script and its tests, the docket stage call, a tally command.

## Leaves alone
Docket's code and ticket format; the build terminal states in dispatch.

## How to check
Loop record tests cover an allowed change, an off-graph change and an event; the docket stage matches the last logged stage; the tally counts whole-flow builds, off-graph steps and the last 5 clean.

## Risk or cost
Medium: every build writes through it once ticket 4 lands; the log must stay append-only.

## Visual change
No

## Details
Decisions 3, 6, 13, 14, 18 of the spec. The log is published by close-out's records pull request, never pushed into the build's own pull request.
