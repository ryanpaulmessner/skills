---
id: sk-xr6.50
title: "Runner row 7 retires the design round before any design question is filed"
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
close_reason: "Merged in PR 297 at 41559fe: runner rows 7, 7a, 7b file the pictured design question before retiring the round; file-design-question.py; seven gates passed at the published head."
stage: "end"
---

## For you
When a design round is reviewed, the factory runner files the pictured question for you and only then retires the round. Today the row cannot run as written, and nothing files the question.

## Why now
2026-12-21, foreman coordinator, from the fm-0v5.10 build (runner row 7, design_review to design_pick). The row runs retire_design_round before start_design_question_writer. closeout.py check_retire refuses --design-round unless the design question is already open or answered (around lines 1437-1442), and the writer worker only drafts the pictured question; it does not file it. Foreman's build leaves row 7 failing closed.

## Touches
factory/factory.yaml x-runner row 7 and docs/specs/factory-runner.md: reorder the effects so the question is written and filed before the round is retired, and name the step that files it. Either the design question writer worker files it, or a new runner effect files the worker's draft; pick one and justify it. The writer's worker file if its job changes. scripts/check_factory.py and tests if the effect vocabulary is checked. Take the details from builds/fm-0v5.10/report.md in the foreman checkout once that build reports; the brief must quote it.

## Leaves alone
closeout.py check_retire's rule that a design round retires only with its question open or answered. The coordinator's own design round steps in closeout.md.

## How to check
check_factory passes. A table test: row 7's effects, in order, leave a filed design question before retire_design_round runs. The stage-log check passes.

## Risk or cost
Small. Blocked on foreman's fm-0v5.10 report.

## Visual change
No

## Notes
- 2026-12-21 user: 2026-12-21 coordinator t5c8: hold released; foreman's report is in (~/dev/utils/foreman/builds/fm-0v5.10/report.md, 'Blocking contract gaps'). The brief quotes its item.
