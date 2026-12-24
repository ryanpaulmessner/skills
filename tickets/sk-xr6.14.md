---
id: sk-xr6.14
title: "x-runner rows in factory.yaml, and the factory check enforces the runner house rules"
type: task
status: closed
priority: 0
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR #246"
stage: "end"
---

## For you
factory.yaml declares the runner machine as rows under x-runner (each stage lists the runner states it holds; rows give from, event, guard, to and named effects), and the factory check refuses a machine that breaks the house rules.

## Why now
Owner approved the runner breakdown (sk-q-d34936e7a75664a4, 2026-12-19) at P0: factory work ranks first. The blueprint is the authority the runner is generated from (decision 12).

## Touches
factory/factory.yaml (x-runner: states per stage and the rows table of decision 20), scripts/check_factory.py and its tests.

## Leaves alone
The runner code; stages, gates and edges (no new ones: ask first).

## How to check
check_factory passes with the rows. Each of decision 13's five rules has a failing case that names it: a state with no stage, a hold as a state, a cross-stage row with no edge, an edge with no row, a gate with no single approval kind.

## Risk or cost
Medium: the rows are the contract the runner is generated from.

## Visual change
No

## Details
Spec: docs/specs/factory-runner.md in the skills repo (merged in PR 234), with its pack factory-runner.design.md, decisions 12, 13, 20; acceptance 1 (skills half). Interfaces: produces the x-runner rows and the blueprint digest, consumed by the foreman generator ticket.
