---
id: sk-rjs
title: "Factory scorers and benchmarks for builds"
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
close_reason: "Merged in PR #253"
stage: "end"
---

## For you
The factory declares how builds are scored (Open Factory Spec scorers and benchmarks): for example first-pass review clean, fix rounds, time from start to publish, and cost. Each build's loop record carries its scores, so a switch of harness or model (pi to agy, Haiku to Sonnet) is judged by evidence across builds instead of impressions.

## Why now
Owner picked this from the landscape survey (sk-q-cacf382fabb91896, item 3). Recent model and harness switches were made by feel.

## Touches
factory/factory.yaml (scorers, benchmark definition), the factory check, the loop record and close-out (write scores), and a small report comparing scores by worker, harness and model.

## Leaves alone
Model choice rules (sk-0kq map); the stage graph.

## How to check
After a build closes, its loop record has each declared score. The report lists scores grouped by harness and model over the last N builds. The factory check fails on a scorer without a source.

## Risk or cost
Medium: choosing scores that mean something; start with ones the stage log already supports.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
