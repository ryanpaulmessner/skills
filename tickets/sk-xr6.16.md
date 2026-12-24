---
id: sk-xr6.16
title: "Runner worker files and launch.py worker"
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
close_reason: "Merged in PR #248"
stage: "end"
---

## For you
Every agent the runner starts is a factory worker whose file sets its harness, model, reasoning level and timeout, so a model change is a one-line edit, and one launcher command starts any of them.

## Why now
Owner approved the runner breakdown (sk-q-d34936e7a75664a4, 2026-12-19) at P0: factory work ranks first.

## Touches
factory/workers/<name>/worker.md for reviewer, briefer, writer, answerer, recovery, follow-up, presenter (decision 17); launch.py worker <worker> <ticket> with ticket, runner.worker and runner.round labels as a child of the caller; the verdict front matter (decision 21) and recovery result (decision 22) with a validator script; tests.

## Leaves alone
builder and coordinator workers; the runner.

## How to check
Tests: launch.py worker starts each worker with its file's harness and model in argv; changing a model line changes the next argv and nothing else (acceptance 16); the validator accepts good verdicts and refuses a findings verdict with no critical or important finding, a stale or missing head.

## Risk or cost
Medium.

## Visual change
No

## Details
Spec: docs/specs/factory-runner.md in the skills repo (merged in PR 234), with its pack factory-runner.design.md, decisions 10, 17, 18, 21, 22, 37. Interfaces: produces worker files, launch.py worker, the verdict and recovery result shapes, consumed by the foreman drive tickets.
