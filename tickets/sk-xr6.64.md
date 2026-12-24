---
id: sk-xr6.64
title: "A recovery result cannot resume at the two new design-question states"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: sk-xr6.50
labels: []
created: 2026-12-21
closed: 2026-12-21
close_reason: "Merged in PR 316: recovery results resume at the design-question states"
stage: "end"
---

## For you
A recovery agent can tell the factory runner to resume a build that was writing or filing its design question. Today `validate_result.py recovery` rejects `resume_at` values `writing_design_question` and `filing_design_question`, because its list of runner states is written out by hand and sk-xr6.50 added those two states to the runner table only.

## How to check
- `validate_result.py recovery` accepts a resume result naming each of the two states (CLI test); it still refuses a name that is not a runner state.
- The validator's state list is derived from `factory/factory.yaml` x-runner, or a test fails when the two differ, so the next new state cannot be missed.
- Found by the sk-xr6.59 build on 2026-12-21 with a CLI run for `filing_design_question`.

## Visual change
No
