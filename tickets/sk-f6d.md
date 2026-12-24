---
id: sk-f6d
title: "Cut skills build gate time: the dispatch suite runs twice at nice 19"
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
close_reason: "Merged in PR 213: gate timings recorded per command, module timeout, skills line moved to house.yaml"
stage: "end"
---

## For you
Skills builds spend less time in their test gates without losing the Python 3.9 check.

## Why now
The Pi build baseline (notes/2026-12-19-research-pi-build-baseline.md; map sk-52z, owner answer sk-q-4792c6ab98413bd1 point 1: fix elsewhere) found:
- Test gates take 60% of wall time in the newest builds, with a median gate of 30 min.
- Skills runs its 8-10 min unittest suite twice, under nice -n 19: once on the system Python and once on 3.9 through uv. About 8 other builds run alongside.

## Touches
Pick and measure, then say why:
- run the suites in parallel processes
- drop nice for gates, or nice only while other gates run
- run 3.9 once at publish instead of in every build gate
- split slow tests (subprocess-heavy launch and closeout tests)
- cache uv's 3.9 environment

The CLAUDE.md rule (3.9 minimum is checked) stays true.

## Leaves alone
What the tests check.

## How to check
- Before and after: the median gate time for the same commit, on a loaded machine.
- Both interpreters still run before merge.

## Risk or cost
Low to medium: every skills build's gates.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
