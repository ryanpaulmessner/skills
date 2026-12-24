---
id: sk-xr6.17
title: "retire logs a second, off-graph start→end row in docket builds"
type: bug
status: closed
priority: 1
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR #252"
stage: "end"
---

## For you
A retired build's stage log ends with exactly one close-out → end row. Today five docket builds also carry an off-graph start → end row, logged in the same second, which the runner's watch phase would read as a step the factory does not have.

## Why now
Found 2026-12-19 while reading docket-nwi.13's loop.md for sk-0kq.8. The same pair appears in docket-to0, docket-nwi.21, docket-p9m.8 and docket-n36, and in no skills build. Phase 2 counts off-graph steps (spec Evidence: 0 of 687 rows), so these break that count.

## Touches
skills/dispatch/scripts/closeout.py retire (the second record_stage call: likely the end move logged twice, the second time from 'end' read as 'start'), loop_record.py (record_stage from end to end), tests.

## Leaves alone
Existing loop.md rows (history stays as written); docket.

## How to check
Reproduce in a test with docket's retire path (find what differs from skills: work branch, --also, records queue). After the fix, retire writes one close-out → end row; a second retire of an ended build writes nothing or refuses; tally reports 0 off-graph for a fresh retire.

## Risk or cost
Small.

## Visual change
No
