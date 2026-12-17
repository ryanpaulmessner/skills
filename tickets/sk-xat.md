---
id: sk-xat
title: "Another round starts for a build whose record predates Design lines"
type: bug
status: closed
priority: 1
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-15
close_reason: "Merged in pull request 104; 261 dispatch tests pass on merged main (ae96843) and check.py is clean."
---

## For you
The six parked docket Mac builds (docket-lqi.3, .6, .9, .12, .13, .15) and docket-lqi.16 can start their next round. Today every one is refused.

## Why now
2026-12-15, docket coordinator t1fx, first real use of 'launch.py round' (sk-etu, pull request 100): round and fill worked for docket-lqi.3, then start refused: 'Design: round must match loop.md; the owner must pick a pictured option on the design question'. The build was launched 2026-12-13, before launches recorded a Design line, so its loop.md has none; the round's brief says 'None: nothing a user sees changes.' The launcher compares the brief's design with the record's lines and treats 'no line' as different from 'None'. All seven loops are the same age. sk-etu's tests only used records that had a Design line.

## Touches
- skills/dispatch/scripts/launch.py start, the resume branch: a record with no '- Design:' line counts as no design. A round whose brief also says None starts and writes the None line; a round that brings an approved pick is treated as it is today for a None record (allowed, recorded as replaced). A round that names an unapproved pick still refuses.
- skills/dispatch/scripts/test_launch.py

## Leaves alone
Records that have a Design line: unchanged. Design rounds. 'launch.py design' (it already refuses a record with no line; say in the report whether it should follow).

## How to check
Tests, failing first: a launched, parked build whose loop.md has no Design line goes round, fill, start with a None brief, and the record then has '- Design: None: nothing a user sees changes.'; the same with an unapproved pick refuses and leaves the record byte-identical. Then the real one: t1fx starts docket-lqi.3.

## Risk or cost
An old build that did change what a user sees could start a round as None; publish still runs the visual-change checks on the pull request body.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
