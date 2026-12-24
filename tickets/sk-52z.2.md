---
id: sk-52z.2
title: "What does each loaded Pi extension, package and skill cost a build, and what does it give?"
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
close_reason: "Report builds/sk-52z.2/report.md (PR https://github.com/rpmessner/skills/pull/211). Startup cost is noise (~0.25 s). Real costs: pi-subagents ~6k tokens per request, never called; keyless jev packages cause hundreds of no-op turns. Recommends removing pi-subagents and the jev packages except lens (A/B test), excluding Omarchy and superwhisper skills, keeping the Omarchy extension and house-guard, and deleting the stray pi-web-search."
---

## For you
A keep-or-remove case for everything Pi loads into a build.

## Why now
Map: sk-52z (Pi build-session setup, aimed at build speed). Destination grilling: owner answer sk-q-29490b1c04068cf4. Everything installed is a removal candidate: the Omarchy extension and six Omarchy skills loaded into every Pi build, pi-subagents 0.69.0 (typebox warning), the five jev packages (pi-jev, -eye, -compaction, -lens, -route), house-guard (stays: safety), and pi-web-search (in the npm folder, not listed).

## Touches
For each item:
- what it does in a build
- its startup time and context tokens
- whether any build used it (from session logs)
- what breaks without it

## Leaves alone
Uninstalling anything. house-guard is not a candidate.

## How to check
A research note with a table per item: cost, use, removal risk, and a recommendation.

## Risk or cost
Reading only.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: In progress in the map session (skills owner-chat t2km) with research subagents, per owner answer sk-q-4e73e35da45c5333; not a dispatch build, so docket check's 'claimed, nothing running' is expected.
