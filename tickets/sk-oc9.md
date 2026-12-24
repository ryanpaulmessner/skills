---
id: sk-oc9
title: "Builds start from the worker file; briefs keep only the task"
type: task
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 230: builder worker file carries the fixed rules; briefs carry only the task and a This build block; prompts start with the worker body."
stage: "end"
---

## For you
A build's prompt starts with its worker file (factory/workers/builder/worker.md), which holds the fixed rules; the brief keeps only the task: goal, reading, tickets, decisions and done-when. Briefs get shorter, and there is one source for the builder's rules.

## Why now
Owner picked this from the foreman survey (sk-q-7e3bedf127a31a55, item 6; foreman's factory spec decision 7). Today the worker file's body is unused by launch.py and the brief template repeats the rules.

## Touches
launch.py (prepend the worker body), the worker file (move the fixed rules in), and the brief template (drop them).

## Leaves alone
Model choice from the worker file (sk-xr6.3); coordinator prompts.

## How to check
A launched build's first prompt begins with the worker body, then the task-only brief; no rule appears twice. A launch.py test checks the order. One real skills build runs through to review with the new prompt.

## Risk or cost
Medium: every build's prompt changes; a missed rule would show up in the first builds.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
