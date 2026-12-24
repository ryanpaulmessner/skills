---
id: sk-sij
title: "launch.py round: a refused start leaves misleading output (removed brief path, docket usage text)"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 208: prepare_round strips Previous terminal so a resumed build keeps one; a refused round prints no brief path and says it was rolled back with the rerun command."
stage: "end"
---

## For you
When `launch.py round <ticket> --from FILE` can't start the round, its output says why and what to run next. It doesn't print a brief path that has already been removed.

## Why now
docket coordinator t2j6, 2026-12-19: `launch.py round docket-sh3.7 --from FILE` on a finished build, with all docket slots full, printed docket's usage text (`Usage: docket doc show loop <ticket-id> / Try: docket doc show --help`) and then `builds/docket-sh3.7/brief-r2.md`. The sk-69t rollback worked: loop.md was restored and brief-r2.md was removed. But the output suggested a written round, so they tried `launch.py start`, which correctly refused with `already attempted`. The coordinator found the record clean (state launched, no brief-r2.md).

## Touches
- launch.py round: print the brief path only once the round is committed. On refusal, say the round was rolled back and to rerun `launch.py round <ticket> --from FILE` (not start) when the cause clears, for example a slot.
- Find the source of the `docket doc show loop` usage error inside round/start, for example a loop read while the record is in `round prepared`, or a docket install mid-swap. Reproduce it with a test or say why it can't be reproduced.

## Leaves alone
The rollback itself (sk-69t) and round content.

## How to check
A test: round with a fake docket at `limit reached` exits non-zero with the slot reason and the rerun command, prints no brief path, and leaves loop.md byte-identical with no brief-rN.md.

## Risk or cost
Low.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-19 user: Root cause found (t2j6 rerun, 2026-12-19): prepare_round strips Coordinator|Coordinator scope|Brief|Report|Fix rounds|Round HEAD|Launch|Terminal from loop.md but not 'Previous terminal', then appends a new one. A build that already has Previous terminal (from an earlier resume or restart) gets two, loop_record refuses 'duplicate or empty Previous terminal', and docket doc show loop then fails, which is where the usage text comes from. Fix: add Previous terminal to the stripped fields in launch.py prepare_round (around line 1030), with a test that rounds a loop that already has Previous terminal. This blocks docket-sh3.7's fix round.
