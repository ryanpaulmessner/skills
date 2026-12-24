---
id: sk-52z.4
title: "Compaction and routing in Pi builds: keep, change or drop?"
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
close_reason: "Report builds/sk-52z.4/report.md (PR https://github.com/rpmessner/skills/pull/211). Drop pi-jev-compaction (never runs without a key; compaction hit 7 of ~360 builds) and pi-jev-route (0 routes ever); pi-jev's keyless jev_find_skill wasted 314 turns. Keep Pi's built-in compaction at its defaults. No comparison run needed."
---

## For you
A decision on pi-jev-compaction and pi-jev-route for builds, based on what they do to speed and quality.

## Why now
Map: sk-52z (Pi build-session setup, aimed at build speed). Destination grilling: owner answer sk-q-29490b1c04068cf4.

## Touches
- How often builds compact, what is lost, and whether reports or fix rounds suffer (for example, sk-sij-era builds that ran out of context).
- What routing changes per turn.
- Compare with Pi defaults.

## Leaves alone
Changing settings.

## How to check
A research note with evidence from session logs and a recommendation.

## Risk or cost
Reading only. Any comparison run is named with its quota first.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: In progress in the map session (skills owner-chat t2km) with research subagents, per owner answer sk-q-4e73e35da45c5333; not a dispatch build, so docket check's 'claimed, nothing running' is expected.
