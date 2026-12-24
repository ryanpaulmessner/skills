---
id: sk-xr6.59
title: "Typed owner facts for the runner: an abandonment it can trust, and what a recovery's owner result waits on"
type: task
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: sk-xr6.48
labels: []
created: 2026-12-21
closed: 2026-12-21
close_reason: "Merged in PR 304 at 7a28391: a recovery owner result requires waits_on naming a docket question or step; rows 38 and 39 say what the runner verifies; row 34 follow-up is sk-xr6.65 on docket-nwi.40; seven gates passed at the published head."
stage: "end"
---

## For you
The factory runner can tell from a record, not from free text, that you abandoned a build, and can tell which question or step a recovery agent handed to you. Today row 34 (abandoned) has no trusted fact to fire on, and when a recovery agent's result is 'owner', row 39 cannot tell when that hold has cleared because the result names no question or step.

## Why now
Foreman keeps rows 34 and 38 to 39 switched off or partial until these exist; sk-xr6.46 and sk-xr6.48 delivered the commands and left these two facts as follow-up.

## Touches
- A typed owner abandonment record (producer and the reader the runner uses), probably beside instruction kinds in `instruct.py` and `go-state.py`.
- The recovery result format in `validate_result.py` and `factory/workers/recovery`: an `owner` result carries the question or step ID it filed.
- Rows 34, 38 and 39 in `factory/factory.yaml` and `docs/specs/factory-runner.md`.

## Leaves alone
- docket's instruction storage unless the build reports it must change; `closeout.py retire`; the coordinator's own handling of abandonment.

## How to check
- CLI tests: an abandonment recorded the new way is listed with its own kind; free text that merely says 'abandon' is not.
- `validate_result.py recovery` refuses an `owner` result with no question or step ID and accepts one with it; verdict and answerer formats unchanged.
- `check_factory`, the stage-log check and mutants pass.

## Risk or cost
Low. If recording an abandonment needs a docket change, the build stops and reports it.

## Visual change
No
