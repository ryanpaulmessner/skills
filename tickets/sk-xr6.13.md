---
id: sk-xr6.13
title: "Coordinators log hold, recovery and fallback events, and stamp review apart from build"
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
close_reason: "Merged in PR #243"
stage: "end"
---

## For you
Every build record shows its holds, recoveries and model fallbacks, and how long review took, so the runner has the evidence phase 1 never logged.

## Why now
Owner approved the runner breakdown (sk-q-d34936e7a75664a4, 2026-12-19) at P0: factory work ranks first. Phase-1 gaps 1 and 2 (no events logged; review exit shares a second with entry in 33 of 38 skills reviews) must close before the runner watches (spec decision 29, acceptance 14).

## Touches
skills dispatch: loop_record.py event (hold and recovery fields of decision 22), review entry logged when review starts, a sent-back round logs review to build (decision 7), and the coordinator docs that log recovery, fallback and hold.

## Leaves alone
The runner (foreman repo); docket; the stage graph.

## How to check
Tests: an event line with cause, state, fact and recovery round-trips; a build at review has its own entry time; a sent-back round logs review to build. verify-factory-stage-log passes.

## Risk or cost
Small.

## Visual change
No

## Details
Spec: docs/specs/factory-runner.md in the skills repo (merged in PR 234), with its pack factory-runner.design.md, decisions 7, 22, 29; acceptance 14.
