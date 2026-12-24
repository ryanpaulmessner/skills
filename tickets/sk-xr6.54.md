---
id: sk-xr6.54
title: "A runner crash during approved leaves no record that the approval was attempted"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-21
closed: 2026-12-21
close_reason: "Merged in PR 321: approved marks its attempt before checking"
stage: "end"
---

## For you
If the factory runner dies while it is running the approval check that leads to a merge, it can tell afterwards that it had started. It does not run the step again blind, and it does not treat the build as never approved.

## Why now
2026-12-21, foreman coordinator, from the fm-0v5.9 build report (~/dev/utils/foreman/builds/fm-0v5.9/report.md, 'Unavailable effects, guards and remaining work', last item). A lost approval or merge reply, and a restart after the integrate stage is logged, are covered. A crash during closeout.py approved before that receipt is not: it cannot be told apart from an approval never attempted. The report says not to deploy assuming this window is covered.

## Touches
skills/dispatch/scripts/closeout.py approved: a durable attempt marker tied to the pull request and head, written before the step that may act and cleared or superseded by the integrate row. skills/dispatch/scripts/loop_record.py if the marker is a loop line. docs/specs/factory-runner.md: the row that runs approved reads the marker on restart and holds when it finds an attempt with no receipt. Tests. The verify-merge-approval check and mutants.

## Leaves alone
require_approval and the merge guard. What approved prints.

## How to check
A CLI test with real git and fake gh and docket: approved killed after the marker and before the integrate row leaves a marker naming the pull and head; the next approved reports the interrupted attempt and does not print a merge until it is inspected. An uninterrupted approved leaves no stale marker. The merge-approval and stage-log checks pass.

## Risk or cost
Medium: this is the step before a merge.

## Visual change
No
