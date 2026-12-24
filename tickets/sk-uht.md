---
id: sk-uht
title: "Factory check: each owner approval kind maps to exactly one gate"
type: task
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR #244"
stage: "end"
---

## For you
The factory check fails unless each kind of owner approval in docket (Go, design question, pull request Approve) maps to exactly one gate in the factory, and each question or step records the gate it belongs to. "Where Ryan approves" becomes checkable instead of prose.

## Why now
Owner picked this from the foreman survey (sk-q-7e3bedf127a31a55, item 5; foreman fm-sb2.5, its factory spec decision 14). Cheap now, and the phase-2 runner needs it.

## Touches
factory/factory.yaml gates (an x- key naming the approval kind), the factory check, and the question and step filing in dispatch (gate name recorded).

## Leaves alone
How approvals work in docket; the stage graph.

## How to check
The factory check passes on the current factory. Remove the gate for design questions, or map Go to two gates: the check fails naming the kind. A new design question records its gate. Tests cover both failures.

## Risk or cost
Small.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: Coordinator decision on the build's question: record the approval gate in the loop stage log when a design pick is recorded (option A). Docket's questions and steps have no gate field, so they carry none.
