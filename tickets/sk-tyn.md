---
id: sk-tyn
title: "go-state: a research ticket sent back for changes doesn't read as an unhandled report"
type: bug
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: sk-a8h
labels: []
created: 2026-12-19
closed: 2026-12-20
close_reason: "Merged in PR #266: go-state reads docket's sent-back record instead of guessing from file times."
stage: "end"
---

## For you
After you send research back with comments, the coordinator's wake shows it as a fix round to send, not as an old report waiting for review.

## Why now
sk-a8h found that on the legacy go-state path (no docket stalled board), a sent-back research ticket has an answered review question, is still in progress, and still has the old report, so it may read as 'unreported'. With current docket's stalled board the review question accounts for it. Not reproduced: it needs an owner Send back.

## Touches
go-state.py's unreported read, after a live check of what docket stalled reports for a sent-back research ticket. Possibly nothing if docket already accounts for it.

## Leaves alone
docket.

## How to check
On the next real send-back, record go-state.py's output; add a test with that shape.

## Risk or cost
Low.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
