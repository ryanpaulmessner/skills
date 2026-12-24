---
id: sk-52z.1
title: "Baseline: where does a Pi build's time go, launch to accepted report?"
type: decision
status: closed
priority: 2
parent: sk-52z
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["wayfinder:research"]
created: 2026-12-19
closed: 2026-12-19
close_reason: "Note notes/2026-12-19-research-pi-build-baseline.md (PR https://github.com/rpmessner/skills/pull/211). Median launch-to-accepted 49 min; gates 60% and the shared gate lock 23% of recent build time; startup under 1%. Owner answered sk-q-4792c6ab98413bd1: rescope speed work to gates and waits (sk-f6d, sk-myi, docket-ngi) and skip re-runs."
---

## For you
A measured baseline of build speed that every later change is compared with.

## Why now
Map: sk-52z (Pi build-session setup, aimed at build speed). Destination grilling: owner answer sk-q-29490b1c04068cf4. Speed is the median launch-to-accepted-report time on a fixed set of re-run briefs, with fix rounds counted alongside.

## Touches
- Pick the fixed set of re-run briefs (from past builds in builds/*/brief.md) and say why they're representative.
- Measure each phase: startup, context loading, model turns, test gates, lock waits, idle time.
- Sources: loop.md stage logs, Herdr terminal timestamps, gates.json, Pi session logs.
- Record the method so the after-run repeats it exactly.

## Leaves alone
Changing any setting. Gates and lock waits are measured here and fixed elsewhere.

## How to check
A dated research note (docket doc path note research <slug>) with the brief set, the method, and per-phase medians and spreads.

## Risk or cost
Re-runs spend model quota. Name the account and the count before running.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: In progress in the map session (skills owner-chat t2km) with research subagents, per owner answer sk-q-4e73e35da45c5333; not a dispatch build, so docket check's 'claimed, nothing running' is expected.
