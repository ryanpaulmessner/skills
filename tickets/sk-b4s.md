---
id: sk-b4s
title: "Coordinator held Go tickets on other terminals for hours -> go-state.py lists holds that wait on neither the owner nor a ticket"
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
close_reason: "Merged in pull request 66. go-state.py lists stale holds (tests with fake docket; empty on the real board); fresh sessions 0 of 5 before would run the awaited preview, 5 of 5 after act on three holds including one the text does not mention. No real stale hold has been listed yet."
---

## Incident
2026-12-14: the owner told this coordinator 'you're stalled'. Two Go tickets were held with waits_on=rescope on other sessions: sk-2f2.2 on a We Go Next build doing a cold preview start (the coordinator could run it itself, and did in ten minutes once told), and sk-yu2 on an installed notice from a docket coordinator that had retired; docket's change had been installed for some time. 'docket stalled' showed nothing because both tickets were held.

check: go-state.py (runs at every wake-up), skills/dispatch/scripts/go-state.py
blocks: a hold whose waits_on is neither 'owner' nor an open ticket id and that is older than one hour, e.g. sk-2f2.2 'a We Go Next build starts a preview from its worktree root' held 9 hours
passes: a hold with --waits-on owner backed by an open step or question, or --waits-on <open ticket>

## Build
- go-state.py: add 'stale_holds': [{id, reason, age}] from 'docket hold --list' for such holds; dispatch Wake-ups text (SKILL.md is 9,769 of 9,800 bytes): for each entry, do the waited-for thing yourself, check the fact directly (installed version, the other terminal's state), or convert it to an owner step; never leave it.

## Acceptance
- [ ] Tests with fake docket: an old rescope hold is listed; owner and ticket holds and a fresh hold are not
- [ ] Fresh sessions 5 before / 5 after: given the list, the session acts on the hold instead of reporting that it waits
