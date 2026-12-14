---
id: sk-hvo
title: "go-state.py: drop the stale-claim half once docket reports stale claims itself"
type: chore
status: closed
priority: 3
parent: sk-nda
blocked_by: []
related: ["sk-ol2"]
supersedes: []
discovered_from: null
labels: []
created: 2026-12-13
closed: 2026-12-13
close_reason: "Merged in pull request 27. Stale claims come from docket (stale_claim in ready, warning in check; shown on a replay of the sk-9ro.3 incident); go-state.py keeps go_outside_queue and still lists sk-9ro.3 in the main checkout."
---

docket-dnc.39 (docket pull request 70) puts a go-marked in_progress ticket with no live labelled terminal into 'ready' and 'ready --go' with "stale_claim": true, wakes the coordinator, and warns in 'docket check'. docket pull request 69 moves go marks out of ticket files into <git common dir>/docket/go/. Neither is in the installed binary yet (checked 2026-12-13: docket 0.1.0, 'go:' still in tickets/sk-9ro.3.md); the owner runs the mark migration.

## What to do, after the new docket is installed here and the marks are migrated
- Confirm 'docket ls --json' still carries each ticket's go mark; go-state.py reads it from there. If not, read it the new way.
- Remove stale_claims from go-state.py, its tests, and the dispatch and orient text; point those at docket's stale_claim field and check warning.
- Keep go_outside_queue: docket deliberately does not make go-marked blocked or deferred tickets ready.

## Acceptance
- [ ] The sk-9ro.3 incident state, replayed in a scratch repo with the new docket, shows up in 'docket ready --go' with stale_claim true
- [ ] go-state.py still reports a go mark on a blocked ticket, with the new mark storage
- [ ] Dispatch script tests and scripts/check.py pass

## Notes
- 2026-12-13 user: 2026-12-13: docket check here already warns 'claimed, nothing running', so the new docket appears to be installed; the mark migration by the owner is still to be confirmed before starting.
