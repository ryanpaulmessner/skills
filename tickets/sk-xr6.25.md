---
id: sk-xr6.25
title: "Builder rules: builds can't fetch, so don't ask whether the base moved"
type: task
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-20
close_reason: "Merged in PR #278: builds no longer ask whether the base moved; publish merges the base itself."
stage: "end"
---

## For you
Builds start working on their first turn. They don't spend it asking whether the base or integration tip moved.

## Why now
2026-12-19, docket coordinator: since sk-s7s (PR 254) started builds without GitHub credentials, every docket build's first turn asks whether the integration tip moved, because it can't fetch to check.

## Touches
factory/workers/builder/worker.md: one line. The base and the cached origin refs are current at launch. Builds can't fetch. The coordinator sends 'tip moved' (or a merge round) when the base changes, so don't ask. Check dispatch's launch.md says the coordinator sends that notice.

## Leaves alone
Credential isolation; fetch remains coordinator-only.

## How to check
3 fresh read-only Sol sessions given the builder rules and a brief start work without asking about the tip; before the line, record how many ask.

## Risk or cost
Small.

## Visual change
No
