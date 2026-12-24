---
id: sk-xt9
title: "Give coordinators a command to record a model switch or recovery in loop.md"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-17
closed: 2026-12-17
close_reason: "PR #165 merged at 86a6f3d; loop_record.py update appends validated Switch model / Switch coordinator / Recovery lines; docs name it."
---

## For you
models.md and recovery.md tell the coordinator to update the loop record on a model switch or after recovery, but no command does it. On 2026-12-17 the coordinator appended a second Coordinator and Model line to three loop records by hand; docket doc show then rejected them and the sk-hsb build could not record its gates until the coordinator rewrote the files.

## Why now
It blocked a build at its final gate and will recur on every model fallback or coordinator restart.

## Touches
A loop_record.py or launch.py subcommand that sets Coordinator and Model in place and appends one validated history line; its tests; the "update the loop record" lines in models.md and recovery.md.

## Leaves alone
The loop.md format docket validates. Launch, round and restart, which already write their own lines.

## How to check
Running the command twice on a loop record leaves one Coordinator and one Model line, adds history lines, and docket doc show loop <id> accepts the result; tests cover a switch and a coordinator change.

## Risk or cost
Small. A wrong rewrite could drop loop fields, so tests compare every other line unchanged.

## Visual change
No

## Notes
- 2026-12-17 docket: Backlog: Created without an approved epic
