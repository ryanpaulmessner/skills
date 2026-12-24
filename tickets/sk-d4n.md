---
id: sk-d4n
title: "house-guard: refuse deleting a folder that holds docket owner records (rm -rf <data>/docket)"
type: task
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-19
closed: 2026-12-19
close_reason: "Merged in PR 203: pi house-guard refuses rm/rmdir/unlink/shred/trash, mv sources and find -delete on any folder holding <data>/docket/records or <data>/docket/approvals; reads and non-record files stay allowed."
stage: "end"
---

## For you
A Pi build can't remove docket's owner records by deleting a folder above them.

## Why now
sk-em2 (2026-12-19) refuses writes under <data>/docket/records/, but its build noted that 'rm -rf <data>/docket' is still allowed because only paths inside the records tree are checked. That deletes every repo's owner records.

## Touches
pi/house-guard/check-file.py: refuse rm, mv or a redirect whose target is an ancestor of <data>/docket/records (or of <data>/docket/approvals). Cases in test.ts.

## Leaves alone
Other writes to non-record files in <data>/docket/. dotfiles' docket-owner.py (ask its coordinator whether the Claude hook needs the same).

## How to check
node pi/house-guard/test.ts: rm -rf <data>/docket and mv <data>/docket elsewhere are refused; a write to <data>/docket/requests.json is still allowed.

## Risk or cost
Low.

## Visual change
No

## Notes
- 2026-12-19 docket: Backlog: Created without an approved epic
