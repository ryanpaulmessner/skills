---
id: sk-1fi
title: "retire keeps a research build's ticket open on its review question"
type: bug
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: sk-a8h
labels: []
created: 2026-12-19
closed: 2026-12-21
close_reason: "Merged in PR 263: retire --review cleans up a research build awaiting review"
stage: "end"
---

## For you
After a research build sends its results for your review, the coordinator can clean up the build's terminal and worktree without closing the ticket, which docket keeps open until you accept.

## Why now
sk-a8h's docs send research to 'docket review report' instead of closing. closeout.py retire only knows retire with --close (refused for research until Accept) or without it, and step 8 now says to leave the finished terminal and worktree in place. They pile up until you accept.

## Touches
closeout.py retire: a form for a ticket with an open review question that removes the terminal, worktree and branch and leaves the ticket and its notes. closeout.md step 8 and the Research results section.

## Leaves alone
docket; publish.

## How to check
A test: a research ticket with an open review question retires without --close; terminal, worktree and branch are gone; the ticket stays open. retire --close on it still stops with docket's refusal. Dispatch suites pass on both Pythons.

## Risk or cost
Low.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
- 2026-12-21 user: 2026-12-21 coordinator t5c8: claimed by hand for the existing build t369 (inherited, PR 263 open and conflicting, never reviewed). Merge round sent; review follows its report.
