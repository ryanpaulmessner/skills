---
id: sk-ofu
title: "Publish and retire do the bookkeeping: pictures, holds, records, and a running publish is in review"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-16
closed: 2026-12-16
close_reason: "PR 132 merged: publish carries the ticket file and build records (home folder scrubbed to ~) and closed tickets, pushes manifest pictures to pr-assets and builds the table, holds the ticket on the pull request; retire releases the merged hold; sync drops scrubbed copies; go-state skips a ticket whose publish is running. 360 tests pass. First real publish with it is the next pull request."
---

## For you
Close-out stops needing hand work around it: publish copies the evidence pictures and builds the before and after table, holds follow the pull request by themselves, ticket files ride in the change's own pull request, and I am not told a build is unreported while its publish gate is still running.

## Why now
You answered docket-q-b7a29bbe65677737 on 2026-12-16 with all nine cuts from the bureaucracy check. Numbers below are from the docket coordinator's list of what is ours to build.

## Touches
- (2) `closeout.py publish`: copies evidence pictures to `pr-assets`, builds the Change / Before / After table into the body, sets the hold on the pull request.
- (3) `closeout.py retire`: clears a hold whose pull request has merged.
- (8) `closeout.py publish`: the ticket file, brief, loop and report for the change go in its own pull request; `records` stays only for records with no change.
- (6) `go-state.py` (what the Stop hook reads): a ticket whose publish is running counts as in review, not unreported.

## Leaves alone
The gate re-run in publish, the Approve check at the exact commit, `regate`, the privacy exclusions for records (gate-fail logs stay out).

## How to check
A scratch publish with two pictures opens a pull request whose body shows them in a table and whose branch carries the ticket file. Retire after merge leaves no hold. `go-state.py` during a running publish lists nothing under `unreported`.

## Risk or cost
Medium. Publish and retire are used by every repo's coordinator. Records in the change's pull request means ticket text is public with the change; the existing privacy rules already cover what may be in it. The picture and hold parts matter mostly to docket; the docket coordinator should review the brief.

## Visual change
No

## Notes
- 2026-12-16 docket: Backlog: Created without an approved epic
- 2026-12-16 user: From the dotfiles coordinator (2026-12-16), requirements for records riding in the change's pull request: (1) publish commits the ticket file, brief, loop and coordinator message files for that ticket onto the branch; (2) it replaces the home folder prefix with ~ in those files before committing, because public repos' commit guard refuses local paths; (3) after merge, sync-main must not report those files as kept local copies or conflicts; (4) retire's close note changes the ticket file after merge: decide in the brief whether the next change carries it or how it is published. Also check the dispatch text does not require re-running the full suite after merge when the base did not move.
