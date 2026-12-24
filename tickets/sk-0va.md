---
id: sk-0va
title: "closeout.py records works a second time for the same ticket"
type: bug
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-15
close_reason: "Merged in pull request 108; 272 dispatch tests pass on the combined tree and check.py is clean."
---

## For you
The coordinator can publish records under a long-running ticket more than once without picking an unrelated ticket id.

## Why now
2026-12-15: 'closeout.py records --ticket sk-2ig' refused: 'inspect existing branch chore/sk-2ig-records'. That branch was the earlier records pull request 91, merged on 2026-12-15, still present locally and on origin. The coordinator published under sk-xat instead (pull request 106).

## Touches
- skills/dispatch/scripts/closeout.py records: when chore/<ticket>-records exists and its pull request is MERGED with the branch tip contained in the base, use a numbered branch (chore/<ticket>-records-2) or remove the merged branch and reuse the name; decide and say why. An unmerged or open one still refuses.
- test_closeout.py

## Leaves alone
Never deletes an unmerged branch.

## How to check
Tests, failing first: a second records run after the first merged succeeds; with the first still open or unmerged it refuses as today.

## Risk or cost
Small.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
- 2026-12-15 user: 2026-12-15: first real repeat run: 'closeout.py records --ticket sk-xat' used chore/sk-xat-records-2 after the first branch's pull request 106 had merged (skills pull request 113).
