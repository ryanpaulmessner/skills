---
id: sk-xr6.37
title: "loop_record tally reports the four phase-W measures foreman computes today"
type: task
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-20
close_reason: "Merged in PR #283: tally reports followed builds, the agreed streak, review timing and last-five event counts (phase_w JSON)."
stage: "end"
---

## For you
One tally answers whether the factory runner is ready to take over: how many builds it followed end to end, how long it has gone without a disagreement, whether review timing holds, and how often recent builds needed recovery. Foreman doesn't keep a second copy of the arithmetic.

## Why now
2026-12-20, foreman coordinator, from fm-0v5.6 (the phase W watcher). loop_record.py tally (sk-xr6.15) reports phase-1 flow and aggregate watch agreement, but not:
1. builds followed from select to end;
2. the streak of agreed builds, reset by a disagreement;
3. review timing for acceptance 14: the review entry has its own time, with no exit in the same second;
4. recovery, fallback and hold counts over the last 5 watched builds.
Foreman computes these from the Runner lines for now. Details: foreman's builds/fm-0v5.6/report.md.

## Touches
skills/dispatch/scripts/loop_record.py tally, plus its CLI output and JSON, and test_loop_record.py. Read the definitions from foreman's report and from docs/specs/factory-runner.md (phase W decisions); quote them in the code.

## Leaves alone
The Runner line format (decision 23), and foreman's watcher.

## How to check
Fixture loop records with known Runner and stage lines give the four numbers by hand, and tally prints the same. Old records without Runner lines tally as before. Then foreman can drop its own copy: tell foreman's coordinator when it merges.

## Risk or cost
Small.

## Visual change
No
