---
id: sk-f20
title: "closeout.py retire --question cannot carry a recommendation or evidence"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-15
closed: 2026-12-15
close_reason: "PR 114 merged: retire --question passes --recommend and --evidence to docket (default evidence: the ticket id); 286 tests pass on 3.9 and current Python."
---

## For you
A question filed while retiring a build shows my recommendation and the evidence link in docket, like any other question.

## Why now
2026-12-15, sk-rep: `closeout.py retire --keep ... --question ... --option ...` filed sk-q-e3cbe037e7ad771e and docket warned "missing evidence" and "missing recommendation". The recommendation had to be written into the ask text.

## Touches
skills/dispatch/scripts/closeout.py retire: add `--recommend` and repeatable `--evidence`, passed to `docket question new`; tests.

## Leaves alone
Everything else in retire.

## How to check
A test with a fake docket shows both flags reach `docket question new`; without them the call is unchanged.

## Risk or cost
Small.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
