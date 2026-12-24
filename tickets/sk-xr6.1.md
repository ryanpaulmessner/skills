---
id: sk-xr6.1
title: "Shared OFS factory and its check in the skills gate"
type: task
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 187: factory/ (OFS 0.2.0, 11 stages, coordinator and builder workers, pinned schemas) with check_factory.py in the skills gate and check_factory_schema.py; builder is Pi Sonnet 5.5 per the owner switch."
---

## For you
Add the shared Open Factory Spec 0.2.0 factory to skills, with the 11-stage blueprint from the design pack, coordinator (workerRole: foreman) and builder worker files, and x-house rules. Add a check that validates it and walks its graph; the skills gate runs the check.

## Why now
Phase 1 of the approved factory spec (sk-q-513162cfe0b2273f, breakdown sk-q-9336feedabb90a82). Spec: docs/specs/factory.md (pack: docs/specs/factory.design.md).

## Touches
A new shared factory folder in skills, a check script with fixtures, and the skills gate.

## Leaves alone
Dispatch behaviour (nothing reads the factory yet), launch.py, docket, Herdr.

## How to check
The check passes on the factory and fails on fixtures with an unreachable stage, a missing worker, and an unknown key without x-. A standard JSON Schema 2020-12 validator accepts factory.yaml and each worker frontmatter against OFS 0.2.0 schemas pinned at a recorded commit.

## Risk or cost
Low: new files only. The stage list may shift once ticket 4 runs a real build.

## Visual change
No

## Details
Stages: select, prepare, design (visible changes), build, review, correct, try-it (visible changes), publish, merge-approval, integrate, close-out. Gates reuse Go, design questions, and Approve on the Pull requests screen. Coordinator harness claude-code; builder harness and model state today's default (agy, Gemini Neon high). Shape: the Proposed stage graph in the design pack.
