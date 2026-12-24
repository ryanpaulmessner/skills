---
id: sk-xr6.12
title: "factory: a send-back before approval logs review -> build, but after approval review -> correct"
type: task
status: closed
priority: 3
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 216: send-back correct stage in the stage log"
stage: "end"
---

## For you
A sent-back fix round shows the same stage whether it comes before or after your Approve.

## Why now
sk-xr6.8 (2026-12-19) made a send-back after approval log integrate -> review -> correct, which matches the verify model's FixRoundTracked (a fix round on findings is correct). The existing send-back from merge-approval logs review -> build instead.

## Touches
launch.py FACTORY_STEPS: the round row at merge-approval should go to correct, plus the matching conjunct in .claude/skills/verify-factory-stage-log/FactoryStageLog.tla if needed. Tests.

## Leaves alone
The factory edges.

## How to check
A send-back round at merge-approval logs merge-approval -> review -> correct, all allowed. verify-factory-stage-log check.py exits 0.

## Risk or cost
Low.

## Visual change
No
