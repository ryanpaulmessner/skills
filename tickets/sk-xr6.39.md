---
id: sk-xr6.39
title: "Runner rows 29-30 name regate as the gathered fact, not row 29's effect"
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
close_reason: "Merged in PR 288 at b71c79d: runner rows 29-30 read the regate result as a gathered fact; check_factory, the stage-log check and mutants and the dispatch suite passed at the published head."
stage: "end"
---

## For you
The factory runner table says plainly that a failed merge runs regate once, as the fact both rows decide on. A reader or model of the table never reruns regate as an effect.

## Why now
2026-12-20, foreman coordinator, from the fm-0v5.7 build. x-runner rows 29 and 30 (merging, merge_failed) guard on regate_passes and regate_fails, which both need the result of closeout.py regate. But row 29 lists regate as an effect, run after its guard, and row 30 never runs it. The design pack already lists the regate result as a gathered fact. Foreman runs regate once on merge_failed, as that fact, and doesn't rerun it as the effect.

## Touches
factory/factory.yaml rows 29 and 30: drop regate from row 29's effects, and name regate's result as the fact both guards read, the way other gathered facts are named. docs/specs/factory-runner.md rows 29 and 30, which today say 'closeout.py regate, then approved again'. scripts/check_factory.py and its test, if the effect or fact vocabulary is checked.

## Leaves alone
The other runner rows, and foreman's model. Foreman takes the change at a pin bump. Tell foreman's coordinator the exact before and after when it merges.

## How to check
Rows 29 and 30 read the regate fact and run no regate effect. check_factory passes. The stage-log check passes.

## Risk or cost
Small: wording and one effect list.

## Visual change
No
