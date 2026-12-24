---
id: sk-xr6.15
title: "loop_record.py runner lines: watch, agent and result"
type: task
status: closed
priority: 0
parent: sk-xr6
blocked_by: ["sk-xr6.13"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-20
close_reason: "Merged in PR #272: dispatch records runner facts as Runner lines and tally counts watch agreement."
stage: "end"
---

## For you
Facts only the runner has (what its table would have done, which agent it started, what came back) go into the build's loop.md as Runner lines.

## Why now
Owner approved the runner breakdown (sk-q-d34936e7a75664a4, 2026-12-19) at P0: factory work ranks first. Phase W counts agreement from watch lines (decision 29).

## Touches
skills dispatch loop_record.py (runner subcommand, parsing, tally) and its tests.

## Leaves alone
Build PRs (loop.md never rides them); the runner.

## How to check
Tests: each kind writes under the loop lock and parses back with its fields (decision 23); older records still parse; tally reads them.

## Risk or cost
Small.

## Visual change
No

## Details
Spec: docs/specs/factory-runner.md in the skills repo (merged in PR 234), with its pack factory-runner.design.md, decision 23. Interfaces: produces the Runner line format, consumed by the foreman watch ticket.
