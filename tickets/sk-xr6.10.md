---
id: sk-xr6.10
title: "factory_step: one failed stage-log write silences the rest of the build's log"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 218: a failed stage-log write loses only that entry; immediate warning on failure; stage-log checker reports no rule breaks"
stage: "end"
---

## For you
A failed stage-log write loses only that entry. Later procedures still log, and the printed recovery command covers every stage that was skipped.

## Why now
verify-factory-stage-log model check (sk-xr6.6), Finding C: factory_step stops at the first failed write and prints a command for that one stage. After that, every later procedure finds no FACTORY_STEPS row and logs nothing, and the ticket's next prepare logs an off-graph step such as select -> select.

## Touches
launch.py factory_step and _log_failed: print the commands for every remaining stage, or let later procedures recover from the last logged stage. Pick one and say why. Update known-findings.txt when the OneFault lines go GONE.

## Leaves alone
Phase 1's rule that logging never refuses a procedure.

## How to check
check.py reports the OneFault findings GONE; a test fails one write mid-procedure and shows the rest are still logged or printed.

## Risk or cost
Low.

## Visual change
No

## Notes
- 2026-12-19 user: sk-xr6.9 adds one more OneFault known finding: 'OneFault | FixRoundTracked | build is fixing | log says build' (a failed write during publish visible leaves try-it; a round logs try-it -> build). Fixing C should make it GONE too.
