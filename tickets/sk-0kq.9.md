---
id: sk-0kq.9
title: "retire refuses a build that was prepared but never started"
type: bug
status: closed
priority: 3
parent: sk-0kq
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR #257"
stage: "end"
---

## For you
closeout.py retire can close and clean up a ticket whose build was prepared (worktree, branch, brief) but never started, instead of refusing.

## Why now
2026-12-19: sk-k6c was prepared, then the owner deleted the ticket before it got a slot. retire refused at check_retire with 'missing Terminal in loop.md', so the coordinator closed the ticket and removed the worktree and branch by hand.

## Touches
skills/dispatch/scripts/closeout.py (check_retire and the terminal steps skip a build with no Terminal line when its stage log ends at prepare), its tests, closeout.md step 8.

## Leaves alone
Retire for started builds.

## How to check
A test: retire --close on a prepared-only build closes the ticket, removes the worktree and branch, and skips the terminal steps; a started build without a Terminal line still refuses.

## Risk or cost
Small.

## Visual change
No
