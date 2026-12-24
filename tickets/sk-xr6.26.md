---
id: sk-xr6.26
title: "Stage log: a research build sent back after early cleanup"
type: task
status: closed
priority: 2
parent: sk-xr6
blocked_by: ["sk-xr6.21"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-23
close_reason: "Merged in PR 337: a research build sent back after cleanup stays on the factory graph."
stage: "end"
---

## For you
Your research build stays on the factory graph even when you send it back after its terminal was cleaned up. Today's 'prepare fresh' route leaves the log off-graph.

## Why now
2026-12-20, sk-xr6.21's build: retire --review cleans up a research build while its review is still open. If the owner then sends the research back, closeout.md's Research results section says to prepare it fresh. That fresh prepare starts from the review stage the log kept, and the factory graph and the stage-log model have no step for it.

## Touches
factory/factory.yaml: a review → prepare (or review → build) edge for research sent back after cleanup, if pick A's research condition covers it. launch.py and closeout.py's research send-back handling. The stage-log model and mutants. closeout.md Research results.

## Leaves alone
The code-build send-back path.

## How to check
A CLI test covers a research build retired with --review, sent back, prepared fresh and rebuilt; every step in its stage log is allowed. The model check and mutants pass.

## Risk or cost
Small.

## Visual change
No
