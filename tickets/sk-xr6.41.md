---
id: sk-xr6.41
title: "launch.py worker can label a scratch terminal"
type: task
status: closed
priority: 3
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-20
closed: 2026-12-21
close_reason: "Merged in PR 318: launch.py worker --scratch labels the helper terminal scratch"
stage: "end"
---

## For you
A factory build that needs a throwaway helper terminal can mark it scratch through dispatch itself. It doesn't need a local hc wrapper, and orient and the watcher don't count it as a build.

## Why now
2026-12-20, foreman coordinator, from the fm-0v5.7 build. launch.py worker has no way to mark the terminal it starts as scratch (scratch=1), so the build used a scratch-local hc wrapper for its one real argv probe.

## Touches
skills/dispatch/scripts/launch.py worker: a --scratch flag that adds the label scratch=1, or a narrow --label passthrough. Pick one and justify it; a fixed --scratch is the smaller contract. Add the new call shape to the hc contract table, test_hc_calls (sk-xr6.32). Tests.

## Leaves alone
Build terminals and their ticket labels.

## How to check
A CLI test with fake hc: worker --scratch runs hc run with --label scratch=1, and without the flag the call is unchanged. The hc contract and its scan pass.

## Risk or cost
Small.

## Visual change
No
