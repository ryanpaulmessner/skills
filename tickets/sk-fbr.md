---
id: sk-fbr
title: "Lesson: git commit in a build worktree fails on a held index lock right after git add"
type: chore
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: sk-ujc
labels: ["lesson"]
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR #264"
stage: "end"
---

## For you
Builds commit on the first try.

## Why now
The sk-ujc build saw git commit fail twice right after git add: once 'no changes added', once 'index.lock: File exists'. A plain retry worked both times. Something takes the worktree's index lock around the commit, possibly the pi guard's git reads or a status poller.

## Touches
Find the process (pi house-guard hooks that run git, herdr status, an editor). Make it read with GIT_OPTIONAL_LOCKS=0, or document a retry.

## Leaves alone
Builds' commit flow otherwise.

## How to check
Reproduce in a build worktree with the guard on, then show the fix stops it.

## Risk or cost
Low.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
