---
id: sk-xr6.19
title: "A transient docket stage refusal leaves a launch's stage move unlogged"
type: bug
status: closed
priority: 2
parent: sk-xr6
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR #265"
stage: "end"
---

## For you
A launch's stage move is logged even when docket refuses 'docket stage' once and accepts it a moment later. When it does fail, the full docket error is kept, so the cause can be found.

## Why now
2026-12-19, docket coordinator: launch.py go docket-xg4.26 (design round) started t36f but failed to log prepare → design. loop_record's 'docket stage <id> design' call failed with an error ending 'Try: docket stage --help', and launch printed the by-hand command. The same command run by hand worked, and the same launch for xg4.25 twenty minutes earlier logged fine. The line before 'Try:' wasn't kept.

## Touches
skills/dispatch/scripts/loop_record.py (_docket stage call: on a nonzero exit, read docket's stage back; if unchanged, retry once after a short wait; keep docket's full stderr in the raised error), launch.py _log_failed (print the full error before the by-hand commands), tests with a fake docket that refuses once.

## Leaves alone
Docket; the half-written recovery logic.

## How to check
Test: a fake docket stage that fails once then succeeds → the move is logged with no by-hand output; one that always fails → launch prints docket's full stderr and the by-hand commands, as today.

## Risk or cost
Small.

## Visual change
No
