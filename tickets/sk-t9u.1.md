---
id: sk-t9u.1
title: "dispatch: one command syncs the main checkout after a merge, and one rule says how coordinator records are published"
type: task
status: closed
priority: 1
parent: sk-t9u
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 41. sync-main.py used for real twice (after pull requests 40 and 41): identical records dropped, newer ones kept, checkout level, docket check valid. 13 tests, each failing first; a Critical rollback case found in review and fixed. Records-publication rule is with the owner (sk-q-5bc104963b2a51a4)."
---

## Incident
After every merge the coordinator's uncommitted records in the main checkout (ticket edits, answered question files, briefs, loop records, reports) collide with the merged copies: 'git pull' fails on the rebase setting and an unowned settings change, and untracked files block the fast-forward. On 2026-12-13 the coordinator hand-rolled a compare-and-delete loop about twenty times. Twice it left the checkout half-synced: tickets vanished ('ticket not found'), docket sent false '[docket] ready: <id>' lines, and a closed ticket was announced ready. Each pull request also had to 'carry the coordinator's pending records', which is noise for the reviewer.

## Build
- skills/dispatch/scripts/sync-main.py: fetch; keep local files that differ from the merged copy, drop identical ones; fast-forward; restore the kept ones. Touches only tickets/, questions/ and builds/. Refuses and explains rather than guessing. Idempotent.
- One stated rule for publishing records. Ask the owner first, with the options written out: ride in the next pull request as now; a small records pull request at set points; or docket keeps records out of feature branches.

## Acceptance
- [ ] Tests reproduce both failure shapes (an identical untracked file blocks the merge; a newer local answer must survive) and pass
- [ ] dispatch Close out names the command
- [ ] The records rule is the owner's choice, recorded on this ticket
