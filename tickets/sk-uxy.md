---
id: sk-uxy
title: "verify-factory-stage-log: model the try-it stage and its fix round"
type: task
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR #260"
stage: "end"
---

## For you
The stage-log model checker covers fix rounds sent while a build sits in try-it, the same as at every other stage.

## Why now
Found by sk-xr6.12 (2026-12-19). FactoryStageLog.tla has no try-it state, so launch.py's ('round', 'try-it') row and the try-it edges in factory/factory.yaml are never checked.

## Touches
.claude/skills/verify-factory-stage-log: the model (FactoryStageLog.tla, tables.py), mutants.py and known-findings.txt as needed.

## Leaves alone
launch.py behaviour, unless the model finds a real break; in that case, report it rather than fixing it here.

## How to check
check.py covers try-it paths, any new break is either fixed or listed and explained, and mutants.py catches a dropped try-it row.

## Risk or cost
Low. It changes the model only.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
