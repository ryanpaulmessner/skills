---
id: sk-4wr.6
title: "Keep build work independent of the chat session"
type: task
status: closed
priority: 2
parent: sk-4wr
blocked_by: ["sk-4wr.1"]
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-15
closed: 2026-12-16
close_reason: "PR 118 merged: launch.py start claims unclaimed build tickets after confirmed startup; the brief no longer tells the build to claim. 314 tests pass on 3.9 and current Python."
---

## For you
With chat closed, builds still launch, ask you questions, file lessons and retire.

## Why now
You chose the split on 2026-12-15 (sk-q-e3cbe037e7ad771e): a chat session plus a coordinator loop, one pair per repo, tried in skills first. The design is builds/sk-rep/plan.md.

## Touches
Move the ticket claim from the build brief to the coordinator after startup is confirmed; coordinator files build and close-out questions, steps, holds and lessons directly; retirement and records sync follow the writer table.

## Leaves alone
Chat-sourced tickets and notes.

## How to check
Run one build from launch to retirement with no chat session: its question reaches docket and its ticket closes.

## Risk or cost
Small.

## Visual change
No

## Notes
- 2026-12-15 docket: Backlog: Created without an approved epic
