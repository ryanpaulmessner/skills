---
id: sk-xr6.89
title: "Record watch comparisons skipped while the watcher's factory table is behind"
type: chore
status: closed
priority: 3
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-23
closed: 2026-12-23
close_reason: "Merged in PR 349 at f8f9146; regated and approved at 43fa5ff"
stage: "end"
---

`loop_record.py runner <ticket> watch …` accepts only a boolean `agree`. The refusals are `watch runner field agree must be bool`, `watch runner record requires agree` and `unknown runner kind watch_skipped`. Foreman's watcher (fm-0v5.25) now skips a comparison while its pinned table is behind the live `factory/factory.yaml`, and writes nothing. So skipped comparisons are neither durable nor countable. Probe commands and output, read-only: `~/dev/utils/foreman/builds/fm-0v5.25/report.md`. Raised by the foreman coordinator, 2026-12-23.

## For you

Nothing to do. While Foreman's copy of the factory is out of date, its watcher's skipped comparisons will be recorded and counted instead of disappearing, so the agreement tally isn't silently short.

## How to check

- `cd skills/dispatch/scripts && python3 -m unittest test_loop_record -k watch`. A not-comparable watch record carrying both factory digests (the watcher's and the live one) round-trips. It is refused without either digest, and boolean `agree` records work as before.
- `python3 skills/dispatch/scripts/loop_record.py tally` counts not-comparable records separately from agreements and disagreements.

## Visual change

No
