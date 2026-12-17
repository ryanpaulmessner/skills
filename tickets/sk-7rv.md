---
id: sk-7rv
title: "closeout.py retire --close clears the closed ticket's leftover Go mark (docket check --clean-closed)"
type: chore
status: closed
priority: 3
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: []
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 79 at head c42c479: retire --close runs docket check --clean-closed for each closed ticket; a failed cleanup warns and does not undo the retire. 204 tests."
---

2026-12-14: 'docket check' warned for two days about stale go marks on closed sk-8d0 and sk-9ro.5. Docket coordinator t1fx confirmed coordinators run 'docket check --clean-closed <id>' in the main checkout for a ticket already closed there; it only removes the leftover mark of closed work and is part of dispatch close-out (help and --skill wording coming in docket-63y). Nothing in closeout.py or closeout.md does it, so the coordinator ran it by hand.

Build: closeout.py retire --close runs 'docket check --clean-closed <id>' for each ticket it closed (and for an already-closed target), after the close; a failure is reported and does not undo the retire. Test with the fake docket. No skill text unless a sentence is needed in closeout.md step 8.

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
