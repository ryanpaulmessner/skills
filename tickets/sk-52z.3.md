---
id: sk-52z.3
title: "What should a Pi build's starting context hold: skills, extensions, brief?"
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
close_reason: "Report builds/sk-52z.3/report.md (PR https://github.com/rpmessner/skills/pull/211). A build starts with ~77k characters of fixed prompt; pi-subagents and the skill list are 61% and builds use neither. Proposes --no-skills plus --skill per briefed skill, scoping the flow line to coordinators, and replacing 'read hc --skill' with the forms builds need. A seconds-scale lever. Side tickets: sk-o6g, sk-wd5."
---

## For you
The smallest starting context that keeps build quality.

## Why now
Map: sk-52z (Pi build-session setup, aimed at build speed). Destination grilling: owner answer sk-q-29490b1c04068cf4.

## Touches
- Measure today's starting context: skill descriptions (always-on budget), AGENTS.md and CLAUDE.md chain, extension prompts, and the brief template.
- Identify what a build never uses.
- Propose a trimmed set, and how a build would load the rest on demand.

## Leaves alone
Editing skills or the brief template; that's for the spec.

## How to check
A research note with token counts per source and the proposed set.

## Risk or cost
Reading only.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: In progress in the map session (skills owner-chat t2km) with research subagents, per owner answer sk-q-4e73e35da45c5333; not a dispatch build, so docket check's 'claimed, nothing running' is expected.
