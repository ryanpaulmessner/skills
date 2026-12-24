---
id: sk-cj7
title: "closeout.py publish: save the full log of a failed gate and print its path and the failing tests"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-16
close_reason: "PR 117 merged: failed publish gates write builds/<ticket>/gate-fail-<n>.log and print the path and failing tests; logs stay out of records pull requests."
---

## For you
When a publish gate fails, the coordinator sees which tests failed and where the full output is saved, so a failure that passes on rerun is still on record.

## Why now
2026-12-15, reported by the docket coordinator (t1fx): three publish gates failed once under load and passed on rerun, and the failing test was never recorded because publish shows only the end of the output. In closeout.py the gate step runs each command with captured output and no log file (`gates`, line 341; `run`, line 53), so what survives is whatever the error line carries.

## Touches
skills/dispatch/scripts/closeout.py (`gates`) and its tests. On a failed gate: write the whole stdout and stderr, the command, the exit code, the tip and the time to a file beside the build records (for example builds/<ticket>/gate-fail-<n>.log, never overwriting an earlier one), print that path, and print the failing test names it can recognise (unittest FAIL:/ERROR: lines, cargo test "test ... FAILED", ExUnit numbered failures); when it recognises none, print the last lines as today.

## Leaves alone
Passing gates (no log kept), the order of publish steps, retry rules, the gate commands themselves.

## How to check
Tests with a failing fake gate: the log file exists with the full output, the refusal names the path and the failing test, a second failure writes a second file, a passing gate writes nothing. Then in a scratch repo, publish with a gate that fails one unittest and read the printed lines.

## Risk or cost
Small. Log files are untracked until a records pull request picks them up; gate output can hold local paths, so they stay out of commits unless the coordinator adds them.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
