---
id: sk-by5
title: "Dispatch and tickets skills: a pull request awaiting Approve is the ask; never add an owner hold beside it"
type: chore
status: closed
priority: 2
parent: null
blocked_by: []
related: []
supersedes: []
discovered_from: null
labels: ["lesson"]
created: 2026-12-14
closed: 2026-12-14
close_reason: "Merged in pull request 84 at head 379cbe1: skills name an open pull request as the ask; go-state lists an owner hold beside a pull request in review as stale at once. 213 tests."
---

From docket coordinator t1fx, 2026-12-14: the owner saw a pull request waiting for his Approve plus a 'Your steps' entry asking him to approve it. Cause: 'docket hold --waits-on owner' creates an owner step (docket-axl will fix docket's side). The skills say 'an open question or step already counts as waiting on Ryan' (dispatch SKILL.md Owner asks and Go queue; tickets SKILL.md Owner asks) but do not name an open pull request, so a coordinator can still add an owner hold beside one.

check: skill text (prose), skills/dispatch/SKILL.md and skills/tickets/SKILL.md; plus go-state.py stale_holds
blocks: docket hold <id> --waits-on owner --reason 'approve pull request N' while that ticket's pull request is open
passes: a ticket in review with no hold; a hold with a plain reason naming the pull request, or waiting on the ticket the pull request closes

Build: one clause in each skill ('an open pull request, question or step already counts'); go-state.py reports an owner hold on a ticket whose pickup is in_review as a stale hold to release; tests for that. dispatch SKILL.md is at its byte cap, so shorten elsewhere. Build after sk-vyt's pull request (83) merges: both touch dispatch SKILL.md and nothing may be pushed to 83 after the owner approves it.

## Notes
- 2026-12-14 docket: Backlog: Created without an approved epic
