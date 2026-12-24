---
id: sk-xr6.8
title: "factory: a republish or send-back after approved leaves the stage log at integrate"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 205: factory integrate -> review edge plus FACTORY_STEPS rows, so a republish or send-back after approval leaves integrate; verify-factory-stage-log Finding A gone and check.py exits 0 on the known baseline."
stage: "end"
---

## For you
If a merge fails after `closeout.py approved` and the build is published again or sent back, the stage log follows it instead of staying at integrate.

## Why now
Found by the verify-factory-stage-log model check (sk-xr6.6, 2026-12-19) and replayed against the real factory_step. `approved` logs integrate. FACTORY_STEPS has no row at integrate for publish or round, and factory.yaml has no edge out of integrate except close-out. So docket shows integrate while the PR waits for a new Approve, and the finished log misses the second publish and approval.

## Touches
factory/factory.yaml: an edge out of integrate for a failed merge (back to correct or publish). This is a factory decision; say which and why. Add the matching FACTORY_STEPS rows in launch.py. Remove the matching lines from .claude/skills/verify-factory-stage-log/known-findings.txt once check.py reports them GONE.

## Leaves alone
The approval check itself.

## How to check
`python3 .claude/skills/verify-factory-stage-log/check.py` reports Finding A lines as GONE. The dispatch tests pass.

## Risk or cost
Low to medium: the factory graph.

## Visual change
No
