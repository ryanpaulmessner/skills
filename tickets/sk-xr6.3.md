---
id: sk-xr6.3
title: "Builder model comes from the factory, not the host"
type: task
status: closed
priority: 2
parent: sk-xr6
blocked_by: ["sk-vat","sk-xr6.1"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-18
closed: 2026-12-18
close_reason: "Merged in PR 195: launch.py takes the builder model from factory/workers/builder/worker.md (Pi Haiku 5.5), fallback/complex/stuck-review from x-house.models; model set refuses; --model overrides one launch; limited.json stays per host."
---

## For you
launch.py takes the builder harness and model from the worker file. The fallback list, Opus for really complex slices and the newest Fable after three stuck review rounds move into the factory's x-house rules. launch.py model set and the per-host default and fallback files go away; an explicit --model still overrides one launch; out-of-quota marks stay per host.

## Why now
Phase 1 of the approved factory spec (sk-q-513162cfe0b2273f, breakdown sk-q-9336feedabb90a82). Spec: docs/specs/factory.md (pack: docs/specs/factory.design.md).

## Touches
launch.py model selection and fallback, models.md, their tests.

## Leaves alone
Host-specific limits (no Anthropic models, no agy) stay dispatch procedure; harness change rules (restart/resume) unchanged.

## How to check
Changing the builder model in the worker file changes the next launch's model with no other edit (hc get argv before and after). Launcher tests cover --model override, a limited default falling back via the factory list, and the Opus and Fable rules.

## Risk or cost
Medium: changes where every build's model comes from. Migrates or supersedes sk-vat's per-repo fallback file.

## Visual change
No

## Details
Decisions 10 and 17 of the spec.
