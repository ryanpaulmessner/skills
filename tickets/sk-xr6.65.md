---
id: sk-xr6.65
title: "Runner row 34 fires on docket's typed owner abandonment"
type: task
status: closed
priority: 2
parent: sk-xr6
blocked_by: ["docket-nwi.40"]
related: []
supersedes: []
discovered_from: sk-xr6.59
labels: []
created: 2026-12-21
closed: 2026-12-23
close_reason: "Merged in PR 342 at f842e27; regated and approved at 01559c7"
stage: "end"
---

## For you
When you abandon a build through docket's typed abandonment instruction, the factory runner sees it as its own instruction kind and row 34 can retire the build. Today row 34 has no trusted fact to fire on, and nothing is inferred from free text.

## Why now
It is the last runner row from foreman's fm-0v5.9 report with no input; it cannot start until docket-nwi.40 ships the record.

## Touches
- `instruct.py` and `go-state.py`: a new instruction kind read from docket's typed record.
- Row 34 in `factory/factory.yaml` and `docs/specs/factory-runner.md`: the event's source and guard (matching ticket and current build, not already handled).

## Leaves alone
- `closeout.py retire --keep REASON --abandon` (sk-xr6.46), docket, the coordinator's own abandonment steps.

## How to check
- CLI test: a typed abandonment for the current build is listed with its own kind; one for an earlier build of the ticket, or free text saying abandon, is not.
- `check_factory`, the stage-log check and mutants pass.

## Risk or cost
Low; waits on docket-nwi.40.

## Visual change
No
