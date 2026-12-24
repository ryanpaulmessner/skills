---
id: sk-xr6.4
title: "Dispatch follows the factory; first end-to-end skills build"
type: task
status: closed
priority: 2
parent: sk-xr6
blocked_by: ["sk-xr6.2","sk-xr6.3"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 197. End-to-end check passed on the first skills build after the merge: sk-3yv (PR 198) logged start -> select -> prepare -> build -> review -> publish -> merge-approval -> integrate -> close-out -> end, all graph: allowed, docket stage end."
---

## For you
The dispatch skill drops its stage order and gate prose and follows the factory; launch, fallback, recovery and close-out write stage-log entries and events themselves; close-out publishes the log in the records pull request. One real skills build runs the whole flow.

## Why now
Phase 1 of the approved factory spec (sk-q-513162cfe0b2273f, breakdown sk-q-9336feedabb90a82). Spec: docs/specs/factory.md (pack: docs/specs/factory.design.md).

## Touches
The dispatch skill files and scripts (launch, closeout, recovery).

## Leaves alone
The coordinator name and role label; chat sessions; docket and Herdr.

## How to check
rg for the old stage list finds it only in the factory. A skills build's loop record shows a log from select to close-out matching its terminal and pull request. Dispatch suite and check.py green.

## Risk or cost
High: changes how every coordinator works. Ask Ryan before adding stages or gates dispatch doesn't have today.

## Visual change
No

## Details
Decisions 8, 9, 11 of the spec. Shape: the build flow and failure-path sequence diagrams in the design pack.
