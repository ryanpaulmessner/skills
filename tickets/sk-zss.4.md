---
id: sk-zss.4
title: "Prototyping builds skip review, using docket's routing"
type: task
status: closed
priority: 1
parent: sk-zss
blocked_by: ["docket-p9m.21","sk-zss.2"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-21
close_reason: "Merged in PR 291 at fb0abb2: non-visible builds in a prototyping project go build -> publish on the factory graph with head-bound gate evidence; seven gates passed at the published head. The live form-engine prototyping merge is the owner check after form-engine returns."
stage: "end"
---

## For you
A prototyping project's builds skip the review stage. The skip leaves gate evidence that docket accepts, so the build's typed merge goes through.

## Why now
2026-12-20, split from sk-zss.2. Its build found it can't do the prototyping path end to end from the skills side:
- Docket's Stages::load recognizes gate evidence only on build→review and review evidence only on review→publish, so a skipped review yields neither, and no type_prototyping.
- Docket's CLI exposes no pre-PR lookup of the project type or its review routing.
- Dispatch's stage executor (FACTORY_STEPS) is in launch.py.
sk-zss.2 now covers typed-verdict acceptance and the retire notice only.

## Touches
launch.py FACTORY_STEPS and factory.yaml's prototyping path: consume docket's read-only review routing, and write on-graph skip gate evidence. Fix rounds and visible (design) paths. The verify-factory-stage-log model. Docket side, routed to docket: a read-only routing lookup (owner settings plus the shared default-branch rules) and accepted skip evidence.

## Leaves alone
Production flow.

## How to check
A CLI test: a prototyping ticket's path skips review on the graph, and docket's pull verdict is type_prototyping at that head. A production ticket still goes through review. Live: a form-engine prototyping build merges with a notice.

## Risk or cost
Medium.

## Visual change
No
