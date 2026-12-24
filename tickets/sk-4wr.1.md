---
id: sk-4wr.1
title: "Model the instruction handoff before any role writes"
type: task
status: closed
priority: 2
parent: sk-4wr
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-16
close_reason: "PR 116 merged: handoff_model.py with six invariants checked over 1,015 states, each with a broken variant the explorer catches."
---

## For you
A checked model of the handoff between chat and coordinator, so the build tickets start from rules known to hold.

## Why now
You chose the split on 2026-12-15 (sk-q-e3cbe037e7ad771e): a chat session plus a coordinator loop, one pair per repo, tried in skills first. The design is builds/sk-rep/plan.md.

## Touches
A small executable model (states New, Pending, Acting, Paused, Done from the plan) with tests, under skills/dispatch/. No runtime behaviour.

## Leaves alone
Skills text, hooks, scripts in use.

## How to check
The model tests show: a duplicate wake never repeats an effect; a pending stop never loses to a later start; an approval for one head never merges another; an interrupted write is reconciled, not repeated.

## Risk or cost
Small. Finds design gaps before code depends on them.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
