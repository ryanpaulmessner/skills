---
id: sk-i4k.5
title: "SkillOpt Phase 0a: audit SkillOpt at the pinned commit, then install it from source"
type: task
status: closed
priority: 2
parent: sk-i4k
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 214: SkillOpt research results"
stage: "end"
---

## For you
Confirmation that SkillOpt at 1bbd797 behaves as the spec assumes, and a pinned install outside the repo.

## Why now
Owner-approved spec docs/specs/skillopt-first-experiment.md, Phase 0a: acceptance check 5, and decisions 10 and 12 (install approved at Phase 0a once the audit passes).

## Touches
- Read skillopt/engine/trainer.py, skillopt/optimizer/slow_update.py and skillopt/evaluation/gate.py at microsoft/SkillOpt 1bbd79713ced71f8e1e82a8ece8b55f57f7dcfdc. Confirm the gate is strict >, and that slow and meta updates can be turned off.
- Record the result in the run record and research/skillopt.md.
- If it passes, install into a virtualenv outside this repo (Python >= 3.10) and record the commit and version.

## Leaves alone
Running SkillOpt, any model call, and house scripts (they stay on Python 3.9 and don't import SkillOpt).

## How to check
The audit notes cite file and line at the pin. The install imports at the pinned commit. Nothing is written inside the repo except notes.

## Risk or cost
Low.

## Visual change
No
