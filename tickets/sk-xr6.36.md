---
id: sk-xr6.36
title: "Runner row 37: recovery resumes only at the interrupted state"
type: task
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-20
close_reason: "Merged in PR #281: x-runner row 37 resumes only at return_to (owner rule fm-q-b0f991ac71a0aa4f); check_factory refuses any other destination."
stage: "end"
---

## For you
A held build that recovers never skips a guarded step such as the design pick. It resumes exactly where it stopped. The normal rows move it on from the records at the next read.

## Why now
2026-12-20, foreman fm-0v5.3: TLC on the generated runner table broke VisibleDesignFirst through x-runner row 37 (recovery_resume to any state one blueprint edge away). Example: a build held while designing resumed at building through the relaunching row, which has no pick guard. The owner's final rule (fm-q-b0f991ac71a0aa4f, replacing fm-q-cc56e9defa91ec90): recovery resumes only at the interrupted state (return_to); the normal rows move the build on from the records at the next read. Trace: foreman's builds/fm-0v5.3/report.md. Foreman already encodes this.

## Touches
docs/specs/factory-runner.md: row 37 and its decision text. factory/factory.yaml: narrow x-runner row 37's destination to return_to, and its comment. scripts/check_factory.py and its test, if the destination's shape changes. Tell foreman's coordinator (t31k) the exact change when it merges: their model fails loudly at the next pin bump on a renamed guard or destination.

## Leaves alone
The other runner rows; foreman's model.

## How to check
Spec, decision text and row 37 state the owner's rule. check_factory passes and refuses a row 37 destination other than return_to. The stage-log check passes.

## Risk or cost
Small.

## Visual change
No
