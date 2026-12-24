---
id: sk-i4k.3
title: "SkillOpt Phase 0a: code-review fixtures, gold labels and scorer"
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
close_reason: "Merged in PR 210: evals/code-review fixtures (12, three splits), frozen gold labels and manifest, scorer; spec checks 1, 3 and 4 covered by 36 tests."
stage: "end"
---

## For you
The 12 seeded code-review fixtures and a scorer that grades a review against frozen gold labels, with no model involved.

## Why now
Owner-approved spec docs/specs/skillopt-first-experiment.md (sk-q-afb9acc3ce26fd1e, option A), Phase 0a, which spends nothing. Decisions 2-7 and 9.

## Touches
- evals/code-review/: fixture specs and a script that builds each fixture as a tiny git repo (fixed base/head SHAs, standards file with rule IDs, spec, references/ copy).
- Gold labels (axis, rule, file, lines) frozen by SHA-256.
- The scorer: findings-block parser, matching (±5 lines), soft/hard, split means.

## Leaves alone
skills/code-review, catalog.toml, any model call or install.

## How to check
Spec acceptance checks 1, 3 and 4:
- the scorer gives 1 for each gold answer and 0 for an empty one
- a clean control scores 1 with no findings and 0 with any
- each fixture's diff is non-empty
- no gold text is visible to the target
- every reference file is present
- tests run without a model

## Risk or cost
Low.

## Visual change
No
